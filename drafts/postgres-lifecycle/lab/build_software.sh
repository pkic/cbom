#!/usr/bin/env bash
# Builds the software under test from source: OpenSSL 3.5.9 and PostgreSQL 18.7.
# Needs git, gcc, make, perl, bison and flex. Usage: bash build_software.sh <work-directory>
set -e
W=$(realpath "${1:?work directory}"); cd "$W"
[ -d ossl ] || git clone -q --depth 1 -b openssl-3.5.9 https://github.com/openssl/openssl.git ossl
[ -d pg ] || git clone -q --depth 1 -b REL_18_7 https://github.com/postgres/postgres.git pg
cd "$W/ossl"
./Configure --prefix="$W/ssl" --openssldir="$W/ssl/etc" --libdir=lib no-docs no-tests
make -j"$(nproc)"; make install_sw install_ssldirs
cd "$W/pg"
./configure --prefix="$W/pgsql" --with-openssl --without-icu --without-readline \
  --with-includes="$W/ssl/include" --with-libraries="$W/ssl/lib" LDFLAGS="-Wl,-rpath,$W/ssl/lib"
make -j"$(nproc)"; make install
