def evaluate_sample_threats(sample, assignments, species_intel_dict, all_samples_assignments=None):
    """
    Evaluates biodiversity threats and potential lab contamination.
    Returns list of threat dicts: {taxon, threat_type, severity, details}.
    """
    threats = []
    
    # 1. Species intelligence checks
    detected_taxa = set()
    for assign in assignments:
        if assign.assigned_taxon:
            ref_taxon = assign.assigned_taxon
            detected_taxa.add(ref_taxon)
            intel = species_intel_dict.get(ref_taxon.scientific_name)
            
            if intel:
                if intel.is_invasive:
                    threats.append({
                        'taxon': ref_taxon,
                        'threat_type': 'Invasive Alien Species',
                        'severity': 'HIGH',
                        'details': f"Invasive species '{ref_taxon.scientific_name}' ({ref_taxon.common_name}) detected with {assign.abundance_count} reads. Disrupts native freshwater food webs."
                    })
                    
                if intel.is_threatened or intel.is_rare:
                    severity = 'HIGH' if 'Endangered' in intel.iucn_status else 'MEDIUM'
                    threats.append({
                        'taxon': ref_taxon,
                        'threat_type': 'Threatened / Rare Species',
                        'severity': severity,
                        'details': f"Protected/Threatened species '{ref_taxon.scientific_name}' ({ref_taxon.common_name}) detected ({intel.iucn_status}). Priority for conservation tracking."
                    })
                    
                if intel.is_contaminant:
                    threats.append({
                        'taxon': ref_taxon,
                        'threat_type': 'Pathogenic / Contaminant Organism',
                        'severity': 'HIGH',
                        'details': f"Potential pathogen or laboratory contaminant '{ref_taxon.scientific_name}' detected ({assign.abundance_count} reads). Requires biosafety review."
                    })
                    
    # 2. Negative Control Contamination Check
    if sample.sample_type == 'Negative Control':
        if len(detected_taxa) > 0:
            taxa_names = ", ".join([t.scientific_name for t in detected_taxa])
            threats.append({
                'taxon': None,
                'threat_type': 'Negative Control PCR Contamination',
                'severity': 'HIGH',
                'details': f"CRITICAL: Negative control sample contains {len(detected_taxa)} species reads ({taxa_names}). Indicates potential lab reagent or cross-sample contamination!"
            })
    elif all_samples_assignments:
        # Check if negative control taxa match this sample
        neg_control_taxa = set()
        for sample_obj, assign_list in all_samples_assignments.items():
            if sample_obj.sample_type == 'Negative Control':
                for a in assign_list:
                    if a.assigned_taxon:
                        neg_control_taxa.add(a.assigned_taxon.scientific_name)
                        
        overlap = [t for t in detected_taxa if t.scientific_name in neg_control_taxa]
        if overlap:
            overlap_names = ", ".join([t.scientific_name for t in overlap])
            threats.append({
                'taxon': None,
                'threat_type': 'Possible Cross-Sample Contamination',
                'severity': 'MEDIUM',
                'details': f"Notice: Taxa ({overlap_names}) detected in this sample were also identified in the Negative Control blank."
            })
            
    return threats
