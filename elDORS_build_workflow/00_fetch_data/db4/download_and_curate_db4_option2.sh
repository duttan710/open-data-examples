#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db4
# Description:   Downloads, verifies, extracts, and converts NCBI Patented 
#                Nucleotides (patnt) BLAST database files (v5) into FASTA via HTTPS.
# ==============================================================================


BLAST_BIN_DIR="/home/elDORS/bin"   # provide the actual path to blastdbcmd executable
DB_NAME="patnt"
OUT_FASTA="patnt.fasta"
BASE_URL="https://ftp.ncbi.nlm.nih.gov/blast/db/v5"

echo "[1/3] Fetching file listing and downloading database archives from v5..."
wget -q "${BASE_URL}/" -O nt.html

# Parse unique archive FILENAMES matching the target DB prefix
mapfile -t FILENAMES < <(grep -ohP "${DB_NAME}\.\d+\.tar\.gz" nt.html | sort -u)

if [[ ${#FILENAMES[@]} -eq 0 ]]; then
    echo "Error: No files matching pattern '${DB_NAME}.*.tar.gz' were found at ${BASE_URL}/" >&2
    rm -f nt.html
    exit 1
fi

for filename in "${FILENAMES[@]}"; do
    echo "Downloading ${filename} and verifying MD5..."
    wget -q "${BASE_URL}/$filename" -O "$filename"
    wget -q "${BASE_URL}/${filename}.md5" -O "${filename}.md5"
    md5sum -c "${filename}.md5"
done

# Cleanup temporary index and checksum files
rm -f *.md5 nt.html

echo "[2/3] Extracting archive files..."
for filename in ${DB_NAME}*.tar.gz; do
    if [[ -f "$filename" ]]; then
        echo "Extracting ${filename}..."
        tar -xzf "$filename"
        rm -f "$filename"
    fi
done

echo "[3/3] Converting BLAST database to FASTA format..."
"${BLAST_BIN_DIR}/blastdbcmd" -db "${DB_NAME}" -entry all -out "${OUT_FASTA}"

echo "Processing complete. Output FASTA saved to: ${OUT_FASTA}"
