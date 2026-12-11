#!/bin/bash

# --- CONFIGURATION ---
# The text file containing your input file paths
INPUT_LIST="FILES.txt"

# The NEW dedicated output directory for the gzipped volumes
OUT_DIR="elDORS_raw_v1_database"

# The output prefix for your database volumes
PREFIX="elDORS_raw"

# Uncompressed size threshold (~30 GB uncompressed = ~9 GB compressed)
CHUNK_SIZE=32212254720 

# Number of CPU cores for pigz (Using 16 since you have a massive server)
THREADS=16

# --- PREPARATION ---
mkdir -p "$OUT_DIR"

echo "Initiating record-aware streaming and compression..."
echo "Reading input files from: $INPUT_LIST"
echo "Saving to: $OUT_DIR"

# --- THE PIPELINE ---
# 1. awk -F'=' '{print $2}': Splits each line at the '=' and takes the second part (the path)
# 2. tr -d '"': Removes the double quotes from the path
# 3. tr '\n' '\0': Converts newlines to null characters to safely handle paths with spaces
# 4. xargs -0 cat: Safely passes the cleaned file paths directly into the cat stream
awk -F'=' '{print $2}' "$INPUT_LIST" | tr -d '"' | tr '\n' '\0' | xargs -0 cat | \
awk -v outdir="$OUT_DIR" -v prefix="$PREFIX" -v max_size="$CHUNK_SIZE" -v threads="$THREADS" '
BEGIN {
    vol=1; 
    size=0; 
    cmd=sprintf("pigz -c -p %d > %s/%s_%03d.fasta.gz", threads, outdir, prefix, vol);
}
/^>/ {
    if (size >= max_size) {
        close(cmd); 
        vol++;
        cmd=sprintf("pigz -c -p %d > %s/%s_%03d.fasta.gz", threads, outdir, prefix, vol);
        size=0;
    }
}
{
    size += length($0) + 1;
    print $0 | cmd;
}
END {
    close(cmd);
}'

echo "Database splitting complete!"

# --- POST-PROCESSING ---
echo "Generating SHA256 checksums for public release..."
cd "$OUT_DIR" || exit
sha256sum ${PREFIX}_*.fasta.gz > ${PREFIX}_manifest.sha256

echo "All tasks finished successfully."
