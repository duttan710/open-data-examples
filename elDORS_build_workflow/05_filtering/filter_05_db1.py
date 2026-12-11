#!/usr/bin/env python3
"""
Memory-efficient FASTA filter for large files with ultra-long sequences.
Filters sequences by length (min: 10, max: 4096 bp) without loading entire sequences into RAM.
"""

import sys
from pathlib import Path

def count_bases(sequence):
    """Count only valid nucleobases (A, T, G, C, N) - case insensitive."""
    valid_bases = set('ATGCNatgcn')
    return sum(1 for base in sequence if base in valid_bases)

def process_fasta(input_file, output_file, min_length=10, max_length=4096):
    """
    Stream through FASTA file and filter sequences by length.
    Counts bases on-the-fly without storing entire sequences in memory.
    
    Args:
        input_file: Path to input FASTA file
        output_file: Path to output FASTA file
        min_length: Minimum sequence length (default: 10)
        max_length: Maximum sequence length (default: 4096)
    """
    
    sequences_processed = 0
    sequences_kept = 0
    current_header = None
    current_length = 0
    current_sequence_lines = []
    
    print(f"Processing {input_file}...")
    print(f"Filter: {min_length} <= length <= {max_length}")
    
    try:
        with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
            
            for line_num, line in enumerate(infile, 1):
                line = line.rstrip('\n\r')
                
                # Progress indicator every 1 million lines
                if line_num % 1000000 == 0:
                    print(f"Processed {line_num:,} lines, kept {sequences_kept:,} sequences...", 
                          file=sys.stderr)
                
                if line.startswith('>'):
                    # Process previous sequence if exists
                    if current_header is not None:
                        sequences_processed += 1
                        
                        # Check if length is within range
                        if min_length <= current_length <= max_length:
                            outfile.write(current_header + '\n')
                            for seq_line in current_sequence_lines:
                                outfile.write(seq_line + '\n')
                            sequences_kept += 1
                        
                        # Clear sequence data
                        current_sequence_lines = []
                    
                    # Start new sequence
                    current_header = line
                    current_length = 0
                
                else:
                    # Count bases in this line
                    if line:  # Skip empty lines
                        line_base_count = count_bases(line)
                        current_length += line_base_count
                        
                        # Only store lines if sequence hasn't exceeded max length yet
                        # This optimization saves memory for very long sequences
                        if current_length <= max_length:
                            current_sequence_lines.append(line)
                        elif len(current_sequence_lines) > 0:
                            # Once we exceed max_length, clear stored lines to save memory
                            current_sequence_lines = []
            
            # Process last sequence
            if current_header is not None:
                sequences_processed += 1
                
                if min_length <= current_length <= max_length:
                    outfile.write(current_header + '\n')
                    for seq_line in current_sequence_lines:
                        outfile.write(seq_line + '\n')
                    sequences_kept += 1
    
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.", file=sys.stderr)
        sys.exit(1)
    except PermissionError:
        print(f"Error: Permission denied accessing files.", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    print(f"\nCompleted!")
    print(f"Total sequences processed: {sequences_processed:,}")
    print(f"Sequences kept: {sequences_kept:,}")
    print(f"Sequences filtered out: {sequences_processed - sequences_kept:,}")
    print(f"Output written to: {output_file}")

if __name__ == "__main__":
    # Configuration
    INPUT_FILE = "db1/nt_processed_nodup.fasta" #Path to db1 (fasta file obtained after step 02_internal_deduplication)
    OUTPUT_FOLDER = "OUTPUT_filter"  # Specify your output folder here
    OUTPUT_FILE = "Out_query_db1_nonred_filtered.fasta" #this output filename is given to make the name consistent with other dbs in the list, but you can change it.
    MIN_LENGTH = 10
    MAX_LENGTH = 4096
    
    # Verify input file exists
    if not Path(INPUT_FILE).exists():
        print(f"Error: Input file '{INPUT_FILE}' not found in current directory.", 
              file=sys.stderr)
        sys.exit(1)
    
    # Create output folder if it doesn't exist
    output_dir = Path(OUTPUT_FOLDER)
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output folder: {output_dir.absolute()}")
    
    # Construct full output path
    output_path = output_dir / OUTPUT_FILE
    
    # Run the filter
    process_fasta(INPUT_FILE, str(output_path), MIN_LENGTH, MAX_LENGTH)
