#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db3 (tsa_nt)
# Description:   Downloads, verifies, extracts, and converts NCBI TSA NT 
#                BLAST database files into FASTA format.
# ==============================================================================


BLAST_BIN_DIR="/home/elDORS/bin" # replace with the actual path to blastdbcmd executable
DB_NAME="tsa_nt"
OUT_FASTA="tsa_nt.fasta"

echo "[1/3] Fetching file listing and downloading database archives..."
wget -q ftp://ftp.ncbi.nlm.nih.gov/blast/db/ -O nt.html

# Parse unique archive URLs matching the target DB prefix
mapfile -t URLS < <(grep -ohP "ftp://ftp.ncbi.nlm.nih.gov[:\d]*/blast/db/${DB_NAME}\.\d+\.tar\.gz" nt.html | sort -u)

if [[ ${#URLS[@]} -eq 0 ]]; then
    echo "Error: No files matching pattern '${DB_NAME}.*.tar.gz' were found." >&2
    rm -f nt.html
    exit 1
fi

for url in "${URLS[@]}"; do
    filename=$(basename "$url")
    echo "Downloading ${filename} and verifying MD5..."
    wget -q "$url" -O "$filename"
    wget -q "${url}.md5" -O "${filename}.md5"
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
