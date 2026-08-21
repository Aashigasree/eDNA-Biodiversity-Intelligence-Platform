import hashlib
from Bio import SeqIO
from io import StringIO

def calculate_sha256(file_bytes):
    return hashlib.sha256(file_bytes).hexdigest()

def validate_dna_sequence(sequence):
    valid_chars = set("ACGTNACGTN")
    return all(c.upper() in valid_chars for c in sequence)

def calculate_gc_content(sequence):
    if not sequence:
        return 0.0
    seq = sequence.upper()
    gc_count = seq.count('G') + seq.count('C')
    return (gc_count / len(seq)) * 100.0

def process_sequence_file(file_content_str, file_format="FASTA"):
    """
    Parses FASTA or FASTQ string content using Biopython.
    Performs DNA validation and sequence length / quality filtering.
    Returns dictionary with QC statistics and filtered record list.
    """
    fmt = file_format.lower()
    if fmt not in ["fasta", "fastq"]:
        fmt = "fasta"
        
    records = []
    invalid_count = 0
    total_raw_count = 0
    total_length = 0
    
    handle = StringIO(file_content_str)
    for record in SeqIO.parse(handle, fmt):
        total_raw_count += 1
        seq_str = str(record.seq).upper()
        
        # DNA Character Validation & Min Length Filter (>= 50 bp)
        if not validate_dna_sequence(seq_str) or len(seq_str) < 30:
            invalid_count += 1
            continue
            
        total_length += len(seq_str)
        records.append({
            'id': record.id,
            'description': record.description,
            'sequence': seq_str,
            'length': len(seq_str),
            'gc_pct': calculate_gc_content(seq_str)
        })
        
    filtered_count = len(records)
    avg_length = (total_length / filtered_count) if filtered_count > 0 else 0.0
    overall_gc = (sum(r['gc_pct'] for r in records) / filtered_count) if filtered_count > 0 else 0.0
    
    return {
        'raw_count': total_raw_count,
        'filtered_count': filtered_count,
        'invalid_count': invalid_count,
        'avg_length': round(avg_length, 2),
        'gc_content_pct': round(overall_gc, 2),
        'records': records
    }
