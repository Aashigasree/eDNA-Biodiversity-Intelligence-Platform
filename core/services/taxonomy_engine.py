from collections import Counter
import math

def extract_kmers(sequence, k=5):
    if len(sequence) < k:
        return Counter([sequence])
    return Counter([sequence[i:i+k] for i in range(len(sequence) - k + 1)])

def kmer_cosine_similarity(seq1, seq2, k=5):
    """
    Computes k-mer cosine similarity between two DNA sequences.
    Returns float percentage between 0.0 and 100.0.
    """
    kmers1 = extract_kmers(seq1, k)
    kmers2 = extract_kmers(seq2, k)
    
    all_kmers = set(kmers1.keys()).union(set(kmers2.keys()))
    dot_product = sum(kmers1[kmer] * kmers2[kmer] for kmer in all_kmers)
    
    mag1 = math.sqrt(sum(v**2 for v in kmers1.values()))
    mag2 = math.sqrt(sum(v**2 for v in kmers2.values()))
    
    if mag1 == 0 or mag2 == 0:
        return 0.0
        
    similarity = dot_product / (mag1 * mag2)
    return round(similarity * 100.0, 2)

def calculate_sequence_coverage(seq1, seq2):
    """
    Calculates query coverage relative to reference sequence.
    """
    len1, len2 = len(seq1), len(seq2)
    if len2 == 0:
        return 0.0
    coverage = min(1.0, len1 / float(len2))
    return round(coverage * 100.0, 2)

def identify_sequence_taxonomy(sequence, ref_taxa):
    """
    Compares query sequence against reference taxa database.
    Returns best match dict: taxon object, similarity, coverage, or None if unknown.
    """
    best_match = None
    best_similarity = 0.0
    best_coverage = 0.0
    
    for ref in ref_taxa:
        sim = kmer_cosine_similarity(sequence, ref.sequence_data, k=5)
        cov = calculate_sequence_coverage(sequence, ref.sequence_data)
        
        if sim > best_similarity:
            best_similarity = sim
            best_coverage = cov
            best_match = ref
            
    # Taxonomic Cutoff Threshold: 75.0% for known assignment
    if best_match and best_similarity >= 75.0:
        return {
            'taxon': best_match,
            'similarity': best_similarity,
            'coverage': best_coverage,
            'is_known': True
        }
    else:
        return {
            'closest_taxon': best_match,
            'similarity': best_similarity,
            'coverage': best_coverage,
            'is_known': False
        }
