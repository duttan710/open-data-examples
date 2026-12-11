#!/usr/bin/env bash
set -euo pipefail

# ==============================================================================
# Pipeline Step: 06a_Linclust
# Description:   Sequentially runs MMseqs2 linclust across db1 through db14.
# ==============================================================================

DATABASES=("db1" "db2a" "db2b" "db3" "db4" "db5" "db6" "db7" "db8" "db9" "db10" "db11" "db12" "db13" "db14")

for DB_NAME in "${DATABASES[@]}"; do
    
    # Resolve correct directory paths for nested db2
    if [[ "$DB_NAME" == "db2a" || "$DB_NAME" == "db2b" ]]; then
        DIR="db2/${DB_NAME}"
    else
        DIR="${DB_NAME}"
    fi

    echo "======================================================================"
    echo "Running Linclust pipeline for: $DB_NAME"
    echo "Directory: $DIR"
    echo "======================================================================"

    # Temporarily navigate into the DB directory to execute commands cleanly
    pushd "$DIR" > /dev/null

    INPUT_FASTA="Out_query_nonred_${DB_NAME}_filtered.fasta"

    # 1. Create the database
    mmseqs createdb "$INPUT_FASTA" "${DB_NAME}_DB"

    # 2. Run linclust (using all 128 threads)
    mmseqs linclust "${DB_NAME}_DB" "${DB_NAME}_lin80" tmp_lin \
        --min-seq-id 0.8 \
        -c 0.8 \
        --cov-mode 0 \
        --threads 64 \
        --split-memory-limit 0

    # 3. Extract sequences using the LINCLUST result name
    # We change clu80 -> lin80 here
    mmseqs createsubdb "${DB_NAME}_lin80" "${DB_NAME}_DB" "${DB_NAME}_lin80_rep"

    # 4. Convert the NEW representative DB to FASTA
    mmseqs convert2fasta "${DB_NAME}_lin80_rep" "${DB_NAME}_lin80_final.fasta"

    # Return to the root directory for the next loop iteration
    popd > /dev/null

done

echo "======================================================================"
echo "✓ All databases successfully clustered and converted!"
echo "======================================================================"
