#!/usr/bin/env bash
set -euo pipefail


echo "Downloading RNAcentral Release 24.0..."
wget -q ftp://ftp.ebi.ac.uk/pub/databases/RNAcentral/releases/24.0/sequences/rnacentral_species_specific_ids.fasta.gz -O rnacentral_species_specific_ids.fasta.gz
wget -q ftp://ftp.ebi.ac.uk/pub/databases/RNAcentral/releases/24.0/release_notes.txt -O release_notes.txt
wget -q ftp://ftp.ebi.ac.uk/pub/databases/RNAcentral/releases/24.0/rfam/rfam_annotations.tsv.gz -O rfam_annotations.tsv.gz

echo "Release 24.0 download complete."
cd ..
