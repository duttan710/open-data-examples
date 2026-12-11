#!/bin/bash

##########Script obtained from rMSA/script ###########
echo "extract nt"
for filename in `ls nt*tar.gz`;do
    tar -xvf $filename
    rm $filename
done
if [ -s "nt.gz" ];then
    zcat nt.gz | grep -ohP "^\S+" | script/fastaNA - > nt
    rm nt.gz
fi
