#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Human Gut)
# Description:   Downloads MGnify  Human Gut v2.0.2 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Human Gut v2.0.2 MetaG Mgnify metagenomes"


 wget -O human_gut_v2_0_2.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/human-gut/v2.0.2/genomes-all_metadata.tsv

 grep -o 'ftp.*' human_gut_v2_0_2.tsv | sed 's/ftp:/wget ftp:/' > human_gut_v2_0_2_download.sh

 mkdir -p human_gut_v2_0_2_seq

 cd human_gut_v2_0_2_seq


 bash ../human_gut_v2_0_2_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Human_gut_all.fasta

