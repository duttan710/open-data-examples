#!/usr/bin/bash

# Extract the .gz files

 gunzip *genome.fasta.gz

# Concatenate the extracted files into a fasta file

 cat *.fasta >all_Bacteria_genomes_gwh.fasta
