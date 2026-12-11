
#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 00_fetch_data / db14 (MARS / OMIX003037)
# Description:   Downloads all 30 multi-part .tgz archives for the MARS database.
# ==============================================================================

BASE_URL="https://download.cncb.ac.cn/OMIX/OMIX003037"

echo "----------------------------------------------------------------------"
echo "Downloading MARS database archives (OMIX003037)..."
echo "----------------------------------------------------------------------"

# Loop from 1 to 30
for i in {1..30}; do
    # Format index to have leading zeros (01, 02, ..., 30)
    INDEX=$(printf "%02d" $i)
    FILE="OMIX003037-${INDEX}.tgz"
    URL="${BASE_URL}/${FILE}"
    
    echo "Fetching $FILE..."
    # -c allows resuming if interrupted
    wget -c "$URL"
done

echo "----------------------------------------------------------------------"
echo "✓ All 30 archives downloaded successfully!"
ls -lh OMIX003037-*.tgz | wc -l | awk '{print $1 " files present."}'
echo "----------------------------------------------------------------------"
