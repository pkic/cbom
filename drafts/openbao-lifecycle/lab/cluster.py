#!/usr/bin/env python3
"""Join a second OpenBao node to the first and read the TLS hellos of the cluster port (8201) from a capture. Needs root for tcpdump.
  python3 cluster.py <bao binary> <openssl 3.5 binary> <evidence file>
The API listener of both nodes accepts only X25519MLKEM768, so any other group seen on 8201 did not come from that setting."""
import datetime, json, os, re, signal, struct, subprocess, sys, tempfile, time
BAO, OSSL, OUT = sys.argv[1:4]; W = tempfile.mkdtemp()
G = {4587: "SecP256r1MLKEM768", 4588: "X25519MLKEM768", 4589: "SecP384r1MLKEM1024", 29: "x25519", 23: "secp256r1", 24: "secp384r1", 25: "secp521r1"}
def run(*a, env=None, ok=True, inp=None):
    r = subprocess.run(a, capture_output=True, text=True, env=env, input=inp)
    if ok and r.returncode: raise SystemExit("%s\n%s%s" % (a, r.stdout, r.stderr))
    return r.stdout + r.stderr
def hello(rec):                                        # rec: a TLS record that starts a handshake
    if rec[:1] != b"\x16" or rec[5] not in (1, 2): return None
    kind, p = rec[5], 9 + 34; p += 1 + rec[p]
    if kind == 1: p += 2 + struct.unpack(">H", rec[p:p + 2])[0]; p += 1 + rec[p]
    else: suite = struct.unpack(">H", rec[p:p + 2])[0]; p += 3
    end = p + 2 + struct.unpack(">H", rec[p:p + 2])[0]; p += 2; m = {"hello": "client" if kind == 1 else "server"}
    if kind == 2: m["cipherSuite"] = "0x%04x" % suite
    while p + 4 <= min(end, len(rec)):
        t, n = struct.unpack(">HH", rec[p:p + 4]); d = rec[p + 4:p + 4 + n]; p += 4 + n
        if t == 0 and d: m["serverName"] = re.sub(r"[0-9a-f]{8}-[0-9a-f-]+", "<cluster id>", d[5:].decode()); m["_sni"] = d[5:].decode()
        if t == 10: m["groups"] = [G.get(x, x) for x in struct.unpack(">%dH" % ((n - 2) // 2), d[2:])]
        if t == 16: m["alpn"] = d[3:3 + d[2]].decode()
        if t == 43 and kind == 2: m["version"] = {0x304: "1.3"}.get(struct.unpack(">H", d)[0])
        if t == 51:
            if kind == 2: m["group"] = G.get(struct.unpack(">H", d[:2])[0])
            else:
                q, ks = 2, []
                while q < len(d): g, l = struct.unpack(">HH", d[q:q + 4]); ks.append(G.get(g, g)); q += 4 + l
                m["keyShares"] = ks
    return m
def hellos(path):
    b = open(path, "rb").read(); e = "<" if b[:4] == b"\xd4\xc3\xb2\xa1" else ">"; p, st, out = 24, {}, []
    while p + 16 <= len(b):
        n = struct.unpack(e + "I", b[p + 8:p + 12])[0]; f = b[p + 16:p + 16 + n]; p += 16 + n; ip = f[14:]; h = (ip[0] & 15) * 4
        if ip[9] != 6: continue
        t = ip[h:struct.unpack(">H", ip[2:4])[0]]; d = t[(t[12] >> 4) * 4:]; k = (ip[12:20], t[:4])
        if not d or st.get(k) is True: continue
        st[k] = st.get(k, b"") + d; r = st[k]
        if len(r) > 5 and len(r) >= 5 + struct.unpack(">H", r[3:5])[0]: m = hello(r); st[k] = True; out += [m] if m else []
    return out
run(OSSL, "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256", "-nodes", "-days", "30", "-subj", "/CN=localhost", "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1", "-keyout", W + "/k", "-out", W + "/c")
def start(i):
    os.makedirs("%s/d%d" % (W, i)); api, clu = 8200 + 10 * i, 8201 + 10 * i
    open("%s/%d.hcl" % (W, i), "w").write('storage "raft" {\n path = "%s/d%d"\n node_id = "n%d"\n}\nlistener "tcp" {\n address = "127.0.0.1:%d"\n cluster_address = "127.0.0.1:%d"\n tls_cert_file = "%s/c"\n tls_key_file = "%s/k"\n tls_key_exchange_preferences = ["X25519MLKEM768"]\n}\napi_addr = "https://127.0.0.1:%d"\ncluster_addr = "https://127.0.0.1:%d"\n' % (W, i, i, api, clu, W, W, api, clu))
    return subprocess.Popen([BAO, "server", "-config=%s/%d.hcl" % (W, i)], stdout=open("%s/log%d" % (W, i), "w"), stderr=subprocess.STDOUT)
env = lambda i, **k: dict(os.environ, BAO_ADDR="https://127.0.0.1:%d" % (8200 + 10 * i), BAO_CACERT=W + "/c", **k)
cap = subprocess.Popen(["tcpdump", "-i", "lo", "-U", "-s0", "-w", W + "/cap", "tcp port 8201 or tcp port 8211"], stderr=subprocess.DEVNULL); ps = []
try:
    ps.append(start(0)); time.sleep(3); init = json.loads(run(BAO, "operator", "init", "-key-shares=1", "-key-threshold=1", "-format=json", env=env(0)))
    run(BAO, "operator", "unseal", init["unseal_keys_b64"][0], env=env(0)); time.sleep(4); ps.append(start(1)); time.sleep(3)
    run(BAO, "operator", "raft", "join", "-leader-ca-cert=" + open(W + "/c").read(), "https://127.0.0.1:8200", env=env(1)); run(BAO, "operator", "unseal", init["unseal_keys_b64"][0], env=env(1)); time.sleep(10)
    peers = json.loads(run(BAO, "operator", "raft", "list-peers", "-format=json", env=env(0, BAO_TOKEN=init["root_token"])))["data"]["config"]["servers"]
    seen = hellos(W + "/cap"); sni = next(m["_sni"] for m in seen if "_sni" in m); probe = {}
    for g in ("X25519MLKEM768", "x25519", "secp256r1"):
        o = run(OSSL, "s_client", "-connect", "127.0.0.1:8201", "-servername", sni, "-alpn", "raft_storage_v1", "-groups", g, "-msg", ok=False, inp="")
        probe[g] = {"serverHello": "ServerHello" in o, "serverKey": (re.search(r"Peer signature type: (.*)", o) or [0, None])[1], "certificateKey": (re.search(r"a:PKEY: (.*?);", o) or [0, None])[1], "asksForClientCertificate": "CertificateRequest" in o}
finally:
    for p in ps: p.terminate()
    cap.send_signal(signal.SIGINT); [p.wait() for p in ps + [cap]]
uniq = []
for m in seen: m.pop("_sni", None); uniq += [] if m in uniq else [m]
E = {"observedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "software": {"server": run(BAO, "version").strip(), "probe": run(OSSL, "version").strip()},
     "listenerSetting": ["X25519MLKEM768"], "peers": len(peers), "hellosOnClusterPort": uniq, "probeOfClusterPort": probe}
json.dump(E, open(OUT, "w"), indent=1); print(json.dumps(E, indent=1))
