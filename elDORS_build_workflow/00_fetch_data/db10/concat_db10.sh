#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / GWH (db10)
# Description:   Aggregates individual component FASTA files from their
#                respective download directories into a single master file.
# ==============================================================================

BASE_DIR="Individual_component_files_download"
OUT_FASTA="GWH_all_genomes.fasta"

# Define the explicit manifest of database components
COMPONENTS=(
    "Animals"
    "Archaea"
    "Bacteria"
    "Fungi"
    "Metagenomes"
    "Others"
    "Plants"
    "Protists"
    "Viruses"
)

echo "----------------------------------------------------------------------"
echo "Starting aggregation of GWH component files..."
echo "Base Directory: $BASE_DIR"
echo "Output File:    $OUT_FASTA"
echo "----------------------------------------------------------------------"

# Verify the base directory exists before starting
if [[ ! -d "$BASE_DIR" ]]; then
    echo "Error: Directory '$BASE_DIR' not found." >&2
    exit 1
fi

# Securely initialize a clean, empty master file
> "$OUT_FASTA"

# Loop through the components and append files safely
for COMPONENT in "${COMPONENTS[@]}"; do
    COMP_DIR="${BASE_DIR}/${COMPONENT}"
    
    if [[ -d "$COMP_DIR" ]]; then
        echo "Processing ${COMPONENT}..."
        # Locate all .fasta files inside the component directory (including subfolders)
        find "$COMP_DIR" -type f -name "*.fasta" -exec cat {} + >> "$OUT_FASTA"
    else
        echo "Warning: Expected directory '$COMP_DIR' is missing. Skipping..." >&2
    fi
done

echo "----------------------------------------------------------------------"
echo "✓ Master $OUT_FASTA created successfully!"
ls -lh "$OUT_FASTA"
echo "----------------------------------------------------------------------"
