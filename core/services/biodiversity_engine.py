import math

def calculate_biodiversity_indices(species_abundance_dict):
    """
    Computes real ecological biodiversity metrics:
    - Richness (S)
    - Shannon Index (H')
    - Simpson Index (1 - D)
    - Pielou's Evenness (J')
    - Deterministic eDNA Biodiversity Score (0 - 100)
    """
    if not species_abundance_dict:
        return {
            'richness': 0,
            'shannon': 0.0,
            'simpson': 0.0,
            'evenness': 0.0,
            'score': 0.0,
            'relative_abundance': {}
        }
        
    total_reads = sum(species_abundance_dict.values())
    if total_reads == 0:
        return {
            'richness': 0,
            'shannon': 0.0,
            'simpson': 0.0,
            'evenness': 0.0,
            'score': 0.0,
            'relative_abundance': {}
        }
        
    richness = len(species_abundance_dict)
    relative_abundance = {sp: count / total_reads for sp, count in species_abundance_dict.items()}
    
    # Shannon Index: H' = - sum(p_i * ln(p_i))
    shannon = -sum(p * math.log(p) for p in relative_abundance.values() if p > 0)
    
    # Simpson Index (Dominance / Diversity): 1 - sum(p_i^2)
    simpson = 1.0 - sum(p**2 for p in relative_abundance.values())
    
    # Pielou's Evenness: J' = H' / ln(S)
    if richness > 1:
        evenness = shannon / math.log(richness)
    else:
        evenness = 1.0 if richness == 1 else 0.0
        
    # Deterministic eDNA Biodiversity Composite Score (0-100 scale)
    # Scaled using expected ecological ranges: H' [0 - 3.5], Simpson [0 - 1.0], Evenness [0 - 1.0]
    scaled_shannon = min(1.0, shannon / 2.5)
    score = (0.40 * scaled_shannon + 0.30 * simpson + 0.30 * evenness) * 100.0
    score = round(min(100.0, max(0.0, score)), 1)
    
    return {
        'richness': richness,
        'shannon': round(shannon, 3),
        'simpson': round(simpson, 3),
        'evenness': round(evenness, 3),
        'score': score,
        'relative_abundance': {sp: round(p * 100.0, 1) for sp, p in relative_abundance.items()}
    }
