#!/bin/bash

# Script to concatenate all .fna files in the current directory (OUTPUT folder)

output_file="GTDB_GCF_all.fna"
current_dir=$(pwd)

echo "=== FNA File Concatenation Script ==="
echo "Current directory: $current_dir"
echo "Output file: $output_file"
echo ""

# Check if there are any .fna files in the current directory
fna_files=(*.fna)
if [ ! -e "${fna_files[0]}" ]; then
    echo "Error: No .fna files found in the current directory!"
    echo "Please make sure you are in the OUTPUT folder containing .fna files."
    exit 1
fi

# Count the number of .fna files
file_count=${#fna_files[@]}
echo "Found $file_count .fna files to concatenate"

# Remove output file if it already exists
if [ -f "$output_file" ]; then
    echo "Removing existing $output_file..."
    rm "$output_file"
fi

echo ""
echo "=== Starting concatenation process ==="

# Counter for progress tracking
processed_count=0
total_sequences=0

# Concatenate all .fna files
for fna_file in *.fna; do
    if [ -f "$fna_file" ]; then
        echo "Processing: $fna_file"
        
        # Count sequences in current file (count lines starting with >)
        seq_count=$(grep -c "^>" "$fna_file" 2>/dev/null || echo "0")
        total_sequences=$((total_sequences + seq_count))
        
        # Append file contents to output
        cat "$fna_file" >> "$output_file"
        
        # Add a newline between files to ensure proper separation
        echo "" >> "$output_file"
        
        ((processed_count++))
        echo "  ✓ Added $seq_count sequences ($processed_count/$file_count files processed)"
    fi
done

echo ""
echo "=== Concatenation Summary ==="
echo "Files processed: $processed_count"
echo "Total sequences: $total_sequences"
echo "Output file: $output_file"

# Check if concatenation was successful
if [ -f "$output_file" ] && [ -s "$output_file" ]; then
    file_size=$(du -h "$output_file" | cut -f1)
    line_count=$(wc -l < "$output_file")
    sequence_count=$(grep -c "^>" "$output_file")
    
    echo "File size: $file_size"
    echo "Total lines: $line_count"
    echo "Total sequences (headers): $sequence_count"
    echo ""
    echo "✓ Concatenation completed successfully!"
    echo "All .fna files have been merged into: $output_file"
else
    echo "✗ Error: Concatenation failed or output file is empty!"
    exit 1
fi

# Optional: Show first few lines of the output file
echo ""
echo "=== First 10 lines of $output_file ==="
head -10 "$output_file"
echo "..."
