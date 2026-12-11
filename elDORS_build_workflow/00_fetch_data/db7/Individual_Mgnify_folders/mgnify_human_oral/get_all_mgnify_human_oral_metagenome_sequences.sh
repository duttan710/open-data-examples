#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Human Oral)
# Description:   Downloads MGnify  Human Oral v1.0.1 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Human Oral v1.0.1 MetaG Mgnify metagenomes"

 wget -O human_oral_v1_0_1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/human-oral/v1.0.1/genomes-all_metadata.tsv

 grep -o 'ftp.*' human_oral_v1_0_1.tsv | sed 's/ftp:/wget ftp:/' > human_oral_v1_0_1_download.sh

 mkdir -p human_oral_v1_0_1_seq

 cd human_oral_v1_0_1_seq


 bash ../human_oral_v1_0_1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Human_oral_all.fasta

