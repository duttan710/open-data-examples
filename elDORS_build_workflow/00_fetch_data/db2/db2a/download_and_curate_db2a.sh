#!/bin/bash

# ==============================================================================
# Fetch db2a: env_nt (v5)
# ==============================================================================

# Exit immediately if a command exits with a non-zero status
set -e

BLAST_BIN_DIR="/home/elDORS/bin" #replace with the actual path to update_blastdb.pl and blastcmd executable

DB_NAME="env_nt"
OUT_FASTA="env_nt_v5_sequences.fasta"

# ------------------------------------------------------------------------------
# DEPENDENCY CHECK
# ------------------------------------------------------------------------------
echo "Checking for BLAST+ tools in ${BLAST_BIN_DIR}..."

# Verify that both required scripts exist and are executable before starting
if [[ ! -x "${BLAST_BIN_DIR}/update_blastdb.pl" ]] || [[ ! -x "${BLAST_BIN_DIR}/blastdbcmd" ]]; then
    echo "Error: BLAST+ tools not found or lack executable permissions."
    echo "Action required: Please edit the 'BLAST_BIN_DIR' variable in this script to match your local environment."
    exit 1
fi

export BLASTDB="."

echo "Downloading and decompressing ${DB_NAME} (v5) via update_blastdb.pl..."

# This automatically pulls from the v5 directory (https://ftp.ncbi.nlm.nih.gov/blast/db/v5/)
"${BLAST_BIN_DIR}/update_blastdb.pl" --decompress "${DB_NAME}"

echo "Extracting FASTA sequences from ${DB_NAME}..."

# Extract the sequences to a FASTA file
"${BLAST_BIN_DIR}/blastdbcmd" -db "${DB_NAME}" -entry all -out "${OUT_FASTA}" -outfmt %f

echo "Completed. Saved to ${OUT_FASTA}."
