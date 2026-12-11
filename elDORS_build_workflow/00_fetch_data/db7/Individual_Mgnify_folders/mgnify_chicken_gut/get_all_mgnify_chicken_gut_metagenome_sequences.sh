#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Chicken Gut)
# Description:   Downloads MGnify  Chicken Gut v1.0.1 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Chicken Gut v1.0.1 MetaG Mgnify metagenomes"


 wget -O chicken_gut_v1_0_1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/chicken-gut/v1.0.1/genomes-all_metadata.tsv

 grep -o 'ftp.*' chicken_gut_v1_0_1.tsv | sed 's/ftp:/wget ftp:/' > chicken_gut_v1_0_1_download.sh

 mkdir -p chicken_gut_v1_0_1_seq

 cd chicken_gut_v1_0_1_seq


 bash ../chicken_gut_v1_0_1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Chicken_gut_all.fasta

