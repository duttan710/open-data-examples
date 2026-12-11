#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Human Vaginal)
# Description:   Downloads MGnify  Human Vaginal v1.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Human Vaginal v1.0 MetaG Mgnify metagenomes"


 wget -O human_vaginal_v1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/human-vaginal/v1.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' human_vaginal_v1.tsv | sed 's/ftp:/wget ftp:/' > human_vaginal_v1_download.sh

 mkdir -p human_vaginal_v1_seq

 cd human_vaginal_v1_seq


 bash ../human_vaginal_v1_download.sh

 gunzip *gff.gz

 rm *gff.gz

 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Human_vaginal_all.fasta

