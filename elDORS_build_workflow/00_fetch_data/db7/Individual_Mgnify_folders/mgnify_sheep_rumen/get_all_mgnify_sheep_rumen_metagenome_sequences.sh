#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify - Sheep Rumen)
# Description:   Downloads MGnify Sheep Rumen v1.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading Sheep Rumen v1.0 MetaG Mgnify metagenomes"



 wget -O sheep_rumen_v1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/sheep-rumen/v1.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' sheep_rumen_v1.tsv | sed 's/ftp:/wget ftp:/' > sheep_rumen_v1_download.sh

 mkdir -p sheep_rumen_v1_seq

 cd sheep_rumen_v1_seq


 bash ../sheep_rumen_v1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Sheep_rumen_all.fasta

