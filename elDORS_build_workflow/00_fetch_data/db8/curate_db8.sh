#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: Curation / IMG_VR
# Description:   Decompresses the master IMG_VR nucleotide FASTA archive.
# ==============================================================================

IN_GZ="IMGVR_all_nucleotides.fna.gz"
OUT_FASTA="IMGVR_all_nucleotides.fasta"

echo "----------------------------------------------------------------------"
echo "Starting curation for IMG/VR database..."
echo "----------------------------------------------------------------------"

if [[ ! -f "$IN_GZ" ]]; then
    echo "Error: $IN_GZ not found in the current directory." >&2
    exit 1
fi

echo "Decompressing $IN_GZ into $OUT_FASTA..."
echo "Note: The compressed archive is ~48GB. The uncompressed file will be substantially larger."
echo "This process will take significant time and disk I/O."

# zcat reads the compressed file and outputs the uncompressed stream to the new file
zcat "$IN_GZ" > "$OUT_FASTA"

echo "----------------------------------------------------------------------"
echo "✓ Curation complete! Uncompressed FASTA file created:"
ls -lh "$OUT_FASTA"
echo "----------------------------------------------------------------------"
