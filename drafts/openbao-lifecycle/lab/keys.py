"""Called by run_keys.sh. Talks to the server through the bao command and checks results with OpenSSL."""
import base64, datetime, json, os, re, subprocess, time
BAO, OSSL, W = os.environ["BAO"], os.environ["OSSL"], os.environ["W"]

def run(*a, ok=True):
    r = subprocess.run(a, capture_output=True, text=True)
    if ok and r.returncode: raise SystemExit("%s\n%s%s" % (a, r.stdout, r.stderr))
    return r
def bao(*a, ok=True):
    r = run(BAO, *a[:1], *(["-format=json"]), *a[1:], ok=ok)
    try: return json.loads(r.stdout)
    except ValueError: return {"error": re.sub(r"\s+", " ", r.stderr or r.stdout).strip()}

E = {"observedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
     "software": {"server": run(BAO, "version").stdout.strip(), "check": run(OSSL, "version").stdout.strip()}}
init = json.loads(run(BAO, "operator", "init", "-format=json").stdout)
E["seal"] = {"shares": len(init["unseal_keys_b64"]), "threshold": init["unseal_threshold"],
             "shareBytes": len(base64.b64decode(init["unseal_keys_b64"][0]))}
for k in init["unseal_keys_b64"][:init["unseal_threshold"]]: run(BAO, "operator", "unseal", k)
os.environ["BAO_TOKEN"] = init["root_token"]; time.sleep(4)
s = bao("status"); E["seal"].update({k: s.get(k) for k in ("type", "sealed", "storage_type")})
E["barrier"] = {k: bao("read", "sys/rotate/config").get("data", {}).get(k) for k in ("enabled", "interval", "max_operations")}

bao("secrets", ok=False); run(BAO, "secrets", "enable", "transit"); run(BAO, "secrets", "enable", "pki")
data = base64.b64encode(b"cbom lab").decode(); E["transit"] = []
for t in [None, "aes256-gcm96", "chacha20-poly1305", "ecdsa-p256", "ed25519", "rsa-2048", "mldsa-44", "mldsa-65", "mldsa-87", "mlkem-768", "ml-kem-768"]:
    n = "k-" + (t or "default")
    r = bao("write", "-f", "transit/keys/" + n, *([] if t is None else ["type=" + t]), ok=False)
    if "error" in r:
        E["transit"].append({"requested": t, "refused": r["error"][-160:]}); continue
    d = bao("read", "transit/keys/" + n)["data"]
    row = {"requested": t or "(no type given)", "type": d["type"], "encrypts": d["supports_encryption"], "signs": d["supports_signing"],
           "exportable": d["exportable"], "plaintextBackup": d["allow_plaintext_backup"], "deletionAllowed": d["deletion_allowed"]}
    kind = "signing-key" if d["supports_signing"] else "encryption-key"
    x = bao("read", "transit/export/%s/%s" % (kind, n), ok=False); row["export"] = "refused" if "error" in x else "allowed"
    if d["supports_signing"]:
        sig = bao("write", "transit/sign/" + n, "input=" + data)["data"]["signature"]
        row["signatureBytes"] = len(base64.b64decode(sig.split(":")[2]))
        row["verified"] = bao("write", "transit/verify/" + n, "input=" + data, "signature=" + sig)["data"]["valid"]
        if t.startswith("mldsa"):
            pub = d["keys"]["1"]["public_key"]
            raw = base64.b64decode(pub)
            oid = {"mldsa-44": 17, "mldsa-65": 18, "mldsa-87": 19}[t]           # 2.16.840.1.101.3.4.3.x
            alg = bytes([0x30, 11, 6, 9, 0x60, 0x86, 0x48, 1, 0x65, 3, 4, 3, oid])
            bits = b"\x03\x82" + (len(raw) + 1).to_bytes(2, "big") + b"\0" + raw
            open(W + "/pub", "wb").write(b"\x30\x82" + len(alg + bits).to_bytes(2, "big") + alg + bits)
            row["publicKeyBytes"] = len(raw); open(W + "/m", "wb").write(b"cbom lab"); open(W + "/s", "wb").write(base64.b64decode(sig.split(":")[2]))
            v = run(OSSL, "pkeyutl", "-verify", "-pubin", "-inkey", W + "/pub", "-rawin", "-in", W + "/m", "-sigfile", W + "/s", ok=False)
            row["verifiedByOpenSSL"] = (v.stdout + v.stderr).strip()[:120]
    E["transit"].append(row)
x = bao("write", "-f", "transit/keys/k-exp", "type=mldsa-65", "exportable=true"); d = bao("read", "transit/keys/k-exp")["data"]
E["exportableKey"] = {"exportable": d["exportable"], "export": "allowed" if "data" in bao("read", "transit/export/signing-key/k-exp", ok=False) else "refused",
    "madeNonExportableAgain": bao("read", "transit/keys/k-exp")["data"]["exportable"] if not bao("write", "transit/keys/k-exp/config", "exportable=false", ok=False).get("errors") else None}
E["pki"] = []
for t, extra in ((None, []), ("mldsa", ["key_bits=65"]), ("mldsa", [])):
    m = "pki%d" % len(E["pki"]); run(BAO, "secrets", "enable", "-path=" + m, "pki")
    r = bao("write", m + "/root/generate/internal", "common_name=lab ca", *([] if t is None else ["key_type=" + t]), *extra, ok=False)
    row = {"key_type": t or "(not given)", "options": extra}
    if "error" in r: row["refused"] = r["error"][-200:]; E["pki"].append(row); continue
    open(W + "/ca.pem", "w").write(r["data"]["certificate"]); tx = run(OSSL, "x509", "-in", W + "/ca.pem", "-noout", "-text").stdout
    row["caKey"] = re.search(r"Public Key Algorithm: (.*)", tx)[1]; row["bits"] = (re.search(r"Public-Key: \((\d+) bit\)", tx) or [0, None])[1]; row["caSignature"] = re.search(r"Signature Algorithm: (.*)", tx)[1]
    bao("write", m + "/roles/r", "allow_any_name=true"); q = bao("read", m + "/roles/r")["data"]; row["defaultRole"] = {k: q[k] for k in ("key_type", "key_bits")}
    c = bao("write", m + "/issue/r", "common_name=leaf.example", "ttl=24h", ok=False)
    if "data" in c:
        open(W + "/l.pem", "w").write(c["data"]["certificate"]); lt = run(OSSL, "x509", "-in", W + "/l.pem", "-noout", "-text").stdout
        row["leaf"] = {"key": re.search(r"Public Key Algorithm: (.*)", lt)[1], "signature": re.search(r"Signature Algorithm: (.*)", lt)[1],
                       "chain": run(OSSL, "verify", "-CAfile", W + "/ca.pem", W + "/l.pem", ok=False).stdout.strip()[-40:], "privateKeyReturned": "private_key" in c["data"]}
    else: row["leaf"] = c
    E["pki"].append(row)
r = subprocess.run([OSSL, "s_client", "-connect", "127.0.0.1:8201", "-alpn", "raft_storage_v1,req_fw_sb-act_v1", "-groups", "X25519MLKEM768:X25519"], stdin=subprocess.DEVNULL, capture_output=True, text=True)
E["clusterPort"] = [l.strip() for l in (r.stdout + r.stderr).splitlines() if re.search(r"Negotiated|signature type|Peer sig|New,|alert|Server public|Acceptable|error", l)][:8]
raw = b"".join(open(os.path.join(p, f), "rb").read() for p, _, fs in os.walk(W + "/data") for f in fs)
E["storage"] = {"files": sorted(f for _, _, fs in os.walk(W + "/data") for f in fs), "keyNamesReadable": b"k-mldsa-65" in raw, "PEMprivateKeysReadable": b"PRIVATE KEY" in raw}
json.dump(E, open(os.environ["OUT"], "w"), indent=1); print(json.dumps(E, indent=1))
