from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class Sample(models.Model):
    SAMPLE_TYPES = [
        ('Water eDNA', 'Water eDNA'),
        ('Sediment eDNA', 'Sediment eDNA'),
        ('Air eDNA', 'Air eDNA'),
        ('Soil eDNA', 'Soil eDNA'),
        ('Negative Control', 'Negative Control'),
    ]

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='samples', null=True, blank=True)
    sample_name = models.CharField(max_length=200)
    sample_type = models.CharField(max_length=50, choices=SAMPLE_TYPES, default='Water eDNA')
    location_name = models.CharField(max_length=250, default='Himalayan Headwater Site')
    latitude = models.FloatField(default=30.0869)
    longitude = models.FloatField(default=78.2676)
    collection_date = models.DateField(null=True, blank=True)

    file_name = models.CharField(max_length=250, blank=True, default='')
    file_format = models.CharField(max_length=20, default='FASTA')
    sha256_hash = models.CharField(max_length=64, blank=True, default='')
    
    # QC statistics
    raw_sequence_count = models.IntegerField(default=0)
    filtered_sequence_count = models.IntegerField(default=0)
    avg_length = models.FloatField(default=0.0)
    gc_content_pct = models.FloatField(default=0.0)
    qc_passed = models.BooleanField(default=True)
    
    status = models.CharField(max_length=50, default='Uploaded')
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sample_name} ({self.sample_type})"

class ReferenceTaxon(models.Model):
    taxon_id = models.CharField(max_length=100, unique=True)
    scientific_name = models.CharField(max_length=200)
    common_name = models.CharField(max_length=200, blank=True, default='')
    rank = models.CharField(max_length=50, default='species')
    sequence_data = models.TextField()
    
    kingdom = models.CharField(max_length=100, default='Metazoa')
    phylum = models.CharField(max_length=100, default='Chordata')
    class_name = models.CharField(max_length=100, default='Actinopterygii')
    order_name = models.CharField(max_length=100, default='Cypriniformes')
    family = models.CharField(max_length=100, default='Cyprinidae')
    genus = models.CharField(max_length=100, default='')

    def __str__(self):
        return f"{self.scientific_name} [{self.taxon_id}]"

class SpeciesIntelligence(models.Model):
    THREAT_CATEGORIES = [
        ('Threatened', 'Threatened Species'),
        ('Invasive', 'Invasive Alien Species'),
        ('Rare', 'Rare / Endemic'),
        ('Pathogen/Contaminant', 'Pathogen / Lab Contaminant'),
        ('Native', 'Native / Bioindicator'),
    ]

    scientific_name = models.CharField(max_length=200, unique=True)
    common_name = models.CharField(max_length=200, blank=True, default='')
    iucn_status = models.CharField(max_length=100, default='LC - Least Concern')
    threat_category = models.CharField(max_length=50, choices=THREAT_CATEGORIES, default='Native')
    is_invasive = models.BooleanField(default=False)
    is_threatened = models.BooleanField(default=False)
    is_rare = models.BooleanField(default=False)
    is_contaminant = models.BooleanField(default=False)
    description = models.TextField(blank=True, default='')

    def __str__(self):
        return f"{self.scientific_name} ({self.threat_category})"

class TaxonomicAssignment(models.Model):
    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name='assignments')
    sequence_header = models.CharField(max_length=250)
    sequence_data = models.TextField()
    assigned_taxon = models.ForeignKey(ReferenceTaxon, on_delete=models.SET_NULL, null=True, blank=True)
    
    match_type = models.CharField(max_length=50, default='K-mer Similarity')
    similarity_score = models.FloatField(default=0.0)  # Percentage 0-100
    coverage_score = models.FloatField(default=0.0)    # Percentage 0-100
    abundance_count = models.IntegerField(default=1)
    
    confidence_score = models.FloatField(default=0.0)   # Percentage 0-100
    max_defensible_rank = models.CharField(max_length=50, default='Species')
    confidence_reason = models.TextField(blank=True, default='')

    def __str__(self):
        taxon_name = self.assigned_taxon.scientific_name if self.assigned_taxon else "Unknown"
        return f"{self.sample.sample_name} - {taxon_name} ({self.confidence_score:.1f}%)"

class UnknownDNA(models.Model):
    PRIORITY_CHOICES = [
        ('HIGH', 'HIGH - Novel Deep Divergence'),
        ('MEDIUM', 'MEDIUM - Abundant Unmapped Sequence'),
        ('LOW', 'LOW - Trace Unassigned Sequence'),
    ]

    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name='unknowns')
    sequence_header = models.CharField(max_length=250)
    sequence_data = models.TextField()
    length = models.IntegerField(default=0)
    gc_content = models.FloatField(default=0.0)
    
    closest_taxon = models.ForeignKey(ReferenceTaxon, on_delete=models.SET_NULL, null=True, blank=True)
    similarity_score = models.FloatField(default=0.0)
    abundance = models.IntegerField(default=1)
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    priority_reason = models.TextField(blank=True, default='')

    def __str__(self):
        return f"Unknown {self.sequence_header[:30]} - {self.priority}"

class BiodiversityAnalysis(models.Model):
    sample = models.OneToOneField(Sample, on_delete=models.CASCADE, related_name='biodiversity')
    richness = models.IntegerField(default=0)             # S: Species Count
    shannon_index = models.FloatField(default=0.0)        # H'
    simpson_index = models.FloatField(default=0.0)        # 1 - D
    evenness_index = models.FloatField(default=0.0)       # J'
    biodiversity_score = models.FloatField(default=0.0)   # Composite 0-100
    summary_json = models.TextField(blank=True, default='{}')

    def __str__(self):
        return f"Biodiversity for {self.sample.sample_name}: Score {self.biodiversity_score:.1f}"

class ThreatAlert(models.Model):
    SEVERITY_CHOICES = [
        ('HIGH', 'HIGH Severity'),
        ('MEDIUM', 'MEDIUM Severity'),
        ('LOW', 'LOW Severity'),
    ]

    sample = models.ForeignKey(Sample, on_delete=models.CASCADE, related_name='threats')
    taxon = models.ForeignKey(ReferenceTaxon, on_delete=models.SET_NULL, null=True, blank=True)
    threat_type = models.CharField(max_length=100) # e.g., Invasive Species, Endangered Species, Lab Contamination
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='MEDIUM')
    details = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.severity}] {self.threat_type} in {self.sample.sample_name}"
