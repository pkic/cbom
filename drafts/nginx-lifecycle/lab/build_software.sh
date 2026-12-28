#!/usr/bin/env bash
# Builds OpenSSL 3.5.9 and nginx 1.30.6 from the release archives, checked by SHA-256.
# Needs curl, gcc, make, perl and the PCRE2 and zlib headers. Usage: bash build_software.sh <work-directory>
set -e
W=$(realpath "${1:?work directory}"); cd "$W"; mkdir -p src
G=https://github.com
curl -fsSLO $G/openssl/openssl/releases/download/openssl-3.5.9/openssl-3.5.9.tar.gz
curl -fsSLO $G/nginx/nginx/releases/download/release-1.30.6/nginx-1.30.6.tar.gz
sha256sum -c <<S
603f5602e2eef00d77fbd429d34dcd5822bb301757a1bc9cdb24c670f1eb859a  openssl-3.5.9.tar.gz
3cf46f5ed7504d460125866b7bea99fb357f31d887e2e63b35503310e9b8b6c8  nginx-1.30.6.tar.gz
S
tar xzf openssl-3.5.9.tar.gz -C src; tar xzf nginx-1.30.6.tar.gz -C src
cd "$W/src/openssl-3.5.9"
./Configure --prefix="$W/ssl" --openssldir="$W/ssl/etc" --libdir=lib shared no-docs no-tests
make -j"$(nproc)"; make install_sw install_ssldirs
cd "$W/src/nginx-1.30.6"
./configure --prefix="$W/nginx" --with-http_ssl_module --with-cc-opt="-I$W/ssl/include" \
  --with-ld-opt="-L$W/ssl/lib -Wl,-rpath,$W/ssl/lib"
make -j"$(nproc)"; make install
