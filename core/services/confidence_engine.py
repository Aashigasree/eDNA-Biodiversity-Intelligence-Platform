def calculate_explainable_confidence(similarity, coverage, abundance, ref_quality=95.0):
    """
    Calculates evidence-based confidence score and Maximum Defensible Rank.
    Formula:
      Confidence = 0.50 * similarity + 0.25 * coverage + 0.15 * min(100, abundance * 5) + 0.10 * ref_quality
    """
    abundance_factor = min(100.0, float(abundance) * 5.0)
    
    confidence = (0.50 * similarity) + (0.25 * coverage) + (0.15 * abundance_factor) + (0.10 * ref_quality)
    confidence = round(min(100.0, max(0.0, confidence)), 1)
    
    # Maximum Defensible Rank logic
    if confidence >= 88.0:
        max_rank = "Species"
        reason = f"High sequence similarity ({similarity:.1f}%), high query coverage ({coverage:.1f}%), and strong read abundance ({abundance} reads) support species-level assignment."
    elif confidence >= 72.0:
        max_rank = "Genus"
        reason = f"Moderate sequence similarity ({similarity:.1f}%) supports defensible assignment to Genus rank, but lacks sufficient species-level identity threshold."
    elif confidence >= 58.0:
        max_rank = "Family"
        reason = f"Low-to-moderate similarity ({similarity:.1f}%) restricts assignment to Family rank to prevent taxonomic over-assignment."
    else:
        max_rank = "Unclassified / Unknown"
        reason = f"Low confidence score ({confidence:.1f}%) below defensible threshold. Sequence tagged as Unknown DNA to maintain scientific rigor."
        
    return {
        'confidence_score': confidence,
        'max_defensible_rank': max_rank,
        'reason': reason
    }
