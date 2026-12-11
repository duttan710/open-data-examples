# elDORSi and elDORS_raw Database Build Workflow

A modular, automated, and reproducible curation workflow for the elDORS genomic database collection. This workflow handles the end-to-end acquisition, standardization, deduplication, filtering, and clustering of 14 massive genomic databases into a single, non-redundant master database.

## System Requirements
- **OS:** Linux (64-bit)
- **CPU:** High core-count recommended (Scripts are optimized for up to 64+ threads)
- **RAM:** High memory capacity required (Step 06 requires ~500GB+ RAM allocation; 1.5TB recommended for the full build)
- **Storage:** Multiple terabytes of fast SSD/NVMe storage for intermediate `.fasta` and `tmp_master` generation.

## Installation & Setup

We highly recommend using Conda to manage the dependencies (Python, SeqKit, MMseqs2) to ensure reproducibility.

**1. Clone the repository and navigate to the directory:**
```bash
git clone https://github.com/duttan710/open-data-examples
cd elDORS_build
```

**2. Create and activate the Conda environment:**
```bash
conda env create -f environment.yml
conda activate elDORS_env
```

*(Note: If you are running SeqKit as a standalone binary as noted in Step 02, ensure it has execution permissions `chmod +x seqkit` in your working directory).*

##  Workflow Architecture

The workflow is organized into sequential steps. Each folder in `scripts/` contains an `Info_XX.txt` file with detailed, step-specific execution instructions.

*   **`00_fetch_data/`**: Automated `wget`, 'aria2c', (optionally `curl -L`) scripts to download and decompress the raw datasets for db1-db14 (handling redirects for sites like Figshare and iterative extraction for multi-part archives).
*   **`01_standardization/`**: Preprocessing/residue standardization step.
*   **`02_internal_deduplication/`**: Removes 100% identical duplicates *within* each individual database (Internal Redundancy Removal Step).
*   **`03_hierarchical_deduplication/`**: Cross-database deduplication. Removes 100% duplicate sequences from databases if they already exist in the databases above them on the list db1-db14). 
*   **`04_prepare_elDORS_raw/`**: Consolidates the deduplicated component databases to build the elDORS_raw (multi-volume) database.
*   **`05_filtering/`**: Length-based filtering (retaining only sequences in length range 10≤length≤4096).
*   **`06_clustering/`**:
    *   **`06a_Individual_clustering`**: Runs MMseqs2 `linclust` (80% identity) on each database individually.
    *   **`06b_Merge_and_cluster`**: The final global merge. Combines all 15 components into a single `master_DB` and performs a final Linclust pass to generate `elDORS.fasta`.

## Usage Guide

To run the workflow, navigate into the respective script directories in numerical order (00 to 06) and execute the bash scripts as outlined in their local `Info_*.txt` files. 

**Example (Running Step 06b):**
```bash
cd scripts/06_clustering/06b_Merge_and_cluster/
bash master_merge_cluster.sh
```

**Important Note on Multiprocessing:**
Many scripts in this workflow (specifically in Steps 03 and 06) will aggressively utilize available hardware. If running on a shared cluster, please ensure you check the thread (`-t` or `--threads`) and memory (`--split-memory-limit`) parameters in the bash scripts before execution to comply with your node's limits.
