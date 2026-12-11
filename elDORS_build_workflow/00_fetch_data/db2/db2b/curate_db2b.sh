
#!/bin/bash

# 1. MD5 Check
echo "Verifying MD5 checksums..."
for md5_file in *.md5; do
    # Remove the .md5 extension to get the expected tar.gz filename
    tar_file="${md5_file%.md5}" 
    
    if [ -f "$tar_file" ]; then
        # Extract just the hash string from the NCBI file
        expected=$(awk '{print $1}' "$md5_file")
        # Calculate the actual hash of the downloaded file
        actual=$(md5sum "$tar_file" | awk '{print $1}')
        
        if [ "$expected" != "$actual" ]; then
            echo "Error: MD5 mismatch for $tar_file. The file may be corrupted."
            exit 1
        fi
    fi
done
echo "All MD5 checks passed."

# 2. Extract the BLAST database volumes
echo "Extracting env_nt_v4 archives..."
for filename in env_nt_v4.*.tar.gz; do
    if [ -e "$filename" ]; then
        tar -xvf "$filename"
        rm -f "$filename"
    fi
done

# 3. Convert the binary database into a single FASTA file
echo "Extracting FASTA sequences from BLAST binaries..."

# We use '-db env_nt' to match the extracted files (e.g., env_nt.nal)

# blastdbcmd reads the compiled volumes and outputs the raw sequences.
# Ensure the NCBI BLAST+ suite is installed (e.g., conda install blast)i
# If required provide the absoulte path to blastdbcmd
if command -v /home/elDORS/bin/blastdbcmd &> /dev/null; then
    /home/elDORS/bin/blastdbcmd -db env_nt -entry all -out env_nt_v4_sequences.fasta
    echo "Success: env_nt_v4_sequences.fasta created."
else
    echo "Error: 'blastdbcmd' is not installed or not in your PATH."
    echo "Please install NCBI BLAST+ to extract the sequences."
    exit 1
fi

