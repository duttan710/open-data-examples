def analyze_fasta(filename):
    """
    Analyze a FASTA file and return statistics about the sequences.
    
    Args:
        filename (str): Path to the FASTA file
    
    Returns:
        dict: Dictionary containing analysis results
    """
    try:
        with open(filename, 'r') as file:
            sequences = []
            current_sequence = ""
            
            for line in file:
                line = line.strip()
                
                # Check if line is a header (starts with >)
                if line.startswith('>'):
                    # If we have a current sequence, save it
                    if current_sequence:
                        sequences.append(current_sequence)
                        current_sequence = ""
                else:
                    # Add sequence data (remove any whitespace)
                    current_sequence += line.replace(' ', '')
            
            # Don't forget the last sequence
            if current_sequence:
                sequences.append(current_sequence)
        
        # Calculate statistics
        if not sequences:
            return {
                'num_sequences': 0,
                'min_length': 0,
                'max_length': 0,
                'total_nucleobases': 0,
                'sequence_lengths': []
            }
        
        sequence_lengths = [len(seq) for seq in sequences]
        
        results = {
            'num_sequences': len(sequences),
            'min_length': min(sequence_lengths),
            'max_length': max(sequence_lengths),
            'total_nucleobases': sum(sequence_lengths),
            'sequence_lengths': sequence_lengths
        }
        
        return results
        
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found.")
        return None
    except Exception as e:
        print(f"Error reading file: {e}")
        return None


def save_fasta_stats(filename, output_file="results.dat"):
    """
    Analyze FASTA file and save statistics to a results file.
    
    Args:
        filename (str): Path to the FASTA file
        output_file (str): Path to the output results file (default: results.dat)
    """
    print(f"Analyzing FASTA file: {filename}")
    
    results = analyze_fasta(filename)
    
    if results is None:
        print("Analysis failed. No output file created.")
        return
    
    try:
        with open(output_file, 'w') as f:
            f.write(f"FASTA File Analysis Results\n")
            f.write(f"==========================\n")
            f.write(f"Input file: {filename}\n")
            f.write(f"Analysis date: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write(f"Number of sequences: {results['num_sequences']}\n")
            f.write(f"Minimum sequence length: {results['min_length']} nucleobases\n")
            f.write(f"Maximum sequence length: {results['max_length']} nucleobases\n")
            f.write(f"Total nucleobases: {results['total_nucleobases']}\n")
            
            if results['num_sequences'] > 0:
                avg_length = results['total_nucleobases'] / results['num_sequences']
                f.write(f"Average sequence length: {avg_length:.2f} nucleobases\n")
            
            f.write(f"\nIndividual sequence lengths:\n")
            for i, length in enumerate(results['sequence_lengths'], 1):
                f.write(f"Sequence {i}: {length} nucleobases\n")
        
        print(f"Analysis complete! Results saved to: {output_file}")
        
    except Exception as e:
        print(f"Error writing to output file: {e}")


# Example usage
if __name__ == "__main__":
    # Replace 'your_file.fasta' with the actual path to your FASTA file
    fasta_file = "IMGVR_all_nucleotides_processed.fasta"  # Change this to your FASTA file path
    save_fasta_stats(fasta_file)  # Results will be saved to results.dat
