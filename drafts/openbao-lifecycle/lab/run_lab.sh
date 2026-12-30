#!/usr/bin/env bash
# Run OpenBao with four listener configurations, one after the other, and measure each one.
#   bash run_lab.sh <bao binary> <openssl 3.5 binary> <measure_tls.py> <evidence folder>
# Uses a temporary folder and 127.0.0.1:8200. Needs no root rights.
set -eu
BAO=$1 OSSL=$2 MEASURE=$3 OUT=$4
W=$(mktemp -d); trap 'kill $PID 2>/dev/null || true; rm -rf "$W"' EXIT
PID=
mkdir -p "$OUT"
"$OSSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 30 -subj /CN=localhost \
   -addext subjectAltName=DNS:localhost,IP:127.0.0.1 -keyout "$W/ec.key" -out "$W/ec.pem" 2>/dev/null
"$OSSL" genpkey -algorithm ML-DSA-65 -provparam ml-dsa.output_formats=seed-only -out "$W/mldsa.key"
"$OSSL" req -x509 -new -key "$W/mldsa.key" -days 30 -subj /CN=localhost \
   -addext subjectAltName=DNS:localhost,IP:127.0.0.1 -out "$W/mldsa.pem"
start() {   # <certificate> [listener line]
  mkdir -p "$W/data"
  cat > "$W/bao.hcl" <<EOF
storage "raft" {
  path = "$W/data"
  node_id = "lab"
}
listener "tcp" {
  address = "127.0.0.1:8200"
  tls_cert_file = "$W/$1.pem"
  tls_key_file = "$W/$1.key"
  ${2:-}
}
api_addr = "https://127.0.0.1:8200"
cluster_addr = "https://127.0.0.1:8201"
EOF
  "$BAO" server -config="$W/bao.hcl" > "$W/server.log" 2>&1 & PID=$!
  for _ in $(seq 50); do "$OSSL" s_client -connect 127.0.0.1:8200 </dev/null >/dev/null 2>&1 && return; sleep .2; done
  if ! kill -0 $PID 2>/dev/null; then cat "$W/server.log"; exit 1; fi
}
stop() { kill $PID; wait $PID 2>/dev/null || true; }
for c in "default|ec|" \
         "hybrid-only|ec|tls_key_exchange_preferences = [\"X25519MLKEM768\"]" \
         "classical-only|ec|tls_key_exchange_preferences = [\"X25519\", \"CurveP256\"]" \
         "mldsa-certificate|mldsa|"; do
  IFS='|' read -r name cert line <<< "$c"
  start "$cert" "$line"; python3 "$MEASURE" 127.0.0.1:8200 "$OUT/$name.json" --openssl "$OSSL" > "$W/m.log" 2>&1 || cat "$W/m.log"
  stop; echo "$name measured"
done
