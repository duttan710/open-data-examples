#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Mouse Gut)
# Description:   Downloads MGnify  Mouse Gut v1.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Mouse Gut v1.0 MetaG Mgnify metagenomes"


 wget -O mouse_gut_v1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/mouse-gut/v1.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' mouse_gut_v1.tsv | sed 's/ftp:/wget ftp:/' > mouse_gut_v1_download.sh

 mkdir -p mouse_gut_v1_seq

 cd mouse_gut_v1_seq


 bash ../mouse_gut_v1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Mouse_gut_all.fasta

