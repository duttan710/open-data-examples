##########Script obtained from rMSA/script ###########
echo "download nt"
wget -q ftp://ftp.ncbi.nlm.nih.gov/blast/db/FASTA/nt.gz -O nt.gz
wget -q ftp://ftp.ncbi.nlm.nih.gov/blast/db/FASTA/nt.gz.md5 -O nt.gz.md5
md5sum -c nt.gz.md5
wget -q ftp://ftp.ncbi.nlm.nih.gov/blast/db/ -O nt.html
for url in `grep -ohP "ftp://ftp.ncbi.nlm.nih.gov[:\d]*/blast/db/nt.\d+.tar.gz" nt.html |uniq`;do
    filename=`basename $url`
    wget -q $url -O $filename
    wget -q $url.md5 -O $filename.md5
    md5sum -c $filename.md5
done
rm *md5

