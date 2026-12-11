def analyze_fasta(filename):
    """
    Analyze a FASTA file and return statistics about the sequences.
    
    Args:
        filename (str): Path to the FASTA file
    
    Returns:
        dict: Dictionary containing analysis results
    """
    # Try different encodings in case of encoding issues
    encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
    
    for encoding in encodings:
        try:
            print(f"Trying encoding: {encoding}")
            
            with open(filename, 'r', encoding=encoding, errors='ignore') as file:
                sequences = []
                current_sequence = ""
                line_count = 0
                sequence_count = 0
                
                for line in file:
                    line_count += 1
                    if line_count % 100000 == 0:  # Progress indicator for large files
                        print(f"Processed {line_count} lines, found {sequence_count} sequences so far...")
                    
                    line = line.strip()
                    
                    # Skip empty lines
                    if not line:
                        continue
                    
                    # Check if line is a header (starts with >)
                    if line.startswith('>'):
                        sequence_count += 1
                        if sequence_count % 1000 == 0:  # Progress for sequence headers
                            print(f"Processing sequence {sequence_count}...")
                        
                        # If we have a current sequence, save its length only (memory efficient)
                        if current_sequence:
                            sequences.append(len(current_sequence))
                            current_sequence = ""
                    else:
                        # Add sequence data length (remove any whitespace)
                        clean_line = line.replace(' ', '').replace('\t', '')
                        current_sequence += clean_line
                
                # Don't forget the last sequence
                if current_sequence:
                    sequences.append(len(current_sequence))
                
                print(f"File successfully read with {encoding} encoding")
                print(f"Total lines processed: {line_count}")
                print(f"Total sequences found: {len(sequences)}")
                break
                
        except UnicodeDecodeError:
            print(f"Failed with {encoding} encoding, trying next...")
            continue
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return None
        except MemoryError:
            print(f"Memory error - file too large. Using streaming approach...")
            return analyze_fasta_streaming(filename)
        except Exception as e:
            print(f"Error with {encoding} encoding: {e}")
            if encoding == encodings[-1]:  # Last encoding attempt
                print(f"All encoding attempts failed. Error: {e}")
                return None
            continue
    
    # Calculate statistics
    if not sequences:
        return {
            'num_sequences': 0,
            'min_length': 0,
            'max_length': 0,
            'total_nucleobases': 0,
            'sequence_lengths': []
        }
    
    results = {
        'num_sequences': len(sequences),
        'min_length': min(sequences),
        'max_length': max(sequences),
        'total_nucleobases': sum(sequences),
        'sequence_lengths': sequences
    }
    
    return results


def analyze_fasta_streaming(filename):
    """
    Memory-efficient analysis for very large FASTA files.
    """
    try:
        print("Using streaming analysis for large file...")
        
        with open(filename, 'r', encoding='utf-8', errors='ignore') as file:
            num_sequences = 0
            min_length = float('inf')
            max_length = 0
            total_nucleobases = 0
            current_length = 0
            sequence_lengths = []
            
            for line_num, line in enumerate(file, 1):
                if line_num % 500000 == 0:
                    print(f"Processed {line_num} lines, {num_sequences} sequences...")
                
                line = line.strip()
                if not line:
                    continue
                
                if line.startswith('>'):
                    # Process previous sequence
                    if current_length > 0:
                        num_sequences += 1
                        sequence_lengths.append(current_length)
                        total_nucleobases += current_length
                        min_length = min(min_length, current_length)
                        max_length = max(max_length, current_length)
                        current_length = 0
                else:
                    clean_line = line.replace(' ', '').replace('\t', '')
                    current_length += len(clean_line)
            
            # Process last sequence
            if current_length > 0:
                num_sequences += 1
                sequence_lengths.append(current_length)
                total_nucleobases += current_length
                min_length = min(min_length, current_length)
                max_length = max(max_length, current_length)
        
        if min_length == float('inf'):
            min_length = 0
        
        return {
            'num_sequences': num_sequences,
            'min_length': min_length,
            'max_length': max_length,
            'total_nucleobases': total_nucleobases,
            'sequence_lengths': sequence_lengths
        }
        
    except Exception as e:
        print(f"Streaming analysis failed: {e}")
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
    # Replace filename with the actual path to your FASTA file
    fasta_file = "all_Mgnify_genomes_processed.fasta"  # Change this to your FASTA file path or name of the file (if located in the same folder as this python script)
    save_fasta_stats(fasta_file)  # Results will be saved to results.dat
