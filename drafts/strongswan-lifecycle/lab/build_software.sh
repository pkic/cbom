#!/usr/bin/env bash
# Build OpenSSL 3.5.9 and strongSwan 6.2.0 from their release archives. Needs a C compiler, make, pkg-config, and root to install.
#   bash build_software.sh <work folder>
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$1"; cd "$1"
curl -fLO https://github.com/openssl/openssl/releases/download/openssl-3.5.9/openssl-3.5.9.tar.gz
curl -fLO https://github.com/openssl/openssl/releases/download/openssl-3.5.9/openssl-3.5.9.tar.gz.sha256
curl -fLO https://github.com/strongswan/strongswan/releases/download/6.2.0/strongswan-6.2.0.tar.bz2
echo "$(cut -d' ' -f1 openssl-3.5.9.tar.gz.sha256)  openssl-3.5.9.tar.gz" | sha256sum -c
echo "d67e527b9d5c4293e5f018e58736e2617f51a2c1761665ca1b6ff34cf3a0421c  strongswan-6.2.0.tar.bz2" | sha256sum -c
tar xzf openssl-3.5.9.tar.gz; tar xjf strongswan-6.2.0.tar.bz2
(cd openssl-3.5.9 && ./Configure --prefix=/opt/ossl35 --libdir=lib && make -j"$(nproc)" && make install_sw install_ssldirs)
cd strongswan-6.2.0
patch -p1 < "$HERE/no-ipv6.patch"        # only the tunnel device; see README.md
export PKG_CONFIG_PATH=/opt/ossl35/lib/pkgconfig CPPFLAGS=-I/opt/ossl35/include LDFLAGS="-L/opt/ossl35/lib -Wl,-rpath,/opt/ossl35/lib"
./configure --prefix=/opt/swan --sysconfdir=/etc/swanlab --disable-gmp --enable-openssl --enable-ml --disable-scripts --enable-kernel-libipsec
make -j"$(nproc)"; make install
