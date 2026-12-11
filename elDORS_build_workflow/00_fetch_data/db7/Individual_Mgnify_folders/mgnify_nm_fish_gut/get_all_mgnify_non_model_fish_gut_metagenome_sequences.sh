#!/bin/bash

# ==============================================================================
# Pipeline Step: 00_fetch_data / db7 (MetaG MGnify -  Non Model Fish Gut)
# Description:   Downloads MGnify  Non Model Fish Gut v2.0 metadata and genomes, extracts
#                embedded FASTA sequences from GFF files, and merges them.
# ==============================================================================

echo " Downloading  Non Model Fish Gut v2.0 MetaG Mgnify metagenomes"


 wget -O nm_fish_gut_v2.tsv ftp://ftp.ebi.ac.uk/pub/databases/metagenomics/mgnify_genomes/non-model-fish-gut/v2.0/genomes-all_metadata.tsv

 grep -o 'ftp.*' nm_fish_gut_v2.tsv | sed 's/ftp:/wget ftp:/' > nm_fish_gut_v2_download.sh

 mkdir -p nm_fish_gut_v2_seq

 cd nm_fish_gut_v2_seq


 bash ../nm_fish_gut_v2_download.sh

 gunzip *gff.gz


 #To extract the FASTA sequences

  for file in *.gff; do
   awk '/##FASTA/ {p=1;next} p' "$file" > "${file%.txt}.fasta"
  done

 #To merge all the FASTA sequences
 cat *.fasta > Nm_Fish_gut_all.fasta

