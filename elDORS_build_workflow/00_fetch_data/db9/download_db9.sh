#!/bin/bash
# Description: elDORS db9 (gcMeta) acquisition script
# Usage: bash download_db9.sh
# "-x 16" can be changed to utilized desired number of CPU threads for the download
# Note: Connections to .cn domains may be restricted by some institutional or regional firewalls.

echo "Starting download of gcMeta MAGs..."
mkdir -p RAW_files
cd RAW_files

# Standard MAGs
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.all.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.acid_8428.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.cold_12169.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.hot_7716.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.pressure_9870.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.MAGs.saline-alkaline_8045.tar.gz

# Representative MAGs
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.all.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.acid_2680.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.cold_4375.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.hot_4003.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.pressure_5342.tar.gz
aria2c -x 16 ftp://download.nmdc.cn/specail_data/gcmeta/Mags/gcMeta.representative_MAGs.saline-alkaline_3487.tar.gz

echo "gcMeta downloads complete."
