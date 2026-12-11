#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify - Marine)
# Description:   Downloads MGnify Marine v2.0 metadata and genomes, extracts 
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading Marine v2.0 MetaG Mgnify metagenomes"

 wget -O marine_v2.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/marine/v2.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' marine_v2.tsv | sed 's/ftp:/wget ftp:/' > marine_v2_download.sh

 mkdir -p marine_v2_seq

 cd marine_v2_seq


 bash ../marine_v2_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Marine_all.fasta

