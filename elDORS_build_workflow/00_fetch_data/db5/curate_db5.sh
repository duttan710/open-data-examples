echo "extract fasta"
if [ -s "rnacentral_species_specific_ids.fasta.gz" ];then
    zcat rnacentral_species_specific_ids.fasta.gz|grep -ohP "^\S+"| script/fastaNA -| script/catRNAcentral - rnacentral.fasta rnacentral.tsv
    rm rnacentral_species_specific_ids.fasta.gz
fi

echo "makeblastdb"
script/makeblastdb -in rnacentral.fasta -parse_seqids -hash_index -dbtype nucl

echo "index hmmerdb"
script/esl-sfetch --index rnacentral.fasta
script/makehmmerdb --informat fasta rnacentral.fasta rnacentral.fasta.hmmerdb


