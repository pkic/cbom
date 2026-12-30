#!/usr/bin/env bash
# Start OpenBao, make keys in the Transit and PKI engines, and record what each key can do and whether it can leave.
#   bash run_keys.sh <bao binary> <openssl 3.5 binary> <evidence file>
set -eu
BAO=$1 OSSL=$2 OUT=$3
W=$(mktemp -d); PID=; trap 'kill $PID 2>/dev/null || true; rm -rf "$W"' EXIT
mkdir -p "$W/data"
"$OSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 -subj /CN=localhost \
  -addext subjectAltName=DNS:localhost,IP:127.0.0.1 -keyout "$W/k" -out "$W/c" 2>/dev/null
cat > "$W/bao.hcl" <<EOF
storage "raft" { 
  path = "$W/data"
  node_id = "lab"
}
listener "tcp" {
  address = "127.0.0.1:8200"
  tls_cert_file = "$W/c"
  tls_key_file = "$W/k"
}
api_addr = "https://127.0.0.1:8200"
cluster_addr = "https://127.0.0.1:8201"
EOF
"$BAO" server -config="$W/bao.hcl" > "$W/log" 2>&1 & PID=$!
sleep 3
export BAO_ADDR=https://127.0.0.1:8200 BAO_CACERT="$W/c" BAO="$BAO" OSSL="$OSSL" W="$W" OUT="$OUT"
python3 "$(dirname "$0")/keys.py"
