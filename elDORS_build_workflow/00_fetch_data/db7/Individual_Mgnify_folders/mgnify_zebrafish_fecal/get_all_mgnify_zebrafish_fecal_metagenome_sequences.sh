#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Zebrafish Fecal)
# Description:   Downloads MGnify  Zebrafish Fecal v1.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Zebrafish Fecal v1.0 MetaG Mgnify metagenomes"


 wget -O zebrafish-fecal_v1.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/zebrafish-fecal/v1.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' zebrafish-fecal_v1.tsv | sed 's/ftp:/wget ftp:/' > zebrafish-fecal_v1_download.sh

 mkdir -p zebrafish-fecal_v1_seq

 cd zebrafish-fecal_v1_seq


 bash ../zebrafish-fecal_v1_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Zebrafish-fecal_all.fasta

