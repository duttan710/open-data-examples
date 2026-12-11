#!/usr/bin/bash

# First, create a list of URLs to download
mkdir -p download_urls
curl -s https://download.cncb.ac.cn/gwh/Metagenomes/ | grep -o 'href="[^"]*/"' | sed 's/href="/https:\/\/download.cncb.ac.cn\/gwh\/Metagenomes\//' | sed 's/"$//' > species_dirs.txt

# For each species directory, find the .gz files and add them to our download list
cat species_dirs.txt | while read dir; do
  curl -s "$dir" | grep -o 'href="[^"]*\.gz"' | sed "s|href=\"|$dir|" | sed 's/"$//' >> download_urls/all_gz_urls.txt
done

# Now use aria2c to download all files with 8 connections per file
aria2c -x 8 -s 8 -j 8 -c --file-allocation=none -i download_urls/all_gz_urls.txt
