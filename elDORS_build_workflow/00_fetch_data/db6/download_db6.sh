#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / Rfam
# Description:   Downloads the pre-concatenated master FASTA file from Rfam 15.0 
#                and extracts it for the elDORS pipeline.
# ==============================================================================

RFAM_MASTER_FTP="ftp://ftp.ebi.ac.uk/pub/databases/Rfam/15.0/fasta_files/Rfam.fa.gz"
DOWNLOAD_DIR="rfam_sequences"
OUT_FASTA="Rfam.fasta"

echo "Creating download directory: $DOWNLOAD_DIR"
mkdir -p "$DOWNLOAD_DIR"
cd "$DOWNLOAD_DIR"

echo "----------------------------------------------------------------------"
echo "Downloading the master Rfam FASTA archive..."
echo "$RFAM_MASTER_FTP"
echo "----------------------------------------------------------------------"

# Download the single pre-concatenated file
wget "$RFAM_MASTER_FTP"

echo "Download complete. Extracting sequences into ${OUT_FASTA}..."

# Extract directly into the final uncompressed file
zcat Rfam.fa.gz > "${OUT_FASTA}"

# Clean up the compressed archive to save disk space
rm Rfam.fa.gz

echo "----------------------------------------------------------------------"
echo "✓ Master ${OUT_FASTA} created successfully!"
ls -lh "${OUT_FASTA}"
echo "----------------------------------------------------------------------"
