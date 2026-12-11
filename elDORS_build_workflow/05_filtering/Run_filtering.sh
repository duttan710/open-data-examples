#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 05_Filtering
# Description:   Filters a database to retain only sequences between 10 and 4096 
#                base pairs using SeqKit.
# ==============================================================================

# Ensure the user provides a database name as an argument
if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <DB_NAME>"
    echo "Example: $0 db3"
    exit 1
fi

DB_NAME=$1
INPUT_FILE="Out_query_${DB_NAME}_nonred.fasta"
OUTPUT_FILE="Out_query_${DB_NAME}_nonred_filtered.fasta"

# Check if SeqKit is present
if [[ ! -f "./seqkit" ]]; then
    echo "Error: SeqKit executable './seqkit' not found in current directory."
    exit 1
fi

# Check if input file exists
if [[ ! -f "$INPUT_FILE" ]]; then
    echo "Error: Input file '$INPUT_FILE' not found!"
    exit 1
fi

echo "----------------------------------------------------------------------"
echo "Filtering $DB_NAME (Min: 10bp, Max: 4096bp)..."
echo "Input:  $INPUT_FILE"
echo "Output: $OUTPUT_FILE"
echo "----------------------------------------------------------------------"

# -g removes gaps, -m is minimum length, -M is maximum length
./seqkit seq -g -m 10 -M 4096 "$INPUT_FILE" > "$OUTPUT_FILE"

echo "✓ Filtering complete!"
