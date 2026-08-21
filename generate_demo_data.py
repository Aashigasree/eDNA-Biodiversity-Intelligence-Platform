import os
import csv

BASE_DIR = r"E:\eDNA"
DEMO_DIR = os.path.join(BASE_DIR, "data", "demo")
REF_DIR = os.path.join(BASE_DIR, "data", "reference")

os.makedirs(DEMO_DIR, exist_ok=True)
os.makedirs(REF_DIR, exist_ok=True)

# 1. Reference taxonomy CSV
taxonomy_data = [
    ["taxon_id", "scientific_name", "common_name", "rank", "kingdom", "phylum", "class_name", "order_name", "family", "genus"],
    ["NC_001700", "Panthera tigris", "Bengal Tiger", "species", "Metazoa", "Chordata", "Mammalia", "Carnivora", "Felidae", "Panthera"],
    ["NC_023411", "Tor putitora", "Golden Mahseer", "species", "Metazoa", "Chordata", "Actinopterygii", "Cypriniformes", "Cyprinidae", "Tor"],
    ["NC_011220", "Salmo trutta", "Brown Trout", "species", "Metazoa", "Chordata", "Actinopterygii", "Salmoniformes", "Salmonidae", "Salmo"],
    ["NC_009845", "Lates calcarifer", "Barramundi", "species", "Metazoa", "Chordata", "Actinopterygii", "Perciformes", "Latidae", "Lates"],
    ["NC_002505", "Vibrio cholerae", "Cholera Bacterium", "species", "Bacteria", "Pseudomonadota", "Gammaproteobacteria", "Vibrionales", "Vibrionaceae", "Vibrio"],
    ["NC_026922", "Daphnia magna", "Water Flea", "species", "Metazoa", "Arthropoda", "Branchiopoda", "Diplostraca", "Daphniidae", "Daphnia"],
    ["NC_018033", "Cyprinus carpio", "Common Carp", "species", "Metazoa", "Chordata", "Actinopterygii", "Cypriniformes", "Cyprinidae", "Cyprinus"],
    ["NC_002781", "Rana temporaria", "Common Frog", "species", "Metazoa", "Chordata", "Amphibia", "Anura", "Ranidae", "Rana"]
]

with open(os.path.join(REF_DIR, "taxonomy.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(taxonomy_data)

# 2. Species Intelligence CSV
intelligence_data = [
    ["scientific_name", "common_name", "iucn_status", "threat_category", "is_invasive", "is_threatened", "is_rare", "is_contaminant", "description"],
    ["Panthera tigris", "Bengal Tiger", "EN - Endangered", "Threatened", "False", "True", "True", "False", "Apex predator, indicator of healthy riverine forest ecosystem."],
    ["Tor putitora", "Golden Mahseer", "EN - Endangered", "Threatened", "False", "True", "True", "False", "Flagship Himalayan freshwater fish threatened by dams and overfishing."],
    ["Salmo trutta", "Brown Trout", "LC - Least Concern", "Invasive", "True", "False", "False", "False", "Highly invasive predatory fish introduced into native freshwater habitats."],
    ["Lates calcarifer", "Barramundi", "LC - Least Concern", "Native", "False", "False", "False", "False", "Commercial euryhaline predatory fish common in river estuaries."],
    ["Vibrio cholerae", "Cholera Bacterium", "Not Assessed", "Pathogen/Contaminant", "False", "False", "False", "True", "Waterborne pathogen; flag as potential public health threat or lab cross-contamination."],
    ["Daphnia magna", "Water Flea", "LC - Least Concern", "Bioindicator", "False", "False", "False", "False", "Keystone zooplankton bioindicator of clean freshwater aquatic systems."],
    ["Cyprinus carpio", "Common Carp", "VU - Vulnerable (Wild)", "Invasive", "True", "False", "False", "False", "Invasive species causing sediment disturbance and habitat degradation."],
    ["Rana temporaria", "Common Frog", "LC - Least Concern", "Native", "False", "False", "False", "False", "Amphibian indicator species sensitive to water quality changes."]
]

with open(os.path.join(REF_DIR, "species_intelligence.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(intelligence_data)

# 3. Reference Sequences FASTA
# Real 12S/16S mitochondrial barcoding sequence segments
ref_seqs = {
    "NC_001700|Panthera_tigris": "ATGACCACCATCCGAAAAACCCACCCACTAATAAAAATTATCAATAACTCATTCATTGACCTCCCAACACCCTCAAACATCTCAACATGATGAAACTTCGGCTCCCTACTAGGCATTTGCCTAATCCTACAGATCCTCACAGGCCTCTTCCTAGCAATACACTACACATCCGACAC",
    "NC_023411|Tor_putitora": "ATGGCACACCTACGAAAAAGCCACCCGCTGCTAAAGATCGTCAACAACTCACTCATCGACCTTCCAACACCGTCTAACATCTCCGCATGGTGAAACTTTGGCTCTCTGCTGGGCGTCTGCCTCATCTTACAGATCCTCACCGGCCTCTTCCTAGCAATACATTACACCTCAGACAC",
    "NC_011220|Salmo_trutta": "ATGGCACACCTACGAAAATCTCACCCACTACTAAAAATCATCAACAACTCACTTATTGACCTACCAACACCATCAAACATCTCCGCATGATGAAATTTCGGCTCACTACTGGGAGTATGCCTAATTCTACAAATCCTCACAGGGCTATTCTTAGCAATACACTATACATCCGACAC",
    "NC_009845|Lates_calcarifer": "ATGGCACACCTACGCAAAACCCACCCACTACTCAAAATTATCAACAACTCACTCATTGACCTCCCCACACCCTCAAACATTTCTGCATGATGAAACTTTGGATCCCTACTAGGCGTCTGCTTAATCCTCCAAATCCTCACAGGCCTATTCCTGGCAATACACTACACAGCAGACAC",
    "NC_002505|Vibrio_cholerae": "ATGAAAGTCGCAACAGTAATGGTCGTTTCTGCAGCACTGATGGCACAAAGCGCACCTGCAACCGCTGAAACTACAGCAACTGCAACAGCGACAGTCACACAGGTCAGCGGCACCGTGACAGTTTCCGGCAGCGTTGTAGTCACGGCTAAAGGCGTTACCAGCACCGCACC",
    "NC_026922|Daphnia_magna": "ATGGCTCATCCATGACGAAAAACTCACCCACTTCTAAAAATTATTAATAACTCATTTATTGATCTTCCTGCACCTTCTAATATTTCATCATGATGAAATTTTGGATCTCTTTTAGGAATTTGTTTAATTTTACAAATTCTTACAGGTTTATTTTTAGCTATACATTACACATCTGACAC",
    "NC_018033|Cyprinus_carpio": "ATGGCACACCTCCGCAAAACCCACCCACTGCTCAAAATCATCAACAACTCACTCATCGACCTCCCAACACCGTCTAACATCTCCGCATGATGAAACTTTGGCTCTCTGCTCGGCGTCTGCCTCATCCTACAGATCCTCACCGGCCTCTTCCTAGCAATACATTACACCTCAGACAC",
    "NC_002781|Rana_temporaria": "ATGGCACATCCACGAAAAACTCATCCATTACTAAAAATCATTAACAACTCATTCATCGACCTCCCAACCCCATCTAACATTTCAGCATGATGAAACTTCGGCTCACTCTTAGGGATTTGCTTAATTCTACAGATCCTAACAGGCCTATTCCTAGCAATACACTACACCTCAGACAC"
}

with open(os.path.join(REF_DIR, "reference_sequences.fasta"), "w", encoding="utf-8") as f:
    for header, seq in ref_seqs.items():
        f.write(f">{header}\n{seq}\n")

# 4. Metadata CSV
metadata = [
    ["sample_id", "sample_name", "sample_type", "location_name", "latitude", "longitude", "collection_date", "notes"],
    ["SMP_001", "Ganges Himalayan Headwater A", "Water eDNA", "Rishikesh Himalayan Basin", "30.0869", "78.2676", "2026-08-15", "High elevation pristine river sample with rich endemic aquatic fauna."],
    ["SMP_002", "Yamuna Floodplain Lake B", "Sediment eDNA", "Okhla Wetland Complex", "28.6139", "77.2090", "2026-08-16", "Peri-urban disturbed wetland showing agricultural runoff and invasive fish."],
    ["SMP_003", "Field Blank Control", "Negative Control", "Field Operations Base", "30.0869", "78.2676", "2026-08-15", "Negative control blank used to test for PCR reagent or cross-sample contamination."]
]

with open(os.path.join(DEMO_DIR, "metadata.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerows(metadata)

# Helper function to generate sequences with subtle variations
def generate_sample_fasta(filename, sequence_counts):
    filepath = os.path.join(DEMO_DIR, filename)
    seq_idx = 1
    with open(filepath, "w", encoding="utf-8") as f:
        for ref_key, count in sequence_counts.items():
            if ref_key.startswith("UNKNOWN"):
                # Novel unmapped DNA sequence
                unk_seq = "ATGGCGGCGGCTAGCTAGCTAGCTGATCGATCGATCGATCGATCGATCGATCGATCGATCGACTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGC"
                for i in range(count):
                    f.write(f">seq_{seq_idx:04d}_unknown_novel|count={count}\n{unk_seq}\n")
                    seq_idx += 1
            else:
                base_seq = ref_seqs[ref_key]
                for i in range(count):
                    # Slight mutation simulation for realism
                    mutated_seq = list(base_seq)
                    if i % 5 == 0 and len(mutated_seq) > 20:
                        mutated_seq[10] = 'A' if mutated_seq[10] != 'A' else 'G'
                    f.write(f">seq_{seq_idx:04d}_{ref_key.split('|')[1]}|read_{i+1}\n{''.join(mutated_seq)}\n")
                    seq_idx += 1

# Sample A: High biodiversity
generate_sample_fasta("sample_A.fasta", {
    "NC_001700|Panthera_tigris": 3,
    "NC_023411|Tor_putitora": 42,
    "NC_009845|Lates_calcarifer": 18,
    "NC_026922|Daphnia_magna": 35,
    "NC_002781|Rana_temporaria": 12,
    "UNKNOWN_FRESHWATER_EUK": 15
})

# Sample B: Disturbed lake with invasive & pathogen
generate_sample_fasta("sample_B.fasta", {
    "NC_011220|Salmo_trutta": 55,
    "NC_018033|Cyprinus_carpio": 62,
    "NC_002505|Vibrio_cholerae": 18,
    "UNKNOWN_LAKE_BACTERIUM": 10
})

# Negative Control: Contamination check
generate_sample_fasta("negative_control.fasta", {
    "NC_002505|Vibrio_cholerae": 4,
    "NC_026922|Daphnia_magna": 2
})

print("Successfully generated all synthetic demo data files under E:\\eDNA\\data!")
