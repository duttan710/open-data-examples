#!/bin/bash

# Script to remove 100% duplicate sequences from FASTA file using SeqKit
# Usage: bash deduplicate_with_seqkit.sh  [input fasta file]

# Default input file (modify as needed)
INPUT_FILE="${1:-input.fasta}"
OUTPUT_FILE="Output_non_red_db11.fasta"
LOG_FILE="deduplication.log"

# Function to display usage
usage() {
    echo "Usage: $0 [input_fasta_file]"
    echo "  input_fasta_file: Path to input FASTA file (default: input.fasta)"
    echo "  Output will be saved as: Output_non_red.fasta"
    echo ""
    echo "Example: $0 my_sequences.fasta"
    exit 1
}

# Check if help is requested
if [[ "$1" == "-h" || "$1" == "--help" ]]; then
    usage
fi

# Check if SeqKit is available
if [[ ! -f "./seqkit" ]]; then
    echo "Error: SeqKit executable './seqkit' not found in current directory"
    echo "Please ensure seqkit is in the current directory"
    exit 1
fi

# Check if input file exists
if [[ ! -f "$INPUT_FILE" ]]; then
    echo "Error: Input file '$INPUT_FILE' not found!"
    echo ""
    usage
fi

# Get initial statistics
echo "=== SeqKit Duplicate Removal Script ==="
echo "Input file: $INPUT_FILE"
echo "Output file: $OUTPUT_FILE"
echo "Log file: $LOG_FILE"
echo ""

# Count initial sequences
initial_count=$(./seqkit stats "$INPUT_FILE" | tail -n 1 | awk '{gsub(/,/, "", $4); print $4}')
echo "Initial sequence count: $initial_count"

# Start deduplication process
echo "Starting deduplication process..."
echo "$(date): Starting deduplication of $INPUT_FILE" > "$LOG_FILE"

# Remove duplicates using seqkit rmdup
# -s: by sequence (remove sequences with identical sequences)
# -D: save duplicated sequences to a file (optional)
# -d: save detailed information
./seqkit rmdup -s -o "$OUTPUT_FILE" "$INPUT_FILE" 2>&1 | tee -a "$LOG_FILE"
#./seqkit rmdup -s -P -o "$OUTPUT_FILE" "$INPUT_FILE" 2>&1 | tee -a "$LOG_FILE" #only positive strand

# Check if the command was successful
if [[ $? -eq 0 ]]; then
    echo "✓ Deduplication completed successfully!"
else
    echo "✗ Error occurred during deduplication"
    echo "Check $LOG_FILE for details"
    exit 1
fi

# Get final statistics
if [[ -f "$OUTPUT_FILE" ]]; then
    final_count=$(./seqkit stats "$OUTPUT_FILE" | tail -n 1 | awk '{gsub(/,/, "", $4); print $4}')
    duplicates_removed=$((initial_count - final_count))
    
    echo ""
    echo "=== Deduplication Summary ==="
    echo "Initial sequences: $initial_count"
    echo "Final sequences: $final_count"
    echo "Duplicates removed: $duplicates_removed"
    
    if [[ $initial_count -gt 0 ]]; then
        percentage=$(echo "scale=2; $duplicates_removed * 100 / $initial_count" | bc -l 2>/dev/null)
        if [[ -n "$percentage" ]]; then
            echo "Percentage duplicates: $percentage%"
        else
            # Fallback calculation using awk if bc is not available
            percentage=$(awk "BEGIN {printf \"%.2f\", $duplicates_removed * 100 / $initial_count}")
            echo "Percentage duplicates: $percentage%"
        fi
    fi
    
    echo ""
    echo "Output file: $OUTPUT_FILE"
    
    # Display file sizes
    input_size=$(du -h "$INPUT_FILE" | cut -f1)
    output_size=$(du -h "$OUTPUT_FILE" | cut -f1)
    echo "Input file size: $input_size"
    echo "Output file size: $output_size"
    
    # Log final statistics
    echo "$(date): Deduplication completed. Removed $duplicates_removed duplicates" >> "$LOG_FILE"
    
    # Show first few sequence headers as sample
    echo ""
    echo "Sample of non-redundant sequences:"
    ./seqkit seq -n "$OUTPUT_FILE" | head -5
    if [[ $final_count -gt 5 ]]; then
        echo "... and $((final_count - 5)) more sequences"
    fi
    
else
    echo "✗ Output file was not created"
    exit 1
fi

echo ""
echo "Process completed successfully!"
echo "Non-redundant sequences saved to: $OUTPUT_FILE"
