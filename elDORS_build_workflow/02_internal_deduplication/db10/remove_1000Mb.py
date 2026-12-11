#!/usr/bin/env python3
"""
Filter FASTA sequences by length, removing sequences longer than 1,000,000,000 bases.
"""

def filter_fasta_by_length(input_file, output_file, max_length=1000000000):
    """
    Filter FASTA sequences by maximum length.
    
    Args:
        input_file (str): Path to input FASTA file
        output_file (str): Path to output FASTA file
        max_length (int): Maximum allowed sequence length (default: 1,000,000,000)
    """
    sequences_kept = 0
    sequences_removed = 0
    
    try:
        with open(input_file, 'r') as infile, open(output_file, 'w') as outfile:
            current_header = None
            current_sequence = []
            
            for line in infile:
                line = line.strip()
                
                if line.startswith('>'):  # Header line
                    # Process previous sequence if it exists
                    if current_header is not None:
                        sequence_length = sum(len(seq) for seq in current_sequence)
                        
                        if sequence_length <= max_length:
                            # Write header and sequence to output
                            outfile.write(current_header + '\n')
                            for seq_line in current_sequence:
                                outfile.write(seq_line + '\n')
                            sequences_kept += 1
                        else:
                            sequences_removed += 1
                            print(f"Removed sequence: {current_header.split()[0]} (length: {sequence_length:,} bases)")
                    
                    # Start new sequence
                    current_header = line
                    current_sequence = []
                
                else:  # Sequence line
                    if current_header is not None:  # Only add if we have a header
                        current_sequence.append(line)
            
            # Process the last sequence
            if current_header is not None:
                sequence_length = sum(len(seq) for seq in current_sequence)
                
                if sequence_length <= max_length:
                    outfile.write(current_header + '\n')
                    for seq_line in current_sequence:
                        outfile.write(seq_line + '\n')
                    sequences_kept += 1
                else:
                    sequences_removed += 1
                    print(f"Removed sequence: {current_header.split()[0]} (length: {sequence_length:,} bases)")
    
    except FileNotFoundError:
        print(f"Error: Input file '{input_file}' not found.")
        return
    except Exception as e:
        print(f"Error processing file: {e}")
        return
    
    print(f"\nFiltering complete!")
    print(f"Sequences kept: {sequences_kept}")
    print(f"Sequences removed: {sequences_removed}")
    print(f"Output written to: {output_file}")

def main():
    # Configuration
    input_filename = "GWH_all_genomes_processed.fasta"
    output_filename = "GWH_all_genomes_processed2.fasta"
    max_length = 1000000000  # 1 billion bases
    
    print(f"Processing FASTA file: {input_filename}")
    print(f"Maximum sequence length: {max_length:,} bases")
    print(f"Output file: {output_filename}")
    print("-" * 50)
    
    filter_fasta_by_length(input_filename, output_filename, max_length)

if __name__ == "__main__":
    main()
