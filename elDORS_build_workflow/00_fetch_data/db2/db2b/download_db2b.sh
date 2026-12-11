#!/bin/bash

# --- Configuration ---
# Base URL for the v4 BLAST databases
BASE_URL="https://ftp.ncbi.nlm.nih.gov/blast/db/v4"
# Database prefix
DB_PREFIX="env_nt_v4"
# Number of parts (from 00 to 34, so 35 parts in total)
NUM_PARTS=34 # Loop will go from 00 to this number

# --- Script Logic ---

echo "Starting download of ${DB_PREFIX} database parts (v4)..."
echo "Source: ${BASE_URL}"
echo "---------------------------------------------------"

# Create a directory to store the downloads if it doesn't exist
DOWNLOAD_DIR="${DB_PREFIX}_downloads"
mkdir -p "$DOWNLOAD_DIR"
cd "$DOWNLOAD_DIR" || { echo "Error: Could not enter directory $DOWNLOAD_DIR"; exit 1; }

for i in $(seq -w 00 ${NUM_PARTS}); do
    TAR_GZ_FILE="${DB_PREFIX}.${i}.tar.gz"
    MD5_FILE="${TAR_GZ_FILE}.md5"
    TAR_GZ_URL="${BASE_URL}/${TAR_GZ_FILE}"
    MD5_URL="${BASE_URL}/${MD5_FILE}"

    echo "--- Processing ${TAR_GZ_FILE} ---"

    # 1. Download the .tar.gz file
    echo "Downloading ${TAR_GZ_FILE}..."
    wget -nv "$TAR_GZ_URL"
    if [ $? -ne 0 ]; then
        echo "Error: Failed to download ${TAR_GZ_FILE}. Skipping MD5 check for this part."
        continue
    fi

    # 2. Download the .md5 file
    echo "Downloading ${MD5_FILE}..."
    wget -nv "$MD5_URL"
    if [ $? -ne 0 ]; then
        echo "Error: Failed to download ${MD5_FILE} for ${TAR_GZ_FILE}. Cannot perform MD5 check."
        continue
    fi

    # 3. Perform MD5 checksum verification
    echo "Verifying MD5 checksum for ${TAR_GZ_FILE}..."

    # Get the expected checksum from the downloaded .md5 file
    EXPECTED_MD5=$(cat "$MD5_FILE" | awk '{print $1}')
    if [ -z "$EXPECTED_MD5" ]; then
        echo "Error: Could not read expected MD5 sum from ${MD5_FILE}. Skipping check."
        continue
    fi

    # Calculate the MD5 checksum of the downloaded tar.gz file
    CALCULATED_MD5=$(md5sum "$TAR_GZ_FILE" | awk '{print $1}')

    echo "  Expected MD5: ${EXPECTED_MD5}"
    echo "  Calculated MD5: ${CALCULATED_MD5}"

    if [ "$EXPECTED_MD5" == "$CALCULATED_MD5" ]; then
        echo "  MD5 CHECK PASSED for ${TAR_GZ_FILE}."
    else
        echo "  MD5 CHECK FAILED for ${TAR_GZ_FILE}. The file may be corrupted."
    fi

    echo "" # Add a newline for readability
done

echo "---------------------------------------------------"
echo "All download and MD5 check operations completed."
echo "You can find the downloaded files in the '$DOWNLOAD_DIR' directory."
echo ""
echo "Next steps: After all parts are downloaded and verified, you will need to:"
echo "1. Navigate into the downloads directory:"
echo "   cd $DOWNLOAD_DIR"
echo "2. Run the curation script:"
echo "   bash ../curate_envnt.sh"
echo ""
echo "   (The curate_envnt.sh script will again verify the MD5 checksums, extract the"
echo "   NCBI BLAST database volumes, and use blastdbcmd to convert the binary"
echo "   database into a single env_nt_v4_sequences.fasta file.)"
echo "---------------------------------------------------"
