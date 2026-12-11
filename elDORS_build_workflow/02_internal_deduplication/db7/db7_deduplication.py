#!/usr/bin/env python3
"""
Large FASTA Deduplication Tool
Removes 100% duplicate sequences from large gzipped FASTA files,
including reverse complement duplicates.
"""

import gzip
import hashlib
import argparse
import sys
import os
import time
from typing import Dict, Set, Tuple, Generator, Optional
from collections import defaultdict
import gc

class FastaDeduplicator:
    def __init__(self, chunk_size: int = 8192):
        self.chunk_size = chunk_size
        self.sequence_hashes: Dict[str, str] = {}  # hash -> first_sequence_id
        self.duplicate_count = 0
        self.total_sequences = 0
        self.output_sequences = 0
        self.invalid_sequences = 0
        
    def reverse_complement(self, sequence: str) -> str:
        """Generate reverse complement of DNA sequence (A,T,G,C,N)."""
        # Translation table for DNA bases (optimized for A,T,G,C,N)
        complement_table = str.maketrans('ATGCNatgcn', 'TACGNtacgn')
        
        try:
            return sequence.translate(complement_table)[::-1]
        except Exception:
            # Fallback method if translation fails
            complement = {'A': 'T', 'T': 'A', 'G': 'C', 'C': 'G', 'N': 'N',
                         'a': 't', 't': 'a', 'g': 'c', 'c': 'g', 'n': 'n'}
            return ''.join(complement.get(base, base) for base in reversed(sequence))
    
    def validate_dna_sequence(self, sequence: str) -> bool:
        """Validate that sequence contains only valid DNA bases (A,T,G,C,N)."""
        valid_bases = set('ATGCNatgcn')
        return all(base in valid_bases for base in sequence)
    
    def get_sequence_hash(self, sequence: str) -> str:
        """Generate SHA256 hash of sequence (optimized for DNA)."""
        # Convert to uppercase for consistent hashing
        normalized_seq = sequence.upper()
        return hashlib.sha256(normalized_seq.encode('ascii')).hexdigest()
    
    def get_canonical_hash(self, sequence: str) -> Tuple[str, bool]:
        """
        Get canonical hash for sequence and its reverse complement.
        Returns (hash, is_reverse_complement)
        """
        seq_hash = self.get_sequence_hash(sequence)
        rev_comp = self.reverse_complement(sequence)
        rev_hash = self.get_sequence_hash(rev_comp)
        
        # Use lexicographically smaller hash as canonical
        if seq_hash <= rev_hash:
            return seq_hash, False
        else:
            return rev_hash, True
    
    def parse_fasta_records(self, file_handle) -> Generator[Tuple[str, str], None, None]:
        """
        Memory-efficient FASTA parser that yields (header, sequence) tuples.
        """
        header = None
        sequence_lines = []
        
        for line in file_handle:
            line = line.strip()
            if not line:
                continue
                
            if line.startswith('>'):
                # If we have a previous sequence, yield it
                if header is not None:
                    sequence = ''.join(sequence_lines)
                    yield header, sequence
                
                # Start new sequence
                header = line[1:]  # Remove '>'
                sequence_lines = []
            else:
                sequence_lines.append(line)
        
        # Yield the last sequence
        if header is not None:
            sequence = ''.join(sequence_lines)
            yield header, sequence
    
    def process_file(self, input_file: str, output_file: str, 
                    progress_interval: int = 10000, validate_dna: bool = False) -> Dict[str, int]:
        """
        Process the input FASTA file and write deduplicated output.
        """
        print(f"Processing: {input_file}")
        print(f"Output: {output_file}")
        
        start_time = time.time()
        
        try:
            # Open input file (auto-detect .gz, .fasta, .fa formats)
            if input_file.endswith('.gz'):
                input_handle = gzip.open(input_file, 'rt', encoding='utf-8')
                print(f"Reading compressed input: {input_file}")
            elif input_file.endswith(('.fasta', '.fa', '.fas', '.fna')):
                input_handle = open(input_file, 'r', encoding='utf-8')
                print(f"Reading uncompressed input: {input_file}")
            else:
                # Try to open as regular file anyway
                input_handle = open(input_file, 'r', encoding='utf-8')
                print(f"Reading input file: {input_file}")
            
            # Open output file (auto-detect .gz, .fasta, .fa formats)
            if output_file.endswith('.gz'):
                output_handle = gzip.open(output_file, 'wt', encoding='utf-8')
                print(f"Writing compressed output: {output_file}")
            elif output_file.endswith(('.fasta', '.fa', '.fas', '.fna')):
                output_handle = open(output_file, 'w', encoding='utf-8')
                print(f"Writing uncompressed output: {output_file}")
            else:
                # Default to uncompressed
                output_handle = open(output_file, 'w', encoding='utf-8')
                print(f"Writing output file: {output_file}")
            
            # Track duplicates by type
            duplicate_types = defaultdict(int)
            
            with input_handle, output_handle:
                for header, sequence in self.parse_fasta_records(input_handle):
                    self.total_sequences += 1
                    
                    # Progress reporting
                    if self.total_sequences % progress_interval == 0:
                        elapsed = time.time() - start_time
                        rate = self.total_sequences / elapsed
                        print(f"Processed {self.total_sequences:,} sequences "
                              f"({rate:.1f} seq/sec). Duplicates: {self.duplicate_count:,}")
                        gc.collect()  # Force garbage collection
                    
                    # Skip empty sequences
                    if not sequence:
                        continue
                    
                    # Validate DNA sequence (optional - enable with --validate flag)
                    if validate_dna and not self.validate_dna_sequence(sequence):
                        self.invalid_sequences += 1
                        print(f"Warning: Invalid DNA sequence in {header}: contains non-ATGCN characters")
                        continue
                    
                    # Get canonical hash
                    canonical_hash, is_reverse = self.get_canonical_hash(sequence)
                    
                    # Check if this hash already exists
                    if canonical_hash in self.sequence_hashes:
                        self.duplicate_count += 1
                        if is_reverse:
                            duplicate_types['reverse_complement'] += 1
                        else:
                            duplicate_types['forward'] += 1
                        continue
                    
                    # Store hash and write sequence
                    self.sequence_hashes[canonical_hash] = header
                    output_handle.write(f">{header}\n")
                    
                    # Write sequence in chunks to handle very long sequences
                    for i in range(0, len(sequence), 80):
                        output_handle.write(sequence[i:i+80] + '\n')
                    
                    self.output_sequences += 1
            
            # Generate summary
            end_time = time.time()
            processing_time = end_time - start_time
            
            summary = {
                'total_input_sequences': self.total_sequences,
                'unique_sequences': self.output_sequences,
                'duplicate_sequences': self.duplicate_count,
                'invalid_sequences': self.invalid_sequences,
                'forward_duplicates': duplicate_types['forward'],
                'reverse_complement_duplicates': duplicate_types['reverse_complement'],
                'processing_time_seconds': processing_time,
                'sequences_per_second': self.total_sequences / processing_time if processing_time > 0 else 0
            }
            
            return summary
            
        except Exception as e:
            print(f"Error processing file: {e}")
            sys.exit(1)
    
    def print_summary(self, summary: Dict[str, int], input_file: str, output_file: str):
        """Print deduplication summary."""
        print("\n" + "="*60)
        print("FASTA DEDUPLICATION SUMMARY")
        print("="*60)
        print(f"Input file: {input_file}")
        print(f"Output file: {output_file}")
        print(f"Input file size: {self.get_file_size(input_file)}")
        print(f"Output file size: {self.get_file_size(output_file)}")
        print("-"*60)
        print(f"Total input sequences: {summary['total_input_sequences']:,}")
        print(f"Unique sequences written: {summary['unique_sequences']:,}")
        print(f"Total duplicates removed: {summary['duplicate_sequences']:,}")
        print(f"  - Forward duplicates: {summary['forward_duplicates']:,}")
        print(f"  - Reverse complement duplicates: {summary['reverse_complement_duplicates']:,}")
        if summary['invalid_sequences'] > 0:
            print(f"Invalid DNA sequences skipped: {summary['invalid_sequences']:,}")
        
        if summary['total_input_sequences'] > 0:
            dup_percent = (summary['duplicate_sequences'] / summary['total_input_sequences']) * 100
            print(f"Duplication rate: {dup_percent:.2f}%")
        
        print("-"*60)
        print(f"Processing time: {summary['processing_time_seconds']:.2f} seconds")
        print(f"Processing rate: {summary['sequences_per_second']:.1f} sequences/second")
        print("="*60)
    
    def get_file_size(self, filepath: str) -> str:
        """Get human-readable file size."""
        try:
            size = os.path.getsize(filepath)
            for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
                if size < 1024.0:
                    return f"{size:.1f} {unit}"
                size /= 1024.0
            return f"{size:.1f} PB"
        except OSError:
            return "Unknown"

def main():
    parser = argparse.ArgumentParser(
        description="Remove duplicate sequences from large FASTA files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compressed input and output
  python db1_deduplication.py -i input.fasta.gz -o output.fasta.gz
  
  # Uncompressed input and output
  python db1_deduplication.py -i input.fasta -o output.fasta
  
  # Mixed formats (compressed input, uncompressed output)
  python db1_deduplication.py -i large_file.fa.gz -o clean_file.fasta
  
  # With DNA residue validation and custom progress
  python db1_deduplication.py -i input.fasta -o output.fasta --validate --progress 50000
        """
    )
    
    parser.add_argument('-i', '--input', required=True,
                       help='Input FASTA file (.fasta, .fa, .fas, .fna, or .gz compressed)')
    parser.add_argument('-o', '--output', required=True,
                       help='Output FASTA file (.fasta, .fa, .fas, .fna, or .gz compressed)')
    parser.add_argument('--validate', action='store_true',
                       help='Validate that sequences contain only A,T,G,C,N (slower but safer)')
    parser.add_argument('--progress', type=int, default=10000,
                       help='Progress reporting interval (default: 10000)')
    parser.add_argument('--chunk-size', type=int, default=8192,
                       help='File reading chunk size (default: 8192)')
    
    args = parser.parse_args()
    
    # Validate input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' does not exist.")
        sys.exit(1)
    
    # Create output directory if needed
    output_dir = os.path.dirname(args.output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Initialize deduplicator
    deduplicator = FastaDeduplicator(chunk_size=args.chunk_size)
    
    # Enable validation if requested
    if args.validate:
        print("DNA sequence validation enabled (A,T,G,C,N only)")
    
    # Process file
    summary = deduplicator.process_file(args.input, args.output, args.progress, args.validate)
    
    # Print summary
    deduplicator.print_summary(summary, args.input, args.output)

if __name__ == "__main__":
    main()
