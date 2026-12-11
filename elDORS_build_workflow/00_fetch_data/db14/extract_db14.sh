#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 01_extract_data / db14 (MARS / OMIX003037)
# Description:   Extracts all 30 downloaded .tgz archives to yield the 150 
#                individual MARS FASTA files. No concatenation is performed.
# ==============================================================================

echo "----------------------------------------------------------------------"
echo "Extracting MARS database archives..."
echo "----------------------------------------------------------------------"

# Gather all matching archives
ARCHIVES=(OMIX003037-*.tgz)
TOTAL=${#ARCHIVES[@]}
COUNT=0

# Check if archives exist before looping
if [[ ! -e "${ARCHIVES[0]}" ]]; then
    echo "Error: No OMIX003037-*.tgz files found in current directory." >&2
    exit 1
fi

for archive in "${ARCHIVES[@]}"; do
    ((COUNT++))
    echo "Extracting [$COUNT/$TOTAL]: $archive"
    tar -xzf "$archive"
done

echo "----------------------------------------------------------------------"
echo "✓ Extraction complete!"
# Count and verify the extracted MARS_*.fasta files
FASTA_COUNT=$(ls -1 MARS_*.fasta 2>/dev/null | wc -l)
echo "Found $FASTA_COUNT MARS FASTA files extracted."
echo "----------------------------------------------------------------------"
