#!/usr/bin/env bash
set -euo pipefail

OUT_FILE="TARA_oceans_MAGS_all.fasta"

echo "Concatenating TARA MAGs into $OUT_FILE..."

# 1. Securely initialize/reset the master file (Keep this!)
> "$OUT_FILE"

# 2. Append all .fna files to the master .fasta file
for file in *.fna; do
    # Extra safety check just in case
    if [[ "$file" != "$OUT_FILE" ]]; then
        cat "$file" >> "$OUT_FILE"
    fi
done

echo "Concatenation complete!"
