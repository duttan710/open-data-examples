#!/usr/bin/env python3
"""
FASTA Redundancy Removal Tool with Force Multiprocessing

This version forces multiprocessing to work correctly and includes debugging
to verify that multiple processes are actually being used.
"""

import argparse
import sys
import os
import time
from pathlib import Path
from multiprocessing import Pool, Process, Manager, cpu_count
from functools import partial
import signal

def init_worker():
    """Initialize worker process - ignore SIGINT"""
    signal.signal(signal.SIGINT, signal.SIG_IGN)

def reverse_complement(seq):
    """Generate reverse complement of a DNA sequence."""
    complement = {'A': 'T', 'T': 'A', 'G': 'C', 'C': 'G', 'N': 'N'}
    return ''.join(complement.get(base, base) for base in reversed(seq.upper()))

def parse_fasta(filepath):
    """Parse FASTA file and return dict of {header: sequence}."""
    sequences = {}
    current_header = None
    current_seq = []
    
    try:
        with open(filepath, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('>'):
                    if current_header:
                        sequences[current_header] = ''.join(current_seq)
                    current_header = line[1:]  # Remove '>'
                    current_seq = []
                elif line:
                    current_seq.append(line.upper())
            
            # Don't forget the last sequence
            if current_header:
                sequences[current_header] = ''.join(current_seq)
                
    except FileNotFoundError:
        print(f"Error: File '{filepath}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file '{filepath}': {e}")
        sys.exit(1)
    
    return sequences

def write_fasta(sequences, filepath):
    """Write sequences to FASTA file."""
    try:
        with open(filepath, 'w') as f:
            for header, seq in sequences.items():
                f.write(f">{header}\n")
                # Write sequence in 80-character lines
                for i in range(0, len(seq), 80):
                    f.write(seq[i:i+80] + '\n')
    except Exception as e:
        print(f"Error writing file '{filepath}': {e}")
        sys.exit(1)

def build_target_set(target_files):
    """Build a set of all sequences (forward and reverse complement) from target databases."""
    target_seqs = set()
    
    print(f"Loading target databases...")
    for target_file in target_files:
        print(f"  Loading {target_file}...")
        target_db = parse_fasta(target_file)
        
        for seq in target_db.values():
            # Add both forward and reverse complement
            target_seqs.add(seq)
            target_seqs.add(reverse_complement(seq))
    
    print(f"Loaded {len(target_seqs)} unique sequences (including reverse complements) from target databases.")
    return target_seqs

def check_sequence_batch_with_pid(args):
    """Check a batch of sequences against target set and report PID."""
    batch_id, seq_batch, target_seqs = args
    pid = os.getpid()
    
    print(f"  Batch {batch_id}: Processing {len(seq_batch)} sequences on PID {pid}")
    
    non_redundant = {}
    processed = 0
    
    for header, seq in seq_batch:
        # Check if sequence or its reverse complement exists in target
        if seq not in target_seqs and reverse_complement(seq) not in target_seqs:
            non_redundant[header] = seq
        
        processed += 1
        if processed % 1000 == 0:
            print(f"    Batch {batch_id} (PID {pid}): Processed {processed}/{len(seq_batch)} sequences")
    
    print(f"  Batch {batch_id} (PID {pid}): Completed - {len(non_redundant)} non-redundant sequences")
    return non_redundant

def test_multiprocessing(num_processes):
    """Test if multiprocessing is working correctly."""
    print(f"Testing multiprocessing with {num_processes} processes...")
    
    def test_worker(worker_id):
        pid = os.getpid()
        print(f"  Test worker {worker_id} running on PID {pid}")
        time.sleep(1)
        return f"Worker {worker_id} (PID {pid})"
    
    try:
        with Pool(processes=num_processes, initializer=init_worker) as pool:
            results = pool.map(test_worker, range(num_processes))
        
        unique_pids = set()
        for result in results:
            pid = result.split('PID ')[1].rstrip(')')
            unique_pids.add(pid)
        
        print(f"Test completed: {len(unique_pids)} unique PIDs detected")
        if len(unique_pids) >= min(num_processes, 2):
            print("✓ Multiprocessing is working correctly!")
            return True
        else:
            print("✗ Multiprocessing may not be working correctly")
            return False
            
    except Exception as e:
        print(f"✗ Multiprocessing test failed: {e}")
        return False

def process_sequences_parallel(query_sequences, target_seqs, num_processes):
    """Process sequences in parallel batches with debugging."""
    
    # Test multiprocessing first
    if not test_multiprocessing(num_processes):
        print("Warning: Multiprocessing test failed, but continuing anyway...")
    
    # Convert sequences to list for batching
    seq_items = list(query_sequences.items())
    
    # Calculate batch size - ensure we have enough batches
    min_batch_size = 50  # Smaller batches for better distribution
    total_batches = num_processes * 4  # 4 batches per process
    batch_size = max(min_batch_size, len(seq_items) // total_batches)
    
    # Create batches with IDs
    batches = []
    batch_id = 0
    for i in range(0, len(seq_items), batch_size):
        batch = seq_items[i:i + batch_size]
        batches.append((batch_id, batch, target_seqs))
        batch_id += 1
    
    print(f"Processing {len(seq_items)} sequences in {len(batches)} batches using {num_processes} processes...")
    print(f"Batch size: {batch_size} sequences per batch")
    print(f"Main process PID: {os.getpid()}")
    
    try:
        # Process batches in parallel
        with Pool(processes=num_processes, initializer=init_worker) as pool:
            results = pool.map(check_sequence_batch_with_pid, batches)
        
        # Combine results
        non_redundant_sequences = {}
        for batch_result in results:
            non_redundant_sequences.update(batch_result)
        
        return non_redundant_sequences
        
    except KeyboardInterrupt:
        print("\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"Error in parallel processing: {e}")
        print("Falling back to sequential processing...")
        return process_sequences_sequential(query_sequences, target_seqs)

def process_sequences_sequential(query_sequences, target_seqs):
    """Fallback sequential processing."""
    print("Processing sequences sequentially...")
    non_redundant = {}
    
    for i, (header, seq) in enumerate(query_sequences.items()):
        if seq not in target_seqs and reverse_complement(seq) not in target_seqs:
            non_redundant[header] = seq
        
        if (i + 1) % 1000 == 0:
            print(f"  Processed {i + 1}/{len(query_sequences)} sequences")
    
    return non_redundant

def main():
    parser = argparse.ArgumentParser(
        description="Remove redundant sequences from FASTA file by comparing against target databases",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python fasta_dedup.py input1.fa target1.fa -o non_redundant_input1.fa -t 12
    python fasta_dedup.py input1.fa target1.fa target2.fa -o output.fa -t 12
        """
    )
    
    parser.add_argument('query_input', help='Input FASTA file to remove redundancy from')
    parser.add_argument('target_dbs', nargs='+', help='Target database FASTA file(s) to compare against')
    parser.add_argument('-o', '--output', required=True, help='Output FASTA file for non-redundant sequences')
    parser.add_argument('-t', '--threads', type=int, default=min(12, cpu_count()), 
                       help=f'Number of CPU cores to use (default: {min(12, cpu_count())})')
    parser.add_argument('--test', action='store_true', help='Run multiprocessing test only')
    
    args = parser.parse_args()
    
    # Just run multiprocessing test
    if args.test:
        test_multiprocessing(args.threads)
        return
    
    # Validate input files
    if not Path(args.query_input).exists():
        print(f"Error: Query input file '{args.query_input}' not found.")
        sys.exit(1)
    
    for target_file in args.target_dbs:
        if not Path(target_file).exists():
            print(f"Error: Target database file '{target_file}' not found.")
            sys.exit(1)
    
    # Validate threads
    if args.threads < 1:
        print("Error: Number of threads must be at least 1.")
        sys.exit(1)
    
    # Limit threads to available CPU cores
    max_cores = cpu_count()
    if args.threads > max_cores:
        print(f"Warning: Requested {args.threads} threads, but only {max_cores} CPU cores available.")
        print(f"Using {max_cores} threads instead.")
        args.threads = max_cores
    
    start_time = time.time()
    
    print(f"FASTA Redundancy Removal Tool")
    print(f"System CPU cores: {cpu_count()}")
    print(f"Main process PID: {os.getpid()}")
    print(f"Query input: {args.query_input}")
    print(f"Target databases: {', '.join(args.target_dbs)}")
    print(f"Output file: {args.output}")
    print(f"Using {args.threads} CPU cores")
    print("-" * 70)
    
    # Load query sequences
    print("Loading query sequences...")
    query_sequences = parse_fasta(args.query_input)
    print(f"Loaded {len(query_sequences)} sequences from query file.")
    
    # Build target sequence set
    target_seqs = build_target_set(args.target_dbs)
    
    # Process sequences in parallel
    non_redundant_sequences = process_sequences_parallel(
        query_sequences, target_seqs, args.threads
    )
    
    # Write output
    print(f"Writing non-redundant sequences to {args.output}...")
    write_fasta(non_redundant_sequences, args.output)
    
    # Summary
    removed_count = len(query_sequences) - len(non_redundant_sequences)
    elapsed_time = time.time() - start_time
    
    print("-" * 70)
    print(f"Summary:")
    print(f"  Original sequences: {len(query_sequences)}")
    print(f"  Redundant sequences removed: {removed_count}")
    print(f"  Non-redundant sequences: {len(non_redundant_sequences)}")
    print(f"  Processing time: {elapsed_time:.2f} seconds")
    print(f"  Output saved to: {args.output}")
    
    if removed_count > 0:
        print(f"  Redundancy reduction: {removed_count/len(query_sequences)*100:.1f}%")

if __name__ == "__main__":
    main()
