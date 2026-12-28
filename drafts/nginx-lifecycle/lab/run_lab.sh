#!/usr/bin/env bash
# Runs nginx in three configurations that differ only in ssl_ecdh_curve, connects the same clients to
# each, captures the traffic, and writes one evidence file for each configuration.
# Run as root (tcpdump needs it). Usage: bash run_lab.sh <work-directory-of-build_software.sh> <evidence-directory>
set -u
W=$(realpath "$1"); OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
SSL=$W/ssl/bin/openssl; L=$(mktemp -d /var/tmp/nxlab.XXXX); A=127.0.0.1:8443
export LD_LIBRARY_PATH=$W/ssl/lib
go build -o "$L/goclient" "$HERE/goclient.go" || exit 1
"$SSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -days 30 -subj /CN=web.lab.internal \
  -addext subjectAltName=DNS:web.lab.internal -keyout $L/leaf.key -out $L/leaf.pem 2>/dev/null
sc() { printf 'GET / HTTP/1.0\r\n\r\n' | timeout 8 "$SSL" s_client -connect $A -ign_eof "$@" 2>&1; }

run() { # <name> <ssl_ecdh_curve value, or empty for no such line>
  n=$1; d=$L/$n; mkdir -p $d/logs
  cat > $d/nginx.conf <<C
worker_processes 1;
pid $d/pid;
error_log $d/error.log info;
events { worker_connections 64; }
http {
    log_format tls '\$ssl_protocol \$ssl_curve \$ssl_curves';
    access_log $d/access.log tls;
    ssl_session_cache off;
    ssl_session_tickets off;
    server {
        listen $A ssl;
        server_name web.lab.internal;
        ssl_certificate     $L/leaf.pem;
        ssl_certificate_key $L/leaf.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ${2:+ssl_ecdh_curve $2;}
        location / { return 200 "ok\n"; }
    }
}
C
  "$W/nginx/sbin/nginx" -p $d -c $d/nginx.conf || exit 1
  tcpdump -i lo -U -s0 -w $d/capture.pcap 'tcp port 8443' 2>/dev/null & T=$!; sleep 1.5
  date -u +%Y-%m-%dT%H:%M:%SZ > $d/at; : > $d/clients
  # c <label> <command...>: one connection; record what the client reports and what nginx logged for it
  c() { l=$1; shift; b=$(wc -l < $d/access.log); "$@" > $d/o; sleep 0.2
    g=$(sed -n 's/^Negotiated TLS1.3 group: //p; s/^group: //p; s/^Peer Temp Key: \([^,]*\).*/\1/p' $d/o | grep -v NULL | sort -u | head -1)
    s=$(tail -n +$((b + 1)) $d/access.log | cut -d' ' -f1,2); printf '%s\t%s\t%s\n' "$l" "${g:-none}" "${s:-no request reached nginx}" >> $d/clients; }
  for i in 1 2 3; do
    c "P1 openssl s_client: hybrid and X25519, a key share for each" sc -tls1_3 -groups '*X25519MLKEM768:*X25519:prime256v1'
    c "P1 Go crypto/tls: hybrid, X25519 and P-256" $L/goclient P1 $A
    c "P2 openssl s_client: hybrid only" sc -tls1_3 -groups X25519MLKEM768
    c "P2 Go crypto/tls: hybrid only" $L/goclient P2 $A
  done
  c "openssl s_client, default groups" sc
  c "openssl s_client: hybrid and X25519, a key share for the hybrid only" sc -tls1_3 -groups '*X25519MLKEM768:X25519'
  c "openssl s_client: X25519 only" sc -tls1_3 -groups X25519
  c "openssl s_client: TLS 1.2" sc -tls1_2
  sleep 1; kill $T; wait $T 2>/dev/null
  "$W/nginx/sbin/nginx" -p $d -c $d/nginx.conf -s stop; sleep 1
  python3 "$HERE/evidence.py" $d "$n" "${2:-}" > "$OUT/$n.json"
}
run default ""
run hybrid-off "X25519:prime256v1"
run hybrid-not-preferred "X25519/X25519MLKEM768:prime256v1"
echo "raw files: $L"
