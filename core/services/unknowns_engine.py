def evaluate_unknown_priority(similarity_to_closest, abundance, seq_len):
    """
    Evaluates prioritization rank for novel/unmapped eDNA sequences.
    HIGH: Deep evolutionary divergence (< 60% similarity) AND significant read count (>= 5 reads), or novel abundant sequence.
    MEDIUM: Moderate similarity (60-74%) with moderate abundance.
    LOW: Low abundance or near-threshold similarity.
    """
    if similarity_to_closest < 60.0 and abundance >= 5:
        priority = "HIGH"
        reason = f"High priority candidate: Deep evolutionary divergence ({similarity_to_closest:.1f}% similarity to closest database match) with high read abundance ({abundance} reads), suggesting potential novel species or endemic taxon."
    elif abundance >= 15:
        priority = "HIGH"
        reason = f"High priority candidate: High sequence abundance ({abundance} reads) in dataset despite failing taxonomic database match threshold."
    elif similarity_to_closest < 70.0 or abundance >= 5:
        priority = "MEDIUM"
        reason = f"Medium priority: Moderate divergence ({similarity_to_closest:.1f}% similarity) and presence across multiple reads ({abundance} reads)."
    else:
        priority = "LOW"
        reason = f"Low priority: Low read abundance ({abundance} read) with near-threshold match similarity ({similarity_to_closest:.1f}%)."
        
    return {
        'priority': priority,
        'reason': reason
    }
