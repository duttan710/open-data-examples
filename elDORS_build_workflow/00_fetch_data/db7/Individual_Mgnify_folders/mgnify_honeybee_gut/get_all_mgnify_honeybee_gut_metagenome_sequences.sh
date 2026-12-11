#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Honey Bee Gut)
# Description:   Downloads MGnify  Honey Bee Gut v1.0.1 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Honey Bee Gut v1.0.1 MetaG Mgnify metagenomes"


 wget -O honeybee_gut_v1_0_1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/honeybee-gut/v1.0.1/genomes-all_metadata.tsv

 grep -o 'ftp.*' honeybee_gut_v1_0_1.tsv | sed 's/ftp:/wget ftp:/' > honeybee_gut_v1_0_1_download.sh

 mkdir -p honeybee_gut_v1_0_1_seq

 cd honeybee_gut_v1_0_1_seq


 bash ../honeybee_gut_v1_0_1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Honeybee_gut_all.fasta

