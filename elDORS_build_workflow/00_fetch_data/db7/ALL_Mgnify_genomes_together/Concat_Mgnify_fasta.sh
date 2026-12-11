#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify Master Concatenation)
# Description:   Dynamically finds and concatenates individual MGnify biome 
#                FASTA files into a single master genome file.
# Note:          Run this script from inside the ALL_Mgnify_genomes_together/ folder.
# ==============================================================================

BASE_DIR="../Individual_Mgnify_folders"
OUTPUT_FASTA="all_Mgnify_genomes.fasta"

echo "[1/3] Scanning ${BASE_DIR} for target FASTA files..."

# Dynamically find all files ending in 'all.fasta' inside the base directory
# 'mapfile' safely reads the found files into the INPUT_FILES array, handling spaces correctly
if [[ ! -d "$BASE_DIR" ]]; then
    echo "Error: Base directory $BASE_DIR does not exist!" >&2
    exit 1
fi

mapfile -t INPUT_FILES < <(find "${BASE_DIR}" -type f \( -name "*_all.fasta" -o -name "*_all.fa" \) | sort)

if [[ ${#INPUT_FILES[@]} -eq 0 ]]; then
    echo "Error: No files matching '*_all.fasta' were found in ${BASE_DIR}!" >&2
    echo "Please check the folder architecture." >&2
    exit 1
fi

echo "Found ${#INPUT_FILES[@]} files to concatenate:"
for file in "${INPUT_FILES[@]}"; do
    echo "  -> $file"
done

echo ""
echo "[2/3] Verifying file read permissions..."
MISSING_COUNT=0
for file in "${INPUT_FILES[@]}"; do
    if [[ ! -r "$file" ]]; then
        echo "Error: Cannot read file -> $file" >&2
        MISSING_COUNT=$((MISSING_COUNT + 1))
    fi
done

if [[ "$MISSING_COUNT" -gt 0 ]]; then
    echo "Aborting concatenation due to unreadable files." >&2
    exit 1
fi

echo "[3/3] Concatenating ${#INPUT_FILES[@]} MGnify biomes into ${OUTPUT_FASTA}..."
cat "${INPUT_FILES[@]}" > "${OUTPUT_FASTA}"

echo "----------------------------------------------------------------------"
echo "✓ Concatenation complete! Final file created: ${OUTPUT_FASTA}"
ls -lh "${OUTPUT_FASTA}"
echo "----------------------------------------------------------------------"
