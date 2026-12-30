#!/usr/bin/env bash
# Download OpenBao 2.7.4 for Linux and check it against the project's checksum file.
#   bash get_software.sh <folder>
# The lab also needs OpenSSL 3.5 or newer: ../../strongswan-lifecycle/lab/build_software.sh builds it.
set -eu
mkdir -p "$1"; cd "$1"
V=2.7.4; BASE=https://github.com/openbao/openbao/releases/download/v$V
SUM=07da74902ea02b35acf06dd5e446e02fd8dd982f82ca06a0ae6c4e27a38d0cd4
FILE=openbao_2.7.4_linux_amd64.tar.gz
curl -fLO "$BASE/$FILE"
echo "$SUM  $FILE" | sha256sum -c
tar xzf "$FILE" bao
./bao version
