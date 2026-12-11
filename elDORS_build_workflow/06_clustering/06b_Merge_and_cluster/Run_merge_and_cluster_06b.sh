#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 06b_Master_Merge
# MASTER MERGE & CLUSTER SCRIPT (MMseqs2)
# Purpose: Combine pre-clustered databases and remove cross-source redundancy.
# ==============================================================================

# 1. SET PATHS TO YOUR INPUTS (Updated for elDORS structure)
FILE1="db1/db1_lin80_final.fasta"
FILE2="db2/db2a/db2a_lin80_final.fasta"
FILE3="db2/db2b/db2b_lin80_final.fasta"
FILE4="db3/db3_lin80_final.fasta"
FILE5="db4/db4_lin80_final.fasta"
FILE6="db5/db5_lin80_final.fasta"
FILE7="db6/db6_lin80_final.fasta"
FILE8="db7/db7_lin80_final.fasta"
FILE9="db8/db8_lin80_final.fasta"
FILE10="db9/db9_lin80_final.fasta"
FILE11="db10/db10_lin80_final.fasta"
FILE12="db11/db11_lin80_final.fasta"
FILE13="db12/db12_lin80_final.fasta"
FILE14="db13/db13_lin80_final.fasta"
FILE15="db14/db14_lin80_final.fasta"

# 2. SET OUTPUT NAMES
MASTER_DB="master_DB"
MASTER_LIN80="master_lin80"
FINAL_FASTA="elDORS.fasta"
TMP_DIR="tmp_master"

# 3. PRE-FLIGHT CHECKS
echo "Updating file handle limits..."
ulimit -n 65535

# 4. STEP 1: CREATE CONSOLIDATED DATABASE
echo "Starting Database Creation..."

# Put all your files into a list (an array)
INPUT_FILES=(
    "$FILE1" "$FILE2" "$FILE3" "$FILE4" "$FILE5"
    "$FILE6" "$FILE7" "$FILE8" "$FILE9" "$FILE10"
    "$FILE11" "$FILE12" "$FILE13" "$FILE14" "$FILE15"
)

# Run the command using the array to safely handle merging
mmseqs createdb "${INPUT_FILES[@]}" "$MASTER_DB"

# 5. STEP 2: RUN LINCLUST ON MASTER
echo "Starting Master Clustering (Linclust)..."
mmseqs linclust "$MASTER_DB" "$MASTER_LIN80" "$TMP_DIR" \
    --min-seq-id 0.8 \
    -c 0.8 \
    --cov-mode 0 \
    --threads 64 \
    --split-memory-limit 500G \
    --remove-tmp-files 1 \
    --compressed 1

# 6. STEP 3: EXTRACT REPRESENTATIVES
echo "Extracting unique representative sequences..."
mmseqs createsubdb "$MASTER_LIN80" "$MASTER_DB" "${MASTER_LIN80}_rep"

# 7. STEP 4: CONVERT TO FINAL FASTA
echo "Converting to final FASTA format..."
mmseqs convert2fasta "${MASTER_LIN80}_rep" "$FINAL_FASTA"

# 8. FINAL VERIFICATION
echo "===================================================="
echo "MERGE COMPLETE"
echo "Final File: $FINAL_FASTA"
echo "Final Sequence Count:"
grep -c "^>" "$FINAL_FASTA"
echo "===================================================="
