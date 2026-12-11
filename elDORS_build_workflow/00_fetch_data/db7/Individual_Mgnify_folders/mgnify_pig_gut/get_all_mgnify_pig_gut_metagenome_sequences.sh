#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Pig Gut)
# Description:   Downloads MGnify  Pig Gut v1.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Pig Gut v1.0 MetaG Mgnify metagenomes"


 wget -O pig_gut_v1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/pig-gut/v1.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' pig_gut_v1.tsv | sed 's/ftp:/wget ftp:/' > pig_gut_v1_download.sh

 mkdir -p pig_gut_v1_seq

 cd pig_gut_v1_seq


 bash ../pig_gut_v1_download.sh

 gunzip *gff.gz

 rm *gff.gz

 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Pig_gut_all.fasta

