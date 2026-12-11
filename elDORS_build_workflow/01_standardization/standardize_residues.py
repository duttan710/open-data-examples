#!/usr/bin/env python3
"""
FASTA Sequence Processor
Processes FASTA sequences to:
1. Search for 'U' (uridine) residues
2. Convert 'U' to 'T' 
3. Convert any non-standard nucleotides to 'N'
4. Generate a detailed report
"""
import sys


def read_fasta(filename):
    """Read FASTA file and return sequences as a dictionary."""
    sequences = {}
    current_header = None
    current_sequence = ""
    
    try:
        with open(filename, 'r') as file:
            for line in file:
                line = line.strip()
                if line.startswith('>'):
                    # Save previous sequence if exists
                    if current_header:
                        sequences[current_header] = current_sequence
                    # Start new sequence
                    current_header = line[1:]  # Remove '>' character
                    current_sequence = ""
                else:
                    current_sequence += line.upper()  # Convert to uppercase
            
            # Save the last sequence
            if current_header:
                sequences[current_header] = current_sequence
                
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    except Exception as e:
        print(f"Error reading file: {e}")
        return None
    
    return sequences

def process_sequences(sequences):
    """Process sequences to find and convert non-standard nucleotides."""
    results = {
        'u_found': [],
        'other_chars_found': [],
        'processed_sequences': {}
    }
    
    valid_nucleotides = set(['A', 'T', 'G', 'C', 'U', 'N'])
    
    for header, sequence in sequences.items():
        original_sequence = sequence
        u_count = sequence.count('U')
        
        # Track U residues
        if u_count > 0:
            results['u_found'].append({
                'header': header,
                'count': u_count,
                'positions': [i+1 for i, char in enumerate(sequence) if char == 'U']
            })
        
        # Find non-standard characters (excluding A, T, G, C, U, N)
        non_standard_chars = set(sequence) - valid_nucleotides
        if non_standard_chars:
            char_counts = {char: sequence.count(char) for char in non_standard_chars}
            results['other_chars_found'].append({
                'header': header,
                'characters': char_counts
            })
        
        # Convert U to T
        processed_sequence = sequence.replace('U', 'T')
        
        # Convert non-standard characters to N
        final_sequence = ""
        for char in processed_sequence:
            if char in ['A', 'T', 'G', 'C', 'N']:
                final_sequence += char
            else:
                final_sequence += 'N'
        
        results['processed_sequences'][header] = final_sequence
    
    return results

def write_results_file(results, filename="search_results.dat"):
    """Write detailed results to a file."""
    try:
        with open(filename, 'w') as file:
            file.write("FASTA SEQUENCE PROCESSING RESULTS\n")
            file.write("=" * 50 + "\n\n")
            
            # Summary
            total_sequences = len(results['processed_sequences'])
            sequences_with_u = len(results['u_found'])
            sequences_with_other = len(results['other_chars_found'])
            
            file.write(f"SUMMARY:\n")
            file.write(f"Total sequences processed: {total_sequences}\n")
            file.write(f"Sequences containing 'U' residues: {sequences_with_u}\n")
            file.write(f"Sequences containing non-standard nucleotides: {sequences_with_other}\n\n")
            
            # U residue details
            if results['u_found']:
                file.write("URIDINE ('U') RESIDUES FOUND:\n")
                file.write("-" * 30 + "\n")
                for entry in results['u_found']:
                    file.write(f"Sequence: {entry['header']}\n")
                    file.write(f"  Count: {entry['count']} 'U' residues\n")
                    file.write(f"  Positions: {', '.join(map(str, entry['positions']))}\n\n")
            else:
                file.write("No 'U' residues found in any sequence.\n\n")
            
            # Non-standard character details
            if results['other_chars_found']:
                file.write("NON-STANDARD NUCLEOTIDES FOUND:\n")
                file.write("-" * 35 + "\n")
                for entry in results['other_chars_found']:
                    file.write(f"Sequence: {entry['header']}\n")
                    for char, count in entry['characters'].items():
                        file.write(f"  '{char}': {count} occurrences\n")
                    file.write("\n")
            else:
                file.write("No non-standard nucleotides found.\n\n")
            
            file.write("PROCESSING ACTIONS TAKEN:\n")
            file.write("-" * 25 + "\n")
            file.write("1. All 'U' residues converted to 'T'\n")
            file.write("2. All non-standard nucleotides converted to 'N'\n")
            file.write("3. Processed sequences saved to 'nt_processed.fasta'\n")
            
    except Exception as e:
        print(f"Error writing results file: {e}")

def write_processed_fasta(sequences):
    """Write processed sequences to standard output for redirection."""
    try:
        for header, sequence in sequences.items():
            sys.stdout.write(f">{header}\n")
            # Write sequence in lines of 80 characters
            for i in range(0, len(sequence), 80):
                sys.stdout.write(sequence[i:i+80] + "\n")
    except Exception as e:
        print(f"Error writing processed FASTA file: {e}", file=sys.stderr)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 standardize_residues.py <input.fasta> > <output.fasta>", file=sys.stderr)
        sys.exit(1)
        
    input_file = sys.argv[1]
    
    print("FASTA Sequence Processor", file=sys.stderr)
    print("=" * 30, file=sys.stderr)
    print(f"Reading file: {input_file}", file=sys.stderr)
    
    # Read FASTA file
    sequences = read_fasta(input_file)
    if sequences is None:
        return
    
    print(f"Found {len(sequences)} sequences", file=sys.stderr)
    
    # Process sequences
    print("Processing sequences...", file=sys.stderr)
    results = process_sequences(sequences)
    
    # Write results file
    print("Writing results to search_results.dat...", file=sys.stderr)
    write_results_file(results)
    
    # Write processed FASTA file to standard output (redirected to file by > )
    print("Writing processed sequences to standard output...", file=sys.stderr)
    write_processed_fasta(results['processed_sequences'])
    
    # Print summary to console (stderr so it doesn't end up in the fasta file)
    print("\nPROCESSING SUMMARY:", file=sys.stderr)
    print(f"Total sequences: {len(results['processed_sequences'])}", file=sys.stderr)
    print(f"Sequences with 'U' residues: {len(results['u_found'])}", file=sys.stderr)
    print(f"Sequences with non-standard nucleotides: {len(results['other_chars_found'])}", file=sys.stderr)
    
    if results['u_found']:
        total_u = sum(entry['count'] for entry in results['u_found'])
        print(f"Total 'U' residues converted to 'T': {total_u}", file=sys.stderr)
    
    if results['other_chars_found']:
        total_other = sum(sum(entry['characters'].values()) for entry in results['other_chars_found'])
        print(f"Total non-standard nucleotides converted to 'N': {total_other}", file=sys.stderr)
    
    print("\nFiles generated:", file=sys.stderr)
    print("- search_results.dat (detailed report)", file=sys.stderr)
    print("- Standard output (captured in your > output.fasta file)", file=sys.stderr)
    print("\nProcessing complete!", file=sys.stderr)

if __name__ == "__main__":
    main()
