#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db3 (tsa_nt)
# Description:   Downloads, decompresses, and converts NCBI TSA NT 
#                BLAST database using NCBI's update_blastdb.pl utility.
# ==============================================================================

# User configuration
BLAST_BIN_DIR="/home/elDORS/bin" # replace with the actual path to the executables
DB_NAME="tsa_nt"
OUT_FASTA="tsa_nt_sequences.fasta"

echo "[1/2] Downloading and decompressing database using update_blastdb.pl..."
"${BLAST_BIN_DIR}/update_blastdb.pl" --decompress "${DB_NAME}"

echo "[2/2] Converting BLAST database to FASTA format..."
"${BLAST_BIN_DIR}/blastdbcmd" -db "${DB_NAME}" -entry all -out "${OUT_FASTA}" -outfmt %f

echo "Processing complete. Output FASTA saved to: ${OUT_FASTA}"
