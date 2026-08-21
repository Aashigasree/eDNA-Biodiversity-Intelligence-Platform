import os
import csv
from io import BytesIO, StringIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

def generate_sample_pdf_report(sample):
    """
    Generates a PDF report for a given eDNA sample using ReportLab.
    Returns bytes buffer.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    story = []
    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A')
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#0D9488')
    )
    
    badge_style = ParagraphStyle(
        'Badge',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        textColor=colors.HexColor('#DC2626'),
        backColor=colors.HexColor('#FEE2E2'),
        borderPadding=4,
        alignment=1
    )

    heading_style = ParagraphStyle(
        'Heading2Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        'BodyCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155')
    )

    # Header section
    story.append(Paragraph("eDNA Biodiversity Analysis Report", title_style))
    story.append(Paragraph(f"Sample: {sample.sample_name} | Location: {sample.location_name}", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("SYNTHETIC DEMONSTRATION DATA — FOR HACKATHON EVALUATION ONLY", badge_style))
    story.append(Spacer(1, 15))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#CBD5E1'), spaceAfter=15))

    # Sample Metadata Table
    story.append(Paragraph("1. Sample Metadata & QC Overview", heading_style))
    meta_data = [
        ["Sample ID:", str(sample.id), "Sample Type:", sample.sample_type],
        ["Collection Date:", str(sample.collection_date or "N/A"), "Coordinates:", f"{sample.latitude:.4f}, {sample.longitude:.4f}"],
        ["SHA-256 Checksum:", sample.sha256_hash[:20] + "...", "Raw Reads:", str(sample.raw_sequence_count)],
        ["Filtered Reads:", str(sample.filtered_sequence_count), "GC Content:", f"{sample.gc_content_pct:.1f}%"],
    ]
    meta_table = Table(meta_data, colWidths=[110, 150, 110, 150])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#1E293B')),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 15))

    # Biodiversity Summary
    story.append(Paragraph("2. Biodiversity Metrics", heading_style))
    if hasattr(sample, 'biodiversity'):
        bio = sample.biodiversity
        bio_data = [
            ["Metric", "Value", "Ecological Interpretation"],
            ["eDNA Composite Score", f"{bio.biodiversity_score:.1f} / 100", "Integrated ecosystem health index"],
            ["Species Richness (S)", str(bio.richness), "Total distinct identified species"],
            ["Shannon Index (H')", f"{bio.shannon_index:.3f}", "Diversity accounting for richness & evenness"],
            ["Simpson Index (1-D)", f"{bio.simpson_index:.3f}", "Probability of selecting two distinct species"],
            ["Pielou's Evenness (J')", f"{bio.evenness_index:.3f}", "Equitability of species abundance distribution"],
        ]
        bio_table = Table(bio_data, colWidths=[150, 110, 260])
        bio_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0F172A')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F1F5F9')]),
            ('FONTSIZE', (0,0), (-1,-1), 9),
        ]))
        story.append(bio_table)
    else:
        story.append(Paragraph("No biodiversity analysis available.", body_style))
    story.append(Spacer(1, 15))

    # Taxonomic Identification & Confidence Table
    story.append(Paragraph("3. Taxonomic Identification & Confidence", heading_style))
    assignments = sample.assignments.all()
    if assignments.exists():
        tax_data = [["Sequence Header", "Assigned Taxon", "Similarity", "Abundance", "Confidence", "Max Rank"]]
        for a in assignments[:10]: # Limit top 10 for table
            t_name = a.assigned_taxon.scientific_name if a.assigned_taxon else "Unknown"
            tax_data.append([
                a.sequence_header[:25],
                t_name,
                f"{a.similarity_score:.1f}%",
                str(a.abundance_count),
                f"{a.confidence_score:.1f}%",
                a.max_defensible_rank
            ])
        tax_table = Table(tax_data, colWidths=[110, 140, 70, 65, 70, 65])
        tax_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0D9488')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#F8FAFC')]),
            ('FONTSIZE', (0,0), (-1,-1), 8),
        ]))
        story.append(tax_table)
    else:
        story.append(Paragraph("No taxonomic assignments found.", body_style))
    story.append(Spacer(1, 15))

    # Threat & Contamination Alerts
    story.append(Paragraph("4. Threat & Contamination Alerts", heading_style))
    threats = sample.threats.all()
    if threats.exists():
        threat_data = [["Severity", "Threat Type", "Details"]]
        for t in threats:
            threat_data.append([
                t.severity,
                t.threat_type,
                Paragraph(t.details, body_style)
            ])
        threat_table = Table(threat_data, colWidths=[70, 140, 310])
        threat_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#991B1B')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#FECACA')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#FEF2F2')]),
            ('FONTSIZE', (0,0), (-1,-1), 8),
        ]))
        story.append(threat_table)
    else:
        story.append(Paragraph("No active ecological or contamination threats detected for this sample.", body_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()

def generate_sample_csv_report(sample):
    """
    Exports taxonomy and analysis results for a sample as CSV.
    Returns CSV string content.
    """
    output = StringIO()
    writer = csv.writer(output)

    # Header & Meta
    writer.writerow(["# eDNA BIODIVERSITY ANALYSIS REPORT (SYNTHETIC DEMONSTRATION DATA)"])
    writer.writerow(["Sample Name", sample.sample_name])
    writer.writerow(["Sample Type", sample.sample_type])
    writer.writerow(["Location", sample.location_name])
    writer.writerow(["Latitude", sample.latitude])
    writer.writerow(["Longitude", sample.longitude])
    writer.writerow(["SHA256", sample.sha256_hash])
    writer.writerow([])

    # Assignments
    writer.writerow(["TAXONOMIC ASSIGNMENTS"])
    writer.writerow(["Sequence Header", "Scientific Name", "Match Type", "Similarity %", "Coverage %", "Abundance", "Confidence %", "Max Defensible Rank", "Reason"])
    for a in sample.assignments.all():
        t_name = a.assigned_taxon.scientific_name if a.assigned_taxon else "Unknown"
        writer.writerow([a.sequence_header, t_name, a.match_type, a.similarity_score, a.coverage_score, a.abundance_count, a.confidence_score, a.max_defensible_rank, a.confidence_reason])

    writer.writerow([])
    # Unknowns
    writer.writerow(["UNKNOWN DNA SEQUENCES"])
    writer.writerow(["Sequence Header", "Length", "GC %", "Closest Match", "Similarity %", "Abundance", "Priority", "Reason"])
    for u in sample.unknowns.all():
        c_name = u.closest_taxon.scientific_name if u.closest_taxon else "None"
        writer.writerow([u.sequence_header, u.length, u.gc_content, c_name, u.similarity_score, u.abundance, u.priority, u.priority_reason])

    return output.getvalue()
