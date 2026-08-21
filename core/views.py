import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, JsonResponse
from django.contrib import messages

from core.models import (
    Project, Sample, ReferenceTaxon, SpeciesIntelligence,
    TaxonomicAssignment, UnknownDNA, BiodiversityAnalysis, ThreatAlert
)
from core.services.demo_generator import run_demo_setup
from core.services.report_engine import generate_sample_pdf_report, generate_sample_csv_report
from core.services.qc_engine import process_sequence_file, calculate_sha256, extract_abundance
from core.services.taxonomy_engine import identify_sequence_taxonomy
from core.services.confidence_engine import calculate_explainable_confidence
from core.services.unknowns_engine import evaluate_unknown_priority
from core.services.biodiversity_engine import calculate_biodiversity_indices
from core.services.threat_engine import evaluate_sample_threats

def load_demo_data_view(request):
    """Triggers demo dataset loading and runs complete analysis pipeline."""
    try:
        run_demo_setup()
        messages.success(request, "Demonstration dataset loaded and analyzed successfully!")
    except Exception as e:
        messages.error(request, f"Error loading demo dataset: {str(e)}")
    return redirect('dashboard')

def dashboard_view(request):
    samples = Sample.objects.all().order_by('-created_at')
    total_samples = samples.count()
    total_sequences = sum(s.raw_sequence_count for s in samples)
    
    total_taxa = TaxonomicAssignment.objects.values('assigned_taxon').distinct().count()
    total_unknowns = UnknownDNA.objects.count()
    high_priority_unknowns = UnknownDNA.objects.filter(priority='HIGH').count()
    threats_count = ThreatAlert.objects.count()
    
    bio_list = BiodiversityAnalysis.objects.all()
    avg_bio_score = round(sum(b.biodiversity_score for b in bio_list) / len(bio_list), 1) if bio_list.exists() else 0.0

    # Species abundance for chart
    assignments = TaxonomicAssignment.objects.filter(assigned_taxon__isnull=False)
    species_counts = {}
    for a in assignments:
        s_name = a.assigned_taxon.scientific_name
        species_counts[s_name] = species_counts.get(s_name, 0) + a.abundance_count

    chart_labels = list(species_counts.keys())
    chart_data = list(species_counts.values())

    context = {
        'total_samples': total_samples,
        'total_sequences': total_sequences,
        'total_taxa': total_taxa,
        'total_unknowns': total_unknowns,
        'high_priority_unknowns': high_priority_unknowns,
        'threats_count': threats_count,
        'avg_bio_score': avg_bio_score,
        'samples': samples,
        'recent_threats': ThreatAlert.objects.select_related('sample', 'taxon')[:5],
        'chart_labels_json': json.dumps(chart_labels),
        'chart_data_json': json.dumps(chart_data),
    }
    return render(request, 'core/dashboard.html', context)

def samples_list_view(request):
    samples = Sample.objects.all().order_by('-created_at')
    return render(request, 'core/samples_list.html', {'samples': samples})

def upload_view(request):
    if request.method == 'POST':
        sample_name = request.POST.get('sample_name', 'Uploaded Sample')
        sample_type = request.POST.get('sample_type', 'Water eDNA')
        location_name = request.POST.get('location_name', 'Field Site')
        latitude = float(request.POST.get('latitude', 30.0869))
        longitude = float(request.POST.get('longitude', 78.2676))
        
        fasta_file = request.FILES.get('fasta_file')
        
        if fasta_file:
            content_bytes = fasta_file.read()
            sha256 = calculate_sha256(content_bytes)
            content_str = content_bytes.decode('utf-8', errors='ignore')
            
            qc_res = process_sequence_file(content_str, file_format="FASTA")
            
            sample = Sample.objects.create(
                sample_name=sample_name,
                sample_type=sample_type,
                location_name=location_name,
                latitude=latitude,
                longitude=longitude,
                file_name=fasta_file.name,
                file_format="FASTA",
                sha256_hash=sha256,
                raw_sequence_count=qc_res['raw_count'],
                filtered_sequence_count=qc_res['filtered_count'],
                avg_length=qc_res['avg_length'],
                gc_content_pct=qc_res['gc_content_pct'],
                status="Analyzed"
            )
            
            # Run pipeline for uploaded sample
            ref_taxa = list(ReferenceTaxon.objects.all())
            species_intel_dict = {si.scientific_name: si for si in SpeciesIntelligence.objects.all()}
            species_abundance = {}
            assignments_list = []
            
            for rec in qc_res['records']:
                seq = rec['sequence']
                header = rec['id']
                abundance = extract_abundance(rec['description'])
                tax_res = identify_sequence_taxonomy(seq, ref_taxa)
                
                if tax_res['is_known']:
                    ref_t = tax_res['taxon']
                    sim = tax_res['similarity']
                    cov = tax_res['coverage']
                    conf_res = calculate_explainable_confidence(sim, cov, abundance)
                    
                    assign = TaxonomicAssignment.objects.create(
                        sample=sample,
                        sequence_header=header,
                        sequence_data=seq,
                        assigned_taxon=ref_t,
                        similarity_score=sim,
                        coverage_score=cov,
                        abundance_count=abundance,
                        confidence_score=conf_res['confidence_score'],
                        max_defensible_rank=conf_res['max_defensible_rank'],
                        confidence_reason=conf_res['reason']
                    )
                    assignments_list.append(assign)
                    species_abundance[ref_t.scientific_name] = species_abundance.get(ref_t.scientific_name, 0) + abundance
                else:
                    closest_t = tax_res['closest_taxon']
                    sim = tax_res['similarity']
                    p_res = evaluate_unknown_priority(sim, abundance, len(seq))
                    UnknownDNA.objects.create(
                        sample=sample,
                        sequence_header=header,
                        sequence_data=seq,
                        length=len(seq),
                        gc_content=rec['gc_pct'],
                        closest_taxon=closest_t,
                        similarity_score=sim,
                        abundance=abundance,
                        priority=p_res['priority'],
                        priority_reason=p_res['reason']
                    )
                    
            bio_res = calculate_biodiversity_indices(species_abundance)
            BiodiversityAnalysis.objects.create(
                sample=sample,
                richness=bio_res['richness'],
                shannon_index=bio_res['shannon'],
                simpson_index=bio_res['simpson'],
                evenness_index=bio_res['evenness'],
                biodiversity_score=bio_res['score'],
                summary_json=str(bio_res['relative_abundance'])
            )
            
            threats = evaluate_sample_threats(sample, assignments_list, species_intel_dict)
            for t in threats:
                ThreatAlert.objects.create(
                    sample=sample,
                    taxon=t['taxon'],
                    threat_type=t['threat_type'],
                    severity=t['severity'],
                    details=t['details']
                )
                
            messages.success(request, f"Sample '{sample.sample_name}' uploaded and analyzed successfully!")
            return redirect('sample_detail', sample_id=sample.id)
            
    return render(request, 'core/upload.html')

def sample_detail_view(request, sample_id):
    sample = get_object_or_404(Sample, id=sample_id)
    assignments = sample.assignments.select_related('assigned_taxon').all()
    unknowns = sample.unknowns.select_related('closest_taxon').all()
    threats = sample.threats.select_related('taxon').all()
    biodiversity = getattr(sample, 'biodiversity', None)
    
    context = {
        'sample': sample,
        'assignments': assignments,
        'unknowns': unknowns,
        'threats': threats,
        'biodiversity': biodiversity,
    }
    return render(request, 'core/sample_detail.html', context)

def taxonomy_view(request):
    ref_taxa = ReferenceTaxon.objects.all()
    assignments = TaxonomicAssignment.objects.select_related('assigned_taxon', 'sample').all()
    intel = {si.scientific_name: si for si in SpeciesIntelligence.objects.all()}
    
    # Merge assignments with intelligence metadata
    taxa_stats = []
    for taxon in ref_taxa:
        matching_assigns = [a for a in assignments if a.assigned_taxon_id == taxon.id]
        total_abundance = sum(a.abundance_count for a in matching_assigns)
        avg_confidence = (sum(a.confidence_score for a in matching_assigns) / len(matching_assigns)) if matching_assigns else 0.0
        intel_obj = intel.get(taxon.scientific_name)
        
        taxa_stats.append({
            'taxon': taxon,
            'abundance': total_abundance,
            'sample_count': len(set(a.sample_id for a in matching_assigns)),
            'avg_confidence': round(avg_confidence, 1),
            'intel': intel_obj
        })
        
    return render(request, 'core/taxonomy.html', {'taxa_stats': taxa_stats})

def unknowns_view(request):
    unknowns = UnknownDNA.objects.select_related('sample', 'closest_taxon').order_by('-priority', '-abundance')
    high_p = unknowns.filter(priority='HIGH')
    med_p = unknowns.filter(priority='MEDIUM')
    low_p = unknowns.filter(priority='LOW')
    
    context = {
        'unknowns': unknowns,
        'high_count': high_p.count(),
        'med_count': med_p.count(),
        'low_count': low_p.count(),
    }
    return render(request, 'core/unknowns.html', context)

def biodiversity_view(request):
    bio_list = BiodiversityAnalysis.objects.select_related('sample').all().order_by('-biodiversity_score')
    
    sample_names = [b.sample.sample_name for b in bio_list]
    bio_scores = [b.biodiversity_score for b in bio_list]
    richness_data = [b.richness for b in bio_list]
    shannon_data = [b.shannon_index for b in bio_list]

    context = {
        'bio_list': bio_list,
        'sample_names_json': json.dumps(sample_names),
        'bio_scores_json': json.dumps(bio_scores),
        'richness_json': json.dumps(richness_data),
        'shannon_json': json.dumps(shannon_data),
    }
    return render(request, 'core/biodiversity.html', context)

def threats_view(request):
    threats = ThreatAlert.objects.select_related('sample', 'taxon').order_by('-created_at')
    high_threats = threats.filter(severity='HIGH')
    med_threats = threats.filter(severity='MEDIUM')
    
    context = {
        'threats': threats,
        'high_count': high_threats.count(),
        'med_count': med_threats.count(),
    }
    return render(request, 'core/threats.html', context)

def map_view(request):
    samples = Sample.objects.prefetch_related('biodiversity', 'threats').all()
    map_data = []
    
    for s in samples:
        bio = getattr(s, 'biodiversity', None)
        score = bio.biodiversity_score if bio else 0.0
        richness = bio.richness if bio else 0
        threat_count = s.threats.count()
        
        map_data.append({
            'id': s.id,
            'name': s.sample_name,
            'type': s.sample_type,
            'location': s.location_name,
            'lat': s.latitude,
            'lng': s.longitude,
            'score': score,
            'richness': richness,
            'threats': threat_count
        })
        
    return render(request, 'core/map.html', {'map_data_json': json.dumps(map_data)})

def reports_view(request):
    samples = Sample.objects.all().order_by('-created_at')
    return render(request, 'core/reports.html', {'samples': samples})

def methodology_view(request):
    return render(request, 'core/methodology.html')

def download_pdf_view(request, sample_id):
    sample = get_object_or_404(Sample, id=sample_id)
    pdf_bytes = generate_sample_pdf_report(sample)
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="eDNA_Report_{sample.sample_name.replace(" ", "_")}.pdf"'
    return response

def download_csv_view(request, sample_id):
    sample = get_object_or_404(Sample, id=sample_id)
    csv_str = generate_sample_csv_report(sample)
    response = HttpResponse(csv_str, content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="eDNA_Export_{sample.sample_name.replace(" ", "_")}.csv"'
    return response
