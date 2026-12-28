#!/usr/bin/env bash
# In TLS 1.3 a client lists the groups it supports, and sends a key share for some of them. This script shows how
# nginx chooses when the client always lists X25519MLKEM768 and X25519, and only the key shares differ. Each
# case runs three times. Suggested in the reviews of pull requests #205 and #207.
# Run as root (tcpdump needs it). Usage: bash run_shares.sh <work-directory-of-build_software.sh> <evidence-directory>
set -u
W=$(realpath "$1"); OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
SSL=$W/ssl/bin/openssl; L=$(mktemp -d /var/tmp/nxshares.XXXX); A=127.0.0.1:8443
export LD_LIBRARY_PATH=$W/ssl/lib
"$SSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -days 30 -subj /CN=web.lab.internal \
  -keyout $L/leaf.key -out $L/leaf.pem 2>/dev/null
date -u +%Y-%m-%dT%H:%M:%SZ > $L/at

run() { # <number> <ssl_ecdh_curve, or empty> <ssl_prefer_server_ciphers>
  d=$L/$1; mkdir -p $d/logs; printf '%s\n%s\n' "$2" "$3" > $d/case
  cat > $d/nginx.conf <<C
worker_processes 1;
pid $d/pid;
error_log $d/error.log info;
events { worker_connections 64; }
http {
    access_log off;
    ssl_session_cache off;
    ssl_session_tickets off;
    server {
        listen $A ssl;
        ssl_certificate     $L/leaf.pem;
        ssl_certificate_key $L/leaf.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_prefer_server_ciphers $3;
        ${2:+ssl_ecdh_curve $2;}
        location / { return 200 "ok\n"; }
    }
}
C
  "$W/nginx/sbin/nginx" -p $d -c $d/nginx.conf || exit 1
  tcpdump -i lo -U -s0 -w $d/capture.pcap 'tcp port 8443' 2>/dev/null & T=$!; sleep 1.5
  for i in 1 2 3; do for g in 'X25519MLKEM768:*X25519' '*X25519MLKEM768:X25519' '*X25519MLKEM768:*X25519' '*X25519:*X25519MLKEM768'; do
    timeout 8 "$SSL" s_client -connect $A -tls1_3 -groups "$g" </dev/null >/dev/null 2>&1; done; done
  sleep 1; kill $T; wait $T 2>/dev/null
  "$W/nginx/sbin/nginx" -p $d -c $d/nginx.conf -s stop; sleep 1
}
run 1 "" off
run 2 "X25519:prime256v1" off
run 3 "X25519/X25519MLKEM768:prime256v1" off
run 4 "X25519MLKEM768:X25519:prime256v1" off
run 5 "X25519MLKEM768:X25519:prime256v1" on
run 6 "X25519MLKEM768/X25519:prime256v1" off
python3 - "$HERE" "$L" > "$OUT/key-shares.json" <<'P'
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import parse_capture
root, cases = sys.argv[2], []
for n in "123456":
    curve, prefer = open(os.path.join(root, n, "case")).read().split("\n")[:2]
    results = {}
    for r in parse_capture.main(os.path.join(root, n, "capture.pcap")):
        key = (tuple(r["groupsOffered"]), tuple(r["keyShares"]), r.get("group"), r.get("helloRetryRequest"))
        results[key] = results.get(key, 0) + 1
    cases.append({"ssl_ecdh_curve": curve or "not set (nginx default: auto)", "ssl_prefer_server_ciphers": prefer,
                  "results": [{"groupsOffered": list(k[0]), "keyShares": list(k[1]), "group": k[2],
                               "helloRetryRequest": k[3], "handshakes": v} for k, v in results.items()]})
print(json.dumps({"what": "The client always lists X25519MLKEM768 and X25519. Only the key shares in its first ClientHello "
                          "differ. Read from a packet capture.",
                  "observedAt": open(os.path.join(root, "at")).read().strip(),
                  "software": {"server": "nginx 1.30.6", "tlsLibrary": "OpenSSL 3.5.9", "client": "openssl s_client 3.5.9"},
                  "cases": cases}, indent=1))
P
echo "raw files: $L"
