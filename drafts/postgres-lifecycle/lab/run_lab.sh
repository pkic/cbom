#!/usr/bin/env bash
# Runs one PostgreSQL server in three configurations, connects several clients to each, captures
# the traffic, and writes the evidence files that build.py reads.
#   1. tls-default   TLS switched on, every other TLS setting at its default
#   2. tls-hybrid    the same server with one line changed: ssl_groups
#   3. mldsa         an experiment: the hybrid server with an ML-DSA-65 certificate
# Run as root (tcpdump needs it); the server runs as the user 'postgres'.
# Usage: bash run_lab.sh <work-directory-of-build_software.sh> <evidence-directory>
set -u
W=$(realpath "$1"); OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
PG=$W/pgsql/bin; SSL=$W/ssl/bin/openssl; L=/var/tmp/pglab
export LD_LIBRARY_PATH=$W/ssl/lib:$W/pgsql/lib PGPASSWORD=labpw
rm -rf $L; mkdir -p $L; echo "$PGPASSWORD" > $L/pw; chown -R postgres $L; cd $L
as() { runuser -u postgres -- env LD_LIBRARY_PATH="$LD_LIBRARY_PATH" "$@"; }
conn="host=127.0.0.1 port=5432 user=postgres dbname=postgres"
sc() { timeout 8 "$SSL" s_client -starttls postgres -connect 127.0.0.1:5432 "$@" </dev/null 2>&1; }

as "$PG/initdb" -D $L/data -A scram-sha-256 --pwfile=$L/pw -U postgres > $L/initdb.log 2>&1
SAN="subjectAltName=DNS:db.lab.internal"
as "$SSL" req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -sha256 -nodes -days 30 \
  -subj /CN=db.lab.internal -addext $SAN -keyout $L/data/server.key -out $L/data/server.crt 2>/dev/null
as "$SSL" req -x509 -newkey ML-DSA-65 -nodes -days 30 \
  -subj /CN=db.lab.internal -addext $SAN -keyout $L/data/mldsa.key -out $L/data/mldsa.crt 2>/dev/null
chmod 600 $L/data/*.key
# TCP clients must use TLS and a SCRAM password; the Unix socket keeps the SCRAM password only.
printf 'local all all scram-sha-256\nhostssl all all 127.0.0.1/32 scram-sha-256\n' > $L/data/pg_hba.conf
start() { as "$PG/pg_ctl" -w -D $L/data -l $L/server.log start > /dev/null; }
stop() { as "$PG/pg_ctl" -w -D $L/data -m fast stop > /dev/null; }

run() {
  n=$1; d=$L/$n; mkdir -p $d; start
  tcpdump -i lo -U -s0 -w $d/capture.pcap 'tcp port 5432' 2>/dev/null & T=$!; sleep 1.5
  date -u +%Y-%m-%dT%H:%M:%SZ > $d/at; : > $d/clients
  c() { echo "$1" >> $d/clients; }
  c "psql 18.7 with its default settings (sslmode=prefer)"; "$PG/psql" "$conn" -XAt -c "select version, cipher from pg_stat_ssl where pid = pg_backend_pid()" > $d/psql 2>&1
  c "psql 18.7 with TLS disabled";      "$PG/psql" "$conn sslmode=disable" -XAt -c "select 1" > $d/plain 2>&1
  c "openssl s_client, default groups"; sc > $d/probe
  c "openssl s_client, X25519MLKEM768 only"; sc -groups X25519MLKEM768 > /dev/null
  c "openssl s_client, X25519 only";    sc -groups X25519 > /dev/null
  c "openssl s_client, P-256 only";     sc -groups prime256v1 > /dev/null
  c "openssl s_client, TLS 1.2";        sc -tls1_2 > /dev/null
  c "openssl s_client, TLS 1.1";        sc -tls1_1 -cipher 'ALL:@SECLEVEL=0' > /dev/null
  sleep 1; kill $T; wait $T 2>/dev/null
  : > $d/suites
  for s in TLS_AES_256_GCM_SHA384 TLS_CHACHA20_POLY1305_SHA256 TLS_AES_128_GCM_SHA256 TLS_AES_128_CCM_SHA256 TLS_AES_128_CCM_8_SHA256; do
    sc -tls1_3 -ciphersuites $s | grep -q "Cipher is $s" && echo "1.3 $s" >> $d/suites; done
  for s in $("$SSL" ciphers 'ALL:COMPLEMENTOFALL:@SECLEVEL=0' | tr ':' ' '); do case $s in TLS_*) continue ;; esac
    sc -tls1_2 -cipher "$s:@SECLEVEL=0" | grep -q "Cipher is $s" && echo "1.2 $s" >> $d/suites; done
  "$PG/psql" "$conn" -XAt -F'|' -c "select name, setting, source from pg_settings where name in ('ssl','ssl_groups','ssl_ciphers','ssl_tls13_ciphers','ssl_min_protocol_version','ssl_max_protocol_version','ssl_prefer_server_ciphers','ssl_cert_file','ssl_key_file','ssl_passphrase_command','password_encryption','scram_iterations') order by 1" > $d/settings
  "$PG/psql" "$conn" -XAt -c "select split_part(rolpassword,'\$',1) from pg_authid where rolname='postgres'" > $d/verifier
  cp $L/data/pg_hba.conf $d/hba; stop
  python3 "$HERE/evidence.py" $d "$n" > "$OUT/$n.json"
}

echo "ssl = on" > $L/data/postgresql.auto.conf; run tls-default
echo "ssl_groups = 'X25519MLKEM768:X25519:prime256v1'" >> $L/data/postgresql.auto.conf; run tls-hybrid

printf "ssl_cert_file = 'mldsa.crt'\nssl_key_file = 'mldsa.key'\n" >> $L/data/postgresql.auto.conf; start
{ echo '{'; echo " \"testedAt\": \"$(date -u +%Y-%m-%dT%H:%M:%SZ)\","
  echo " \"what\": \"The hybrid server with an ML-DSA-65 server certificate. SCRAM passwords as before.\","
  echo " \"opensslClientSignature\": \"$(sc | sed -n 's/^Peer signature type: //p')\","
  for cb in prefer disable require; do
    r=$("$PG/psql" "$conn sslmode=require channel_binding=$cb" -XAt -c "select 'logged in over ' || version from pg_stat_ssl where pid = pg_backend_pid()" 2>&1 | sed 's/.*failed: //' | tr -d '"')
    echo " \"psql channel_binding=$cb\": \"$r\"$([ $cb = require ] || echo ,)"; done; echo '}'; } > "$OUT/mldsa.json"
# Can an administrator change the TLS groups over SQL, without access to the server's files?
r=$("$PG/psql" "$conn sslmode=require channel_binding=disable" -XqAt -c "alter system set ssl_groups = 'X25519'" -c "select pg_reload_conf()" -c "select pg_sleep(1)" -c "show ssl_groups" | tail -1)
printf '{\n "what": "ALTER SYSTEM SET ssl_groups, then pg_reload_conf(), in a superuser session over TCP.",\n "ssl_groups after the change": "%s"\n}\n' "$r" > "$OUT/alter-system.json"
stop
