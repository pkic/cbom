#!/usr/bin/env bash
# Runs one sshd in four configurations, connects the same clients to each, captures the traffic, and writes one
# evidence file for each configuration. Run as root on a throwaway machine: it adds two system users.
# Usage: bash run_lab.sh <work directory of build_software.sh> <evidence directory>
# Needs tcpdump, a second OpenSSH client as /usr/bin/ssh, and AsyncSSH (pip install asyncssh).
set -u
W=$(realpath "$1"); OUT=$(realpath "$2"); HERE=$(cd "$(dirname "$0")" && pwd)
B=$W/ssh/bin; PORT=2222; L=$(mktemp -d /var/tmp/sshlab.XXXX); chmod 755 $L
id sshd > /dev/null 2>&1 || useradd -r -d /var/empty/sshlab -s /usr/sbin/nologin sshd
id sshlab > /dev/null 2>&1 || useradd -m -s /bin/bash sshlab
mkdir -p /var/empty/sshlab; H=$(getent passwd sshlab | cut -d: -f6); usermod -p '*' sshlab
as() { runuser -u sshlab -- "$@"; }
rm -rf $H/.ssh; as mkdir -m 700 $H/.ssh
echo | as $B/ssh-keygen -q -N '' > /dev/null    # accepts the default file, so it makes the default type of this release
as $B/ssh-keygen -q -N '' -t mldsa44-ed25519 -f $H/.ssh/pq
cat $H/.ssh/*.pub | as tee $H/.ssh/authorized_keys > /dev/null; as chmod 600 $H/.ssh/authorized_keys
ls $H/.ssh/*.pub | xargs -n1 basename | sed 's/^/user key: /'
USERKEY=$(ls $H/.ssh/id_* | grep -v pub)
# Host keys: what 'ssh-keygen -A' of this release makes, and what a server upgraded from OpenSSH 9.6 already has.
mkdir -p $L/new/$W/ssh/etc $L/old; $B/ssh-keygen -A -f $L/new > /dev/null
for t in rsa ecdsa ed25519; do /usr/bin/ssh-keygen -q -N '' -t $t -f $L/old/ssh_host_${t}_key; done

run() { # <name> <new|old host keys> <line of sshd_config, or empty>
  n=$1; d=$L/$n; mkdir -p $d; K=$([ $2 = new ] && echo $L/new$W/ssh/etc || echo $L/old)
  { for k in $K/ssh_host_*_key; do echo "HostKey $(basename $k)"; done; [ -z "$3" ] || echo "$3"; } > $d/sshd_config.shown
  { sed "s#^HostKey #HostKey $K/#" $d/sshd_config.shown
    printf 'ListenAddress 127.0.0.1\nPort %s\nPidFile %s/pid\nLogLevel DEBUG1\nPasswordAuthentication no\nKbdInteractiveAuthentication no\nPerSourcePenalties no\n' $PORT $d; } > $d/sshd_config
  $W/ssh/sbin/sshd -f $d/sshd_config -E $d/log || exit 1; sleep 0.5
  $W/ssh/sbin/sshd -V 2> $d/version
  tcpdump -i lo -U -s0 -w $d/capture.pcap "tcp port $PORT" 2> /dev/null & T=$!; sleep 1.5
  date -u +%Y-%m-%dT%H:%M:%SZ > $d/at; : > $d/clients; i=0
  c() { i=$((i + 1)); echo "$1" >> $d/clients; shift; b=$(wc -l < $d/log)
    as timeout 20 "$@" > $d/client-$i 2>&1 < /dev/null; sleep 0.4; tail -n +$((b + 1)) $d/log > $d/server-$i; }
  new="$B/ssh -v -F none -p $PORT -o BatchMode=yes"; to="sshlab@127.0.0.1 true"
  any="-o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null"
  for r in 1 2 3; do
    c "ssh 10.7, default settings" $new $any $to
    c "ssh 10.7, X25519 listed before the hybrid" $new $any -o KexAlgorithms=curve25519-sha256,mlkem768x25519-sha256 $to
    c "ssh 10.7, hybrid only" $new $any -o KexAlgorithms=mlkem768x25519-sha256 $to
  done
  c "ssh 10.7, default settings, ML-DSA user key" $new $any -i $H/.ssh/pq -o IdentitiesOnly=yes $to
  c "ssh 9.6 (Ubuntu 24.04), default settings" /usr/bin/ssh -v -F none -p $PORT -o BatchMode=yes $any $to
  c "AsyncSSH 2.25, default settings" python3 $L/asyncssh_client.py $PORT sshlab $USERKEY
  # A user who already trusts the server's Ed25519 key, connecting twice with every default
  as sh -c "sed 's/^/[127.0.0.1]:$PORT /' $K/ssh_host_ed25519_key.pub > $H/.ssh/known_hosts"
  c "ssh 10.7, default settings, Ed25519 host key already known" $new $to
  c "ssh 10.7, the same user again" $new $to
  sleep 1; kill $T; wait $T 2> /dev/null
  $B/ssh-keyscan -q -O json -p $PORT 127.0.0.1 > $d/keyscan
  kill "$(cat $d/pid)"; sleep 1
  python3 "$HERE/evidence.py" $d $n $PORT > "$OUT/$n.json"
}
cp "$HERE/asyncssh_client.py" $L/; chmod 644 $L/asyncssh_client.py; for k in $L/old $L/new$W/ssh/etc; do chmod 644 $k/*.pub; done
run default new ""
run classical-first new "KexAlgorithms curve25519-sha256,mlkem768x25519-sha256"
run classical-only new "KexAlgorithms curve25519-sha256,ecdh-sha2-nistp256"
run old-host-keys old ""
echo "raw files: $L"
