#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db13 (Greengenes2)
# Description:   Downloads and decompresses the Greengenes2 (2024.09) nucleotide
#                sequences (2024.09.seqs.fna) for the elDORS pipeline.
# ==============================================================================

URL="https://ftp.microbio.me/greengenes_release/2024.09/2024.09.seqs.fna.gz"
ARCHIVE="2024.09.seqs.fna.gz"
OUT_FNA="2024.09.seqs.fna"

echo "----------------------------------------------------------------------"
echo "Downloading Greengenes2 (2024.09) sequences..."
echo "Source: $URL"
echo "----------------------------------------------------------------------"

wget -O "$ARCHIVE" "$URL"

echo "Decompressing $ARCHIVE..."
gunzip -f "$ARCHIVE"

echo "----------------------------------------------------------------------"
echo "✓ $OUT_FNA created successfully!"
ls -lh "$OUT_FNA"
echo "----------------------------------------------------------------------"
