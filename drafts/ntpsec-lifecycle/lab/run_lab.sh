#!/usr/bin/env bash
# Runs one NTPsec server in four settings that differ only in tlsecdhcurves, connects the same clients to each,
# captures both protocols (NTS-KE on TCP 4460, NTP on UDP 123) and writes one evidence file for each setting.
# Each setting has its own pair of network namespaces, so the four run at the same time and touch no real network.
# ntpd runs with "disable ntp", so it never steps or steers the clock. Each start still resets the frequency correction of
# the kernel clock and marks the clock as unsynchronised, so use a disposable machine.
# Usage, as root: bash run_lab.sh <work directory of build_software.sh> <evidence directory>
set -u
W=$(realpath "$1"); mkdir -p "$2"; OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
NTPD=$W/ntpsec/sbin/ntpd; NTPQ=$W/ntpsec/bin/ntpq; NAME=ntp.lab.internal
PYTHONPATH=$(dirname "$(dirname "$(find "$W/ntpsec" -path '*/ntp/packet.py' | head -1)")"); export PYTHONPATH
L=$(mktemp -d /var/tmp/ntslab.XXXX)
[ "$(id -u)" = 0 ] || { echo "run as root"; exit 1; }

# a lab certificate authority and a server certificate
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -days 30 -subj "/CN=Lab CA" \
  -addext "keyUsage=critical,keyCertSign,cRLSign" \
  -keyout "$L/ca.key" -out "$L/ca.pem" 2>/dev/null
openssl req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -subj "/CN=$NAME" \
  -keyout "$L/leaf.key" -out "$L/leaf.csr" 2>/dev/null
printf 'subjectAltName=DNS:%s\nbasicConstraints=CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nauthorityKeyIdentifier=keyid\n' "$NAME" > "$L/ext"
openssl x509 -req -in "$L/leaf.csr" -CA "$L/ca.pem" -CAkey "$L/ca.key" -CAcreateserial -days 30 -sha256 \
  -extfile "$L/ext" -out "$L/leaf.pem" 2>/dev/null || exit 1

cleanup() {
  for i in 1 2 3 4; do
    for n in nts-s$i nts-c$i; do
      ip netns pids $n 2>/dev/null | xargs -r kill 2>/dev/null
      ip netns del $n 2>/dev/null; rm -rf /etc/netns/$n
    done
  done
}
trap cleanup EXIT; cleanup

# An OpenSSL configuration for the test clients that cannot set their groups themselves, used where the server refuses
# the default groups of OpenSSL
printf 'openssl_conf = a\n[a]\nssl_conf = b\n[b]\nsystem_default = c\n[c]\nGroups = MLKEM768\n' > "$L/mlkem768.cnf"

run() { # <number> <name> <tlsecdhcurves value, or empty for no such option> [OpenSSL configuration of the test clients]
  local i=$1 n=$2 curves=$3 cnf=${4:-/etc/ssl/openssl.cnf} d=$L/$2 s=nts-s$1 c=nts-c$1 server; mkdir -p "$d"; server=10.99.$i.1
  ip netns add $s; ip netns add $c
  ip link add vs$i netns $s type veth peer name vc$i netns $c
  ip -n $s addr add $server/24 dev vs$i; ip -n $c addr add 10.99.$i.2/24 dev vc$i
  for x in "$s vs$i" "$c vc$i"; do set -- $x; ip -n $1 link set lo up; ip -n $1 link set $2 up; done
  mkdir -p /etc/netns/$c; printf '127.0.0.1 localhost\n%s %s\n' $server $NAME > /etc/netns/$c/hosts
  cat > "$d/server.conf" <<C
disable ntp
tos orphan 5
restrict default nomodify
restrict 127.0.0.1
nts enable
nts cert $L/leaf.pem
nts key $L/leaf.key
nts cookie $d/cookie-keys
${curves:+nts tlsecdhcurves $curves}
C
  ip netns exec $s "$NTPD" -n -c "$d/server.conf" -l "$d/server.log" -p "$d/server.pid" > "$d/server.out" 2>&1 &
  sleep 4; date -u +%Y-%m-%dT%H:%M:%SZ > "$d/at"

  capture() { ip netns exec $s tcpdump -i vs$i -U -s0 -w "$d/$1.pcap" 'tcp port 4460 or udp port 123' 2>/dev/null & T=$!; sleep 1; }
  stop_capture() { sleep 1; kill $T; wait $T 2>/dev/null; }

  # a real client: a second ntpd, which sets up keys and then sends protected time requests
  client() { # <label> <extra nts line> <extra server option>
    local f=client-$1
    printf 'disable ntp\nrestrict default nomodify\nrestrict 127.0.0.1\n%s\nserver %s nts ca %s iburst minpoll 3 maxpoll 3 %s\n' \
      "$2" $NAME "$L/ca.pem" "$3" > "$d/$f.conf"
    capture $f
    ip netns exec $c "$NTPD" -n -c "$d/$f.conf" -l "$d/$f.log" -p "$d/$f.pid" > "$d/$f.out" 2>&1 & local P=$!
    # up to 14 seconds, and less if two answers have arrived or the server has refused the client
    for _ in $(seq 28); do
      sleep 0.5; grep -q 'NTS-KE req .* fail' "$d/$f.log" 2>/dev/null && break
      ip netns exec $c "$NTPQ" -n -c ntsinfo 127.0.0.1 2>/dev/null | grep -Eq 'NTS client recvs good: +([2-9]|[1-9][0-9])' && break
    done
    ip netns exec $c "$NTPQ" -n -c ntsinfo -c peers 127.0.0.1 > "$d/$f.ntpq" 2>&1
    kill $P; wait $P 2>/dev/null; stop_capture
  }
  client default "" ""
  client aead-512 "" "aead AES_SIV_CMAC_512"
  client x25519-only "nts tlsecdhcurves X25519" ""
  client mlkem768-added "nts tlsecdhcurves X25519MLKEM768:X25519:MLKEM768" ""

  # key establishment only: which AEAD the server chooses for each offer
  capture ke
  OPENSSL_CONF=$cnf ip netns exec $c python3 "$HERE/ke_client.py" $NAME "$L/ca.pem" > "$d/ke.json"
  stop_capture

  # an unchanged and an altered copy of a captured request
  ip netns exec $c python3 "$HERE/replay.py" "$d/client-mlkem768-added.pcap" $server > "$d/replay.json"

  # groups and cipher suites, one at a time, with the starter kit
  OPENSSL_CONF=$cnf ip netns exec $c python3 "$HERE/../../real-example-kit/measure_tls.py" $NAME:4460 "$d/tls.json" > "$d/tls.out" 2>&1
  ip netns exec $s "$NTPQ" -n -c ntsinfo 127.0.0.1 > "$d/server.ntpq" 2>&1
  kill "$(cat "$d/server.pid")"; sleep 1
  python3 "$HERE/evidence.py" "$d" "$n" "$curves" "$("$NTPD" --version 2>&1 | head -1)" "$cnf" > "$d/evidence.json" \
    && cp "$d/evidence.json" "$OUT/$n.json" || { echo "$n: FAILED, see $d"; return 1; }
  echo "$n: done"
}
run 1 default "" & J1=$!
run 2 classical-only "X25519:prime256v1" & J2=$!
run 3 hybrid-only "X25519MLKEM768" & J3=$!
run 4 mlkem768-only "MLKEM768" "$L/mlkem768.cnf" & J4=$!
FAILED=0; for j in $J1 $J2 $J3 $J4; do wait $j || FAILED=1; done
echo "raw files: $L"
exit $FAILED
