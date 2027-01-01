#!/usr/bin/env bash
# Builds NTPsec 1.2.6 from the release archive, checked by SHA-256, with the OpenSSL of the distribution.
# Tested target: Debian 13. Usage, as root: bash build_software.sh <work directory>
set -eu
mkdir -p "${1:?work directory}"; W=$(realpath "$1"); cd "$W"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q --no-install-recommends build-essential bison pkg-config python3 python3-dev python3-yaml \
  libssl-dev openssl libcap-dev iproute2 iputils-ping tcpdump curl ca-certificates
openssl version
openssl version | grep -Eq '^OpenSSL (3\.([5-9]|[1-9][0-9])|[4-9])' || { echo "OpenSSL 3.5 or later is needed"; exit 1; }
curl -fsSLO https://ftp.ntpsec.org/pub/releases/ntpsec-1.2.6.tar.gz
echo "8023beb9a0c86a93f0bf94d43fd388c71a6fa54d80bcbd747d899915191bb592  ntpsec-1.2.6.tar.gz" | sha256sum -c
mkdir -p src; tar xzf ntpsec-1.2.6.tar.gz -C src; cd src/ntpsec-1.2.6
python3 waf configure --prefix="$W/ntpsec" --disable-doc --pyshebang="/usr/bin/env python3" > "$W/configure.log" 2>&1 \
  || { tail -30 "$W/configure.log"; exit 1; }
python3 waf build > "$W/build.log" 2>&1 || { tail -30 "$W/build.log"; exit 1; }
python3 waf install > "$W/install.log" 2>&1 || { tail -30 "$W/install.log"; exit 1; }
"$W/ntpsec/sbin/ntpd" --version
ldd "$W/ntpsec/sbin/ntpd" | grep ssl
echo "BUILD DONE"
