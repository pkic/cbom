#!/usr/bin/env bash
# Builds OpenSSL 3.5.9 and OpenSSH 10.7p1 from their git tags. Usage: bash build_software.sh <work-directory>
# Needs git, gcc, make, perl, autoconf, automake and the zlib headers.
set -eu
mkdir -p "$1"; W=$(realpath "$1"); cd "$W"
COMMIT=5e40d7ea67ed844661e51539d169c20f6c8cfc07    # tag V_10_7_P1
git clone -q --depth 1 -b openssl-3.5.9 https://github.com/openssl/openssl openssl-src
(cd openssl-src && ./Configure --prefix="$W/ssl" --openssldir="$W/ssl" --libdir=lib && make -s -j"$(nproc)" && make -s install_sw)
git clone -q --depth 1 -b V_10_7_P1 https://github.com/openssh/openssh-portable openssh-src
[ "$(git -C openssh-src rev-parse HEAD)" = $COMMIT ] || { echo "the tag V_10_7_P1 is not commit $COMMIT"; exit 1; }
cd openssh-src
autoreconf
./configure -q --prefix="$W/ssh" --sysconfdir="$W/ssh/etc" --with-ssl-dir="$W/ssl" --with-privsep-path=/var/empty/sshlab
make -s -j"$(nproc)" && make -s install-nokeys
"$W/ssh/bin/ssh" -V
