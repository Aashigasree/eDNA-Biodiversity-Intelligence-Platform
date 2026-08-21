import os
import csv
from Bio import SeqIO
from core.models import (
    Project, Sample, ReferenceTaxon, SpeciesIntelligence,
    TaxonomicAssignment, UnknownDNA, BiodiversityAnalysis, ThreatAlert
)
from core.services.qc_engine import process_sequence_file, calculate_sha256
from core.services.taxonomy_engine import identify_sequence_taxonomy
from core.services.confidence_engine import calculate_explainable_confidence
from core.services.unknowns_engine import evaluate_unknown_priority
from core.services.biodiversity_engine import calculate_biodiversity_indices
from core.services.threat_engine import evaluate_sample_threats

BASE_DIR = r"E:\eDNA"
DEMO_DIR = os.path.join(BASE_DIR, "data", "demo")
REF_DIR = os.path.join(BASE_DIR, "data", "reference")

def run_demo_setup():
    """
    Ingests synthetic datasets and runs the complete analysis pipeline.
    Populates SQLite database deterministically.
    """
    print("Resetting demo database records...")
    TaxonomicAssignment.objects.all().delete()
    UnknownDNA.objects.all().delete()
    BiodiversityAnalysis.objects.all().delete()
    ThreatAlert.objects.all().delete()
    Sample.objects.all().delete()
    Project.objects.all().delete()
    ReferenceTaxon.objects.all().delete()
    SpeciesIntelligence.objects.all().delete()

    # 1. Populate Species Intelligence
    intel_file = os.path.join(REF_DIR, "species_intelligence.csv")
    species_intel_dict = {}
    if os.path.exists(intel_file):
        with open(intel_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                obj = SpeciesIntelligence.objects.create(
                    scientific_name=row['scientific_name'],
                    common_name=row['common_name'],
                    iucn_status=row['iucn_status'],
                    threat_category=row['threat_category'],
                    is_invasive=row['is_invasive'].lower() == 'true',
                    is_threatened=row['is_threatened'].lower() == 'true',
                    is_rare=row['is_rare'].lower() == 'true',
                    is_contaminant=row['is_contaminant'].lower() == 'true',
                    description=row['description']
                )
                species_intel_dict[obj.scientific_name] = obj

    # 2. Populate Taxonomy & Reference FASTA
    taxonomy_file = os.path.join(REF_DIR, "taxonomy.csv")
    ref_fasta_file = os.path.join(REF_DIR, "reference_sequences.fasta")
    
    seq_dict = {}
    if os.path.exists(ref_fasta_file):
        for record in SeqIO.parse(ref_fasta_file, "fasta"):
            taxon_id = record.id.split('|')[0]
            seq_dict[taxon_id] = str(record.seq).upper()

    ref_taxa_list = []
    if os.path.exists(taxonomy_file):
        with open(taxonomy_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                t_id = row['taxon_id']
                seq_data = seq_dict.get(t_id, "ATGACCACCATCCGAAAAACCCACCCACTAATAAAAATTATCAATAACTCATTCATTGACCTCCCAACACCCTCAAACATCTCAACATGATGAAACTTCGGCTCCCTACTAGGCATTTGCCTAATCCTACAGATCCTCACAGGCCTCTTCCTAGCAATACACTACACATCCGACAC")
                taxon_obj = ReferenceTaxon.objects.create(
                    taxon_id=t_id,
                    scientific_name=row['scientific_name'],
                    common_name=row['common_name'],
                    rank=row['rank'],
                    sequence_data=seq_data,
                    kingdom=row['kingdom'],
                    phylum=row['phylum'],
                    class_name=row['class_name'],
                    order_name=row['order_name'],
                    family=row['family'],
                    genus=row['genus']
                )
                ref_taxa_list.append(taxon_obj)

    # 3. Create Project
    project = Project.objects.create(
        name="Himalayan Basin eDNA Biodiversity Survey 2026",
        description="Comprehensive eDNA biodiversity analysis across Gangetic Himalayan headwaters, peri-urban wetlands, and negative control quality assurance blanks."
    )

    # 4. Ingest Metadata & Samples
    metadata_file = os.path.join(DEMO_DIR, "metadata.csv")
    sample_files_map = {
        "SMP_001": "sample_A.fasta",
        "SMP_002": "sample_B.fasta",
        "SMP_003": "negative_control.fasta"
    }

    sample_objs = {}
    if os.path.exists(metadata_file):
        with open(metadata_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                s_id = row['sample_id']
                fname = sample_files_map.get(s_id, "sample_A.fasta")
                fpath = os.path.join(DEMO_DIR, fname)
                
                content_str = ""
                sha256 = ""
                if os.path.exists(fpath):
                    with open(fpath, "rb") as bf:
                        raw_bytes = bf.read()
                        sha256 = calculate_sha256(raw_bytes)
                        content_str = raw_bytes.decode('utf-8', errors='ignore')

                qc_results = process_sequence_file(content_str, file_format="FASTA")

                sample = Sample.objects.create(
                    project=project,
                    sample_name=row['sample_name'],
                    sample_type=row['sample_type'],
                    location_name=row['location_name'],
                    latitude=float(row['latitude']),
                    longitude=float(row['longitude']),
                    collection_date=row['collection_date'],
                    file_name=fname,
                    file_format="FASTA",
                    sha256_hash=sha256,
                    raw_sequence_count=qc_results['raw_count'],
                    filtered_sequence_count=qc_results['filtered_count'],
                    avg_length=qc_results['avg_length'],
                    gc_content_pct=qc_results['gc_content_pct'],
                    status="Analyzed",
                    notes=row['notes']
                )
                sample_objs[sample] = qc_results['records']

    # 5. Run Taxonomic Identification, Confidence, Unknowns, Biodiversity & Threats
    all_sample_assignments = {}

    for sample, records in sample_objs.items():
        species_abundance = {}
        assignment_objs = []

        for rec in records:
            seq = rec['sequence']
            header = rec['id']
            # Abundance simulation from record header or default
            abundance = 1
            if "count=" in rec['description']:
                try:
                    abundance = int(rec['description'].split("count=")[1].split()[0])
                except:
                    abundance = 1

            tax_res = identify_sequence_taxonomy(seq, ref_taxa_list)

            if tax_res['is_known']:
                ref_taxon = tax_res['taxon']
                sim = tax_res['similarity']
                cov = tax_res['coverage']
                
                conf_res = calculate_explainable_confidence(sim, cov, abundance)
                
                assign = TaxonomicAssignment.objects.create(
                    sample=sample,
                    sequence_header=header,
                    sequence_data=seq,
                    assigned_taxon=ref_taxon,
                    match_type="K-mer Similarity",
                    similarity_score=sim,
                    coverage_score=cov,
                    abundance_count=abundance,
                    confidence_score=conf_res['confidence_score'],
                    max_defensible_rank=conf_res['max_defensible_rank'],
                    confidence_reason=conf_res['reason']
                )
                assignment_objs.append(assign)
                
                sp_name = ref_taxon.scientific_name
                species_abundance[sp_name] = species_abundance.get(sp_name, 0) + abundance
            else:
                closest_taxon = tax_res['closest_taxon']
                sim = tax_res['similarity']
                p_res = evaluate_unknown_priority(sim, abundance, len(seq))
                
                UnknownDNA.objects.create(
                    sample=sample,
                    sequence_header=header,
                    sequence_data=seq,
                    length=len(seq),
                    gc_content=rec['gc_pct'],
                    closest_taxon=closest_taxon,
                    similarity_score=sim,
                    abundance=abundance,
                    priority=p_res['priority'],
                    priority_reason=p_res['reason']
                )

        all_sample_assignments[sample] = assignment_objs

        # Calculate Biodiversity Metrics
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

    # 6. Evaluate Threats & Contamination
    for sample, assignments in all_sample_assignments.items():
        threat_list = evaluate_sample_threats(sample, assignments, species_intel_dict, all_sample_assignments)
        for t in threat_list:
            ThreatAlert.objects.create(
                sample=sample,
                taxon=t['taxon'],
                threat_type=t['threat_type'],
                severity=t['severity'],
                details=t['details']
            )

    print("Demo dataset loaded and processed successfully!")
