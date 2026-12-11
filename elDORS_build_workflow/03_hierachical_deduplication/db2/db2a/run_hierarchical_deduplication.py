#!/usr/bin/env python3
"""
FASTA Database Cross-Deduplication Tool
Removes sequences from a query database if they exist (including reverse complements) 
in one or more target databases.
"""

import gzip
import hashlib
import argparse
import sys
import os
import time
from typing import Dict, Set, List, Generator, Tuple
from collections import defaultdict
import gc

class FastaDatabaseDeduplicator:
    def __init__(self, chunk_size: int = 8192):
        self.chunk_size = chunk_size
        self.target_hashes: Set[str] = set()  # All hashes from target databases
        self.query_processed = 0
        self.query_duplicates = 0
        self.query_unique = 0
        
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
    
    def get_sequence_hash(self, sequence: str) -> str:
        """Generate SHA256 hash of sequence (optimized for DNA)."""
        # Convert to uppercase for consistent hashing
        normalized_seq = sequence.upper()
        return hashlib.sha256(normalized_seq.encode('ascii')).hexdigest()
    
    def get_canonical_hash(self, sequence: str) -> str:
        """
        Get canonical hash for sequence and its reverse complement.
        Returns the lexicographically smaller hash.
        """
        seq_hash = self.get_sequence_hash(sequence)
        rev_comp = self.reverse_complement(sequence)
        rev_hash = self.get_sequence_hash(rev_comp)
        
        # Use lexicographically smaller hash as canonical
        return min(seq_hash, rev_hash)
    
    def validate_dna_sequence(self, sequence: str) -> bool:
        """Validate that sequence contains only valid DNA bases (A,T,G,C,N)."""
        valid_bases = set('ATGCNatgcn')
        return all(base in valid_bases for base in sequence)
    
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
    
    def open_fasta_file(self, filepath: str):
        """Open FASTA file (handles both compressed and uncompressed)."""
        if filepath.endswith('.gz'):
            return gzip.open(filepath, 'rt', encoding='utf-8')
        elif filepath.endswith(('.fasta', '.fa', '.fas', '.fna')):
            return open(filepath, 'r', encoding='utf-8')
        else:
            # Try to open as regular file
            return open(filepath, 'r', encoding='utf-8')
    
    def load_target_databases(self, target_files: List[str], 
                            progress_interval: int = 10000,
                            validate_dna: bool = False) -> Dict[str, int]:
        """
        Load all target databases and build hash set.
        """
        print("="*60)
        print("LOADING TARGET DATABASES")
        print("="*60)
        
        total_target_sequences = 0
        invalid_sequences = 0
        database_stats = {}
        
        start_time = time.time()
        
        for i, target_file in enumerate(target_files, 1):
            print(f"\nLoading target database {i}/{len(target_files)}: {target_file}")
            
            if not os.path.exists(target_file):
                print(f"Warning: Target file '{target_file}' does not exist. Skipping.")
                continue
            
            db_sequences = 0
            db_start_time = time.time()
            
            try:
                with self.open_fasta_file(target_file) as file_handle:
                    for header, sequence in self.parse_fasta_records(file_handle):
                        total_target_sequences += 1
                        db_sequences += 1
                        
                        # Progress reporting
                        if total_target_sequences % progress_interval == 0:
                            elapsed = time.time() - start_time
                            rate = total_target_sequences / elapsed
                            print(f"  Loaded {total_target_sequences:,} target sequences "
                                  f"({rate:.1f} seq/sec)")
                            gc.collect()
                        
                        # Skip empty sequences
                        if not sequence:
                            continue
                        
                        # Validate DNA sequence if requested
                        if validate_dna and not self.validate_dna_sequence(sequence):
                            invalid_sequences += 1
                            continue
                        
                        # Get canonical hash and add to target set
                        canonical_hash = self.get_canonical_hash(sequence)
                        self.target_hashes.add(canonical_hash)
                
                db_elapsed = time.time() - db_start_time
                database_stats[target_file] = {
                    'sequences': db_sequences,
                    'time_seconds': db_elapsed
                }
                print(f"  Completed: {db_sequences:,} sequences in {db_elapsed:.2f}s")
                
            except Exception as e:
                print(f"Error loading target database '{target_file}': {e}")
                continue
        
        end_time = time.time()
        total_time = end_time - start_time
        
        print(f"\nTarget database loading summary:")
        print(f"  Total sequences loaded: {total_target_sequences:,}")
        print(f"  Unique hashes created: {len(self.target_hashes):,}")
        print(f"  Invalid sequences skipped: {invalid_sequences:,}")
        print(f"  Total loading time: {total_time:.2f} seconds")
        print(f"  Loading rate: {total_target_sequences/total_time:.1f} sequences/second")
        
        return {
            'total_target_sequences': total_target_sequences,
            'unique_target_hashes': len(self.target_hashes),
            'invalid_target_sequences': invalid_sequences,
            'database_stats': database_stats,
            'loading_time_seconds': total_time
        }
    
    def process_query_database(self, query_file: str, output_file: str,
                             progress_interval: int = 10000,
                             validate_dna: bool = False) -> Dict[str, int]:
        """
        Process query database and remove sequences that exist in target databases.
        """
        print("\n" + "="*60)
        print("PROCESSING QUERY DATABASE")
        print("="*60)
        print(f"Query file: {query_file}")
        print(f"Output file: {output_file}")
        
        if not os.path.exists(query_file):
            print(f"Error: Query file '{query_file}' does not exist.")
            sys.exit(1)
        
        start_time = time.time()
        duplicate_types = defaultdict(int)
        invalid_sequences = 0
        
        try:
            # Open query file
            query_handle = self.open_fasta_file(query_file)
            
            # Open output file
            if output_file.endswith('.gz'):
                output_handle = gzip.open(output_file, 'wt', encoding='utf-8')
            elif output_file.endswith(('.fasta', '.fa', '.fas', '.fna')):
                output_handle = open(output_file, 'w', encoding='utf-8')
            else:
                output_handle = open(output_file, 'w', encoding='utf-8')
            
            with query_handle, output_handle:
                for header, sequence in self.parse_fasta_records(query_handle):
                    self.query_processed += 1
                    
                    # Progress reporting
                    if self.query_processed % progress_interval == 0:
                        elapsed = time.time() - start_time
                        rate = self.query_processed / elapsed
                        print(f"Processed {self.query_processed:,} query sequences "
                              f"({rate:.1f} seq/sec). Removed: {self.query_duplicates:,}")
                        gc.collect()
                    
                    # Skip empty sequences
                    if not sequence:
                        continue
                    
                    # Validate DNA sequence if requested
                    if validate_dna and not self.validate_dna_sequence(sequence):
                        invalid_sequences += 1
                        print(f"Warning: Invalid DNA sequence in {header}")
                        continue
                    
                    # Get canonical hash
                    canonical_hash = self.get_canonical_hash(sequence)
                    
                    # Check if this hash exists in target databases
                    if canonical_hash in self.target_hashes:
                        self.query_duplicates += 1
                        
                        # Determine if it's forward or reverse complement duplicate
                        seq_hash = self.get_sequence_hash(sequence)
                        if canonical_hash == seq_hash:
                            duplicate_types['forward'] += 1
                        else:
                            duplicate_types['reverse_complement'] += 1
                        continue
                    
                    # Write unique sequence to output
                    output_handle.write(f">{header}\n")
                    
                    # Write sequence in chunks of 80 characters
                    for i in range(0, len(sequence), 80):
                        output_handle.write(sequence[i:i+80] + '\n')
                    
                    self.query_unique += 1
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            summary = {
                'query_sequences_processed': self.query_processed,
                'query_unique_sequences': self.query_unique,
                'query_duplicate_sequences': self.query_duplicates,
                'query_invalid_sequences': invalid_sequences,
                'forward_duplicates': duplicate_types['forward'],
                'reverse_complement_duplicates': duplicate_types['reverse_complement'],
                'processing_time_seconds': processing_time,
                'sequences_per_second': self.query_processed / processing_time if processing_time > 0 else 0
            }
            
            return summary
            
        except Exception as e:
            print(f"Error processing query file: {e}")
            sys.exit(1)
    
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
    
    def print_final_summary(self, target_stats: Dict, query_stats: Dict, 
                          query_file: str, target_files: List[str], output_file: str):
        """Print comprehensive deduplication summary."""
        print("\n" + "="*70)
        print("CROSS-DATABASE DEDUPLICATION SUMMARY")
        print("="*70)
        
        print(f"Query database: {query_file}")
        print(f"Target databases ({len(target_files)}):")
        for i, target_file in enumerate(target_files, 1):
            print(f"  {i}. {target_file}")
        print(f"Output file: {output_file}")
        
        print(f"\nFile sizes:")
        print(f"  Query input: {self.get_file_size(query_file)}")
        print(f"  Output: {self.get_file_size(output_file)}")
        
        print(f"\nTarget database statistics:")
        print(f"  Total target sequences: {target_stats['total_target_sequences']:,}")
        print(f"  Unique target hashes: {target_stats['unique_target_hashes']:,}")
        print(f"  Loading time: {target_stats['loading_time_seconds']:.2f} seconds")
        
        print(f"\nQuery processing statistics:")
        print(f"  Total query sequences: {query_stats['query_sequences_processed']:,}")
        print(f"  Unique sequences kept: {query_stats['query_unique_sequences']:,}")
        print(f"  Duplicate sequences removed: {query_stats['query_duplicate_sequences']:,}")
        print(f"    - Forward duplicates: {query_stats['forward_duplicates']:,}")
        print(f"    - Reverse complement duplicates: {query_stats['reverse_complement_duplicates']:,}")
        
        if query_stats['query_sequences_processed'] > 0:
            removal_rate = (query_stats['query_duplicate_sequences'] / query_stats['query_sequences_processed']) * 100
            retention_rate = (query_stats['query_unique_sequences'] / query_stats['query_sequences_processed']) * 100
            print(f"  Removal rate: {removal_rate:.2f}%")
            print(f"  Retention rate: {retention_rate:.2f}%")
        
        print(f"\nProcessing performance:")
        total_time = target_stats['loading_time_seconds'] + query_stats['processing_time_seconds']
        print(f"  Query processing time: {query_stats['processing_time_seconds']:.2f} seconds")
        print(f"  Total runtime: {total_time:.2f} seconds")
        print(f"  Query processing rate: {query_stats['sequences_per_second']:.1f} sequences/second")
        
        print("="*70)

def main():
    parser = argparse.ArgumentParser(
        description="Remove sequences from query database if they exist in target databases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Single target database
  python fasta_db_dedupe.py -q query.fasta -t target1.fasta -o non_redundant_query.fasta
  
  # Multiple target databases
  python fasta_db_dedupe.py -q query.fasta -t target1.fasta target2.fasta target3.fasta -o clean_query.fasta
  
  # With compressed files and validation
  python fasta_db_dedupe.py -q query.fasta.gz -t target1.fasta.gz target2.fasta -o output.fasta --validate
  
  # Custom progress reporting
  python fasta_db_dedupe.py -q query.fasta -t target.fasta -o output.fasta --progress 50000
        """
    )
    
    parser.add_argument('-q', '--query', required=True,
                       help='Query FASTA file (.fasta, .fa, .fas, .fna, or .gz compressed)')
    parser.add_argument('-t', '--targets', nargs='+', required=True,
                       help='Target FASTA database file(s) (.fasta, .fa, .fas, .fna, or .gz compressed)')
    parser.add_argument('-o', '--output', required=True,
                       help='Output FASTA file (.fasta, .fa, .fas, .fna, or .gz compressed)')
    parser.add_argument('--validate', action='store_true',
                       help='Validate that sequences contain only A,T,G,C,N (slower but safer)')
    parser.add_argument('--progress', type=int, default=10000,
                       help='Progress reporting interval (default: 10000)')
    parser.add_argument('--chunk-size', type=int, default=8192,
                       help='File reading chunk size (default: 8192)')
    
    args = parser.parse_args()
    
    # Validate input files exist
    if not os.path.exists(args.query):
        print(f"Error: Query file '{args.query}' does not exist.")
        sys.exit(1)
    
    for target_file in args.targets:
        if not os.path.exists(target_file):
            print(f"Error: Target file '{target_file}' does not exist.")
            sys.exit(1)
    
    # Create output directory if needed
    output_dir = os.path.dirname(args.output)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print("Cross-database FASTA deduplication starting...")
    if args.validate:
        print("DNA sequence validation enabled (A,T,G,C,N only)")
    
    # Initialize deduplicator
    deduplicator = FastaDatabaseDeduplicator(chunk_size=args.chunk_size)
    
    # Load target databases
    target_stats = deduplicator.load_target_databases(
        args.targets, args.progress, args.validate
    )
    
    # Process query database
    query_stats = deduplicator.process_query_database(
        args.query, args.output, args.progress, args.validate
    )
    
    # Print final summary
    deduplicator.print_final_summary(
        target_stats, query_stats, args.query, args.targets, args.output
    )

if __name__ == "__main__":
    main()
