#!/usr/bin/env bash
# Active probes that the CBOM records need beside the captures of run_lab.sh. For each of the same three
# configurations: the signature the server uses, and the groups and cipher suites it accepts. Then three
# experiments: an ML-DSA-65 server certificate, nginx as the TLS client of an upstream server, and OCSP
# stapling with an answer signed with ML-DSA-65.
# Run as root (tcpdump needs it). Usage: bash run_probes.sh <work-directory-of-build_software.sh> <evidence-directory>
set -u
W=$(realpath "$1"); OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
SSL=$W/ssl/bin/openssl; L=$(mktemp -d /var/tmp/nxprobe.XXXX); A=127.0.0.1:8443
export LD_LIBRARY_PATH=$W/ssl/lib
SAN=subjectAltName=DNS:web.lab.internal
"$SSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -days 30 -subj /CN=web.lab.internal \
  -addext $SAN -keyout $L/leaf.key -out $L/leaf.pem 2>/dev/null
"$SSL" req -x509 -newkey ML-DSA-65 -nodes -days 30 -subj /CN=web.lab.internal -addext $SAN \
  -keyout $L/mldsa.key -out $L/mldsa.pem 2>/dev/null
sc() { timeout 8 "$SSL" s_client -connect $A "$@" </dev/null 2>&1; }
GROUPS_ALL="X25519MLKEM768 SecP256r1MLKEM768 SecP384r1MLKEM1024 MLKEM512 MLKEM768 MLKEM1024 X25519 prime256v1 \
secp384r1 secp521r1 X448 ffdhe2048 ffdhe3072 ffdhe4096 ffdhe6144 ffdhe8192"
now() { date -u +%Y-%m-%dT%H:%M:%SZ; }

start() { # <ssl_ecdh_curve or empty> <certificate name> [extra http block]
  d=$L/run; rm -rf $d; mkdir -p $d/logs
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
        server_name web.lab.internal;
        ssl_certificate     $L/$2.pem;
        ssl_certificate_key $L/$2.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ${1:+ssl_ecdh_curve $1;}
        location / { return 200 "ok\n"; }
    }
    ${3:-}
}
C
  "$W/nginx/sbin/nginx" -p $d -c $d/nginx.conf || exit 1
}
stop() { "$W/nginx/sbin/nginx" -p $L/run -c $L/run/nginx.conf -s stop; sleep 1; }
list() { sed 's/.*/"&"/' | paste -sd, ; }

probe() {
  start "$2" leaf; at=$(now)
  sig=$(sc | sed -n 's/^Peer signature type: //p')
  s13=$(for s in TLS_AES_256_GCM_SHA384 TLS_CHACHA20_POLY1305_SHA256 TLS_AES_128_GCM_SHA256 TLS_AES_128_CCM_SHA256 TLS_AES_128_CCM_8_SHA256; do
    sc -tls1_3 -ciphersuites $s | grep -q "Cipher is $s" && echo $s; done | list)
  s12=$(for s in $("$SSL" ciphers 'ALL:COMPLEMENTOFALL:@SECLEVEL=0' | tr ':' ' '); do case $s in TLS_*) continue ;; esac
    sc -tls1_2 -cipher "$s:@SECLEVEL=0" | grep -q "Cipher is $s" && echo $s; done | list)
  grp=$(for g in $GROUPS_ALL; do sc -tls1_3 -groups $g | grep -q 'Cipher is TLS_' && echo $g; done | list)
  t11=$(sc -tls1_1 -cipher 'ALL:@SECLEVEL=0' | grep -q 'Cipher is [A-Z]' && echo accepted || echo refused)
  stop
  printf '{"configuration":"%s","ssl_ecdh_curve":"%s","probedAt":"%s","serverSignature":"%s","tls11":"%s","acceptedGroups":[%s],"acceptedCipherSuites":{"1.3":[%s],"1.2":[%s]}}' \
    "$1" "${2:-not set (nginx default: auto)}" "$at" "$sig" "$t11" "$grp" "$s13" "$s12" | python3 -m json.tool --indent 1 > "$OUT/probe-$1.json"
}
probe default ""
probe hybrid-off "X25519:prime256v1"
probe hybrid-not-preferred "X25519/X25519MLKEM768:prime256v1"

start "" mldsa; at=$(now); o=$(sc); stop
printf '{"what":"The default server with an ML-DSA-65 server certificate.","testedAt":"%s","opensslClientSignature":"%s","opensslClientGroup":"%s"}' "$at" \
  "$(echo "$o" | sed -n 's/^Peer signature type: //p')" "$(echo "$o" | sed -n 's/^Negotiated TLS1.3 group: //p')" | python3 -m json.tool --indent 1 > "$OUT/mldsa.json"

# nginx as a client: a plain listener that proxies to the TLS server above. The upstream certificate is self-signed.
start "" leaf "server { listen 127.0.0.1:8080; location / { proxy_pass https://$A; } }"; at=$(now)
tcpdump -i lo -U -s0 -w $L/up.pcap 'tcp port 8443' 2>/dev/null & T=$!; sleep 1.5
code=$(curl -s --noproxy '*' -o /dev/null -w '%{http_code}' http://127.0.0.1:8080/); sleep 1; kill $T; wait $T 2>/dev/null; stop
python3 - "$HERE" "$L/up.pcap" "$at" "$code" > "$OUT/upstream.json" <<'P'
import json, sys
sys.path.insert(0, sys.argv[1])
import parse_capture
row = parse_capture.main(sys.argv[2])[0]; row.pop("clientPort")
print(json.dumps({"what": "nginx as the TLS client of an upstream server: proxy_pass https://, every proxy_ssl setting at "
                          "its default. The upstream certificate is self-signed and no CA was configured.",
                  "testedAt": sys.argv[3], "httpStatus": int(sys.argv[4]), "passiveCapture": row}, indent=1))
P

# OCSP stapling: an ML-DSA-65 CA issues the server certificate and signs the OCSP answer. nginx fetches and verifies it.
mkdir -p $L/ca && cd $L/ca && : > index.txt && echo 01 > serial
printf '[ca]\ndefault_ca=c\n[c]\ndir=.\ndatabase=index.txt\nserial=serial\nnew_certs_dir=.\ndefault_md=default\npolicy=p\n[p]\ncommonName=supplied\n' > ca.cnf
"$SSL" req -x509 -newkey ML-DSA-65 -nodes -days 30 -subj /CN=lab-ca -keyout ca.key -out ca.pem 2>/dev/null
"$SSL" req -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -subj /CN=web.lab.internal -keyout $L/stapled.key -out l.csr 2>/dev/null
"$SSL" ca -batch -notext -config ca.cnf -cert ca.pem -keyfile ca.key -days 30 -in l.csr -out $L/stapled.pem >/dev/null 2>&1
cat ca.pem >> $L/stapled.pem
"$SSL" ocsp -index index.txt -port 8889 -rsigner ca.pem -rkey ca.key -CA ca.pem >/dev/null 2>&1 & O=$!; sleep 1
STAPLE="ssl_stapling on; ssl_stapling_verify on; ssl_stapling_responder http://127.0.0.1:8889/; ssl_trusted_certificate $L/ca/ca.pem;"
start "" stapled; stop
sed -i "s|ssl_protocols|$STAPLE ssl_protocols|" $L/run/nginx.conf; "$W/nginx/sbin/nginx" -p $L/run -c $L/run/nginx.conf; at=$(now)
sc -status > /dev/null; sleep 1; o=$(sc -status); stop; kill $O 2>/dev/null
printf '{"what":"OCSP stapling with ssl_stapling_verify on. The CA key and the signature on the OCSP answer are ML-DSA-65.","testedAt":"%s","responseStatus":"%s","certStatus":"%s","signatureAlgorithm":"%s","issuerHash":"%s"}' "$at" \
  "$(echo "$o" | sed -n 's/.*OCSP Response Status: //p' | head -1)" "$(echo "$o" | sed -n 's/.*Cert Status: //p' | head -1)" \
  "$(echo "$o" | sed -n '/OCSP Response Data/,/Certificate chain/s/.*Signature Algorithm: //p' | head -1)" "$(echo "$o" | sed -n 's/.*Hash Algorithm: //p' | head -1)" | python3 -m json.tool --indent 1 > "$OUT/ocsp.json"
grep -i "ocsp\|emerg" $L/run/error.log | head -3
echo "raw files: $L"
