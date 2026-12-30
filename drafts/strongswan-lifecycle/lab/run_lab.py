#!/usr/bin/env python3
"""Two strongSwan gateways, each in its own network namespace, joined by a virtual cable. Needs root.

  python3 run_lab.py <strongSwan prefix> <openssl 3.5 binary> <evidence directory> [configuration ...]

For every configuration, the gateway meets three test peers, once as initiator and once as responder. The script starts both gateways, brings the tunnel up, sends traffic through it, rekeys the Child SA
and then the IKE SA, and records what `swanctl` reports and what a capture of the cable shows."""
import datetime, json, os, re, shutil, signal, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ike_capture
P, OSSL, OUT = sys.argv[1:4]
W = tempfile.mkdtemp(); ETC = "/etc/swanlab"
HY, OPT = "aes256gcm16-prfsha384-x25519-ke1_mlkem768", "aes256gcm16-prfsha384-x25519-ke1_mlkem768-ke1_none"
SET = {"default": (None, None), "hybrid": (HY, HY.replace("-prfsha384", "")), "hybrid-optional": (OPT, OPT.replace("-prfsha384", "")),
       "hybrid-ike-only": (HY, None), "hybrid-then-default": (HY + ", default", HY.replace("-prfsha384", "") + ", default")}
CONFIGS = {"default": "ecdsa", "hybrid": "ecdsa", "hybrid-optional": "ecdsa", "hybrid-then-default": "ecdsa", "hybrid-ike-only": "ecdsa", "hybrid-mldsa": "mldsa", "default-then-hybrid": "ecdsa"}
SET["hybrid-mldsa"] = SET["hybrid"]
SET["default-then-hybrid"] = tuple("default, " + x.split(",")[0] for x in SET["hybrid-then-default"])
PEERS, REPEAT = {None: ("default", "hybrid", "hybrid-optional"), "hybrid-mldsa": ("hybrid-mldsa",), "default-then-hybrid": ("default", "hybrid", "hybrid-then-default")}, int(os.environ.get("REPEAT", 3))
NAME = {"CURVE_25519": "X25519", "ECP_256": "secp256r1", "ML_KEM_768": "ML-KEM-768"}      # R2-42: name the exchanges in the order they run

LIFE = ""      # lab/expiry.py sets short lifetimes here

def sh(*a, ok=True, **k):
    r = subprocess.run(a, capture_output=True, text=True, **k)
    if ok and r.returncode: raise SystemExit("%s\n%s%s" % (" ".join(a), r.stdout, r.stderr))
    return r.stdout + r.stderr
def certs():
    for kind, alg in (("ecdsa", ["-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256"]), ("mldsa", ["-newkey", "ML-DSA-65"])):
        d = "%s/%s" % (W, kind); os.makedirs(d)
        sh(OSSL, "req", "-x509", *alg, "-nodes", "-days", "30", "-subj", "/CN=lab ca " + kind, "-addext", "keyUsage=critical,keyCertSign,cRLSign", "-keyout", d + "/ca.key", "-out", d + "/ca.pem")
        for g in "ab":
            sh(OSSL, "req", "-x509", "-CA", d + "/ca.pem", "-CAkey", d + "/ca.key", *alg, "-nodes", "-days", "20", "-subj", "/CN=%s.lab" % g, "-addext", "subjectAltName=DNS:%s.lab" % g,
               "-addext", "basicConstraints=critical,CA:FALSE", "-keyout", "%s/%s.key" % (d, g), "-out", "%s/%s.pem" % (d, g))
def conf(g, setting, kind):
    ike, esp = SET[setting]; d = "%s/%s" % (W, g); shutil.rmtree(d, ignore_errors=True)
    for x in ("etc/swanctl/x509", "etc/swanctl/x509ca", "etc/swanctl/private", "run"): os.makedirs("%s/%s" % (d, x))
    shutil.copy("%s/%s/ca.pem" % (W, kind), d + "/etc/swanctl/x509ca/"); shutil.copy("%s/%s/%s.pem" % (W, kind, g), d + "/etc/swanctl/x509/"); shutil.copy("%s/%s/%s.key" % (W, kind, g), d + "/etc/swanctl/private/")
    o = "b" if g == "a" else "a"; me, peer = ("1", "2") if g == "a" else ("2", "1")
    open(d + "/etc/strongswan.conf", "w").write("charon {\n  load_modular = no\n  filelog { log { path = %s/log\n default = 1\n cfg = 2\n } }\n}\n" % d)
    text = "connections {\n  lab {\n    version = 2\n    encap = yes\n    local_addrs = 192.0.2.%s\n    remote_addrs = 192.0.2.%s\n" % (me, peer)
    if ike: text += "    proposals = %s\n" % ike
    text += "    local { certs = %s.pem\n id = %s.lab\n }\n    remote { id = %s.lab\n }\n    children {\n      net {\n        local_ts = 10.0.%s.0/24\n        remote_ts = 10.0.%s.0/24\n" % (g, g, o, me, peer)
    text += LIFE
    if esp: text += "        esp_proposals = %s\n" % esp
    open(d + "/etc/swanctl/swanctl.conf", "w").write(text + "      }\n    }\n  }\n}\n")
    return d
def inside(g, *cmd):
    d = "%s/%s" % (W, g)
    return ["ip", "netns", "exec", "lab" + g, "unshare", "-m", "sh", "-c", "mount --bind %s/etc %s && mount --bind %s/run /var/run && exec \"$@\"" % (d, ETC, d), "sh", *cmd]
def ctl(g, *a): return sh(*inside(g, P + "/sbin/swanctl", *a), ok=False)
def sas(): 
    t = ctl("a", "--list-sas"); return {"ike": re.findall(r"^  ([A-Z0-9_]+-\d*[A-Z0-9_/-]*)$", t, re.M), "child": re.findall(r"ESP:(\S+)", t), "text": re.sub(r"[0-9a-f]{16}_[ir]\*?", "<spi>", t)}
def net():
    for g in "ab": sh("ip", "netns", "del", "lab" + g, ok=False)
    for g in "ab": sh("ip", "netns", "add", "lab" + g)
    sh("ip", "link", "add", "va", "netns", "laba", "type", "veth", "peer", "name", "vb", "netns", "labb")
    for g, n in (("a", 1), ("b", 2)):
        x = ["ip", "-n", "lab" + g]; sh(*x, "link", "set", "lo", "up"); sh(*x, "link", "set", "v" + g, "up")
        sh(*x, "addr", "add", "192.0.2.%d/24" % n, "dev", "v" + g); sh(*x, "addr", "add", "10.0.%d.1/24" % n, "dev", "lo")
        sh(*x, "route", "add", "10.0.%d.0/24" % (3 - n), "via", "192.0.2.%d" % (3 - n), "src", "10.0.%d.1" % n)
def methods(proposal):
    """The key exchange methods at the end of a proposal as swanctl prints it."""
    return "+".join(NAME.get(x.replace("KE1_", ""), x) for x in proposal.split("/") if re.match(r"(KE\d_)|(CURVE|ECP|MODP|ML_KEM)_", x)) or "none"
def cipher(proposal):
    m = re.match(r"([A-Z0-9]+)_(GCM|CBC|CTR|CCM)(?:_\d+)?-(\d+)", proposal); return "%s-%s-%s" % (m[1], m[3], m[2]) if m else proposal.split("/")[0]
def wire_methods(w):
    """The same from the capture: what the responder chose in IKE_SA_INIT."""
    r = [m for m in w["messages"] if m["exchange"] == "IKE_SA_INIT" and m["from"] == "responder" and m.get("proposals")]
    return "+".join(NAME.get(v, v) for k in ("ke", "ake1") for v in r[-1]["proposals"][0].get(k, [])) if r else None
def summary(E):
    w = E["wire"]; count = {}
    for m in w["messages"]: count[m["exchange"]] = count.get(m["exchange"], 0) + 1
    if not E["established"]: return {"refused": "NO_PROPOSAL_CHOSEN" if any("NO_PROPOSAL_CHOSEN" in m.get("notify", []) for m in w["messages"]) else E["failure"], "messages": count}
    ike, first, rekeyed = E["afterStart"]["ike"][0], E["afterStart"]["child"][0], E["afterChildRekey"]["child"][-1]
    if wire_methods(w) != methods(ike): raise SystemExit("the capture and swanctl disagree: %s, %s" % (wire_methods(w), methods(ike)))
    return {"ikeKeyExchange": methods(ike), "ikeEncryption": cipher(ike), "ikeProposal": ike, "ikeKeyExchangeAfterRekey": methods(E["afterIkeRekey"]["ike"][-1]),
            "firstChildProposal": first, "childEncryption": cipher(rekeyed),
            # swanctl prints 'completed successfully' as soon as the request is queued. A rekeyed Child SA has another number than 1.
            **({"childKeyExchangeAtRekey": methods(rekeyed), "childProposalAtRekey": rekeyed} if re.search(r"net: #([2-9]|\d\d)", E["afterChildRekey"]["text"]) else {"childRekeyFailed": sorted({l for g in "ab" for l in E["log"][g] if "no acceptable" in l}) or "no new Child SA"}),
            "authentication": sorted({m[1] for l in E["log"]["a"] for m in [re.search(r"authentication of .* with (\S+) successful", l)] if m}),
            "traffic": E["traffic"], "encryptedPackets": w["espPackets"], "clearPackets": w["clearPackets"], "messages": count, "warnings": [l for g in "ab" for l in E["log"][g] if re.search("warn|vulnerab", l, re.I)]}
def case(a, b, kind):
    net(); conf("a", a, kind); conf("b", b, kind); procs = []
    cap = subprocess.Popen(["ip", "netns", "exec", "laba", "tcpdump", "-i", "va", "--immediate-mode", "-U", "-s0", "-w", W + "/cap", "ip"], stderr=subprocess.DEVNULL)
    try:
        for g in "ab": procs.append(subprocess.Popen(inside(g, P + "/libexec/ipsec/charon"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        time.sleep(2); load = {g: ctl(g, "--load-all") for g in "ab"}
        up = ctl("a", "--initiate", "--child", "net", "--timeout", "15"); E = {"initiator": a, "responder": b, "certificates": kind, "established": "completed successfully" in up}
        if E["established"]:
            E["afterStart"] = sas(); E["traffic"] = "ping " + ("ok" if " 0% packet loss" in sh("ip", "netns", "exec", "laba", "ping", "-c2", "-W2", "-I", "10.0.1.1", "10.0.2.1", ok=False) else "failed")
            time.sleep(.5); E["childRekey"] = ctl("a", "--rekey", "--child", "net").strip()[-60:]; time.sleep(2); E["afterChildRekey"] = sas()
            E["ikeRekey"] = ctl("a", "--rekey", "--ike", "lab").strip()[-60:]; time.sleep(2); E["afterIkeRekey"] = sas()
        else:
            time.sleep(1); E["failure"] = [l for l in up.splitlines() if re.search("notify|fail|NO_PROP|error", l)][-4:]
        logs = {g: open("%s/%s/log" % (W, g)).read() for g in "ab"}
        E["log"] = {g: [re.sub(r"^.*?\[", "[", l) for l in logs[g].splitlines() if re.search(r"(selected|configured|received) proposal|authentication of|no acceptable|warn|vulnerab", l, re.I)][:24] for g in "ab"}
    finally:
        for g in "ab": 
            f = "%s/%s/run/charon.pid" % (W, g)
            if os.path.exists(f): os.kill(int(open(f).read()), signal.SIGTERM)
        for p in procs:
            try: p.wait(8)
            except subprocess.TimeoutExpired: p.kill()
        cap.send_signal(signal.SIGINT); cap.wait()
    E["wire"] = ike_capture.read(W + "/cap")
    return E
if __name__ == "__main__":
    os.makedirs(ETC, exist_ok=True); certs(); ver = {"strongSwan": sh(P + "/sbin/swanctl", "--version").strip(), "certificates": sh(OSSL, "version").strip(), "kernel": os.uname().release}
    for n in sys.argv[4:] or CONFIGS:
        kind, sessions = CONFIGS[n], []; ike, esp = SET[n]
        for peer in PEERS.get(n, PEERS[None]):
            for role in ("initiator", "responder"):
                runs = [case(*((n, peer) if role == "initiator" else (peer, n)), kind) for _ in range(REPEAT)]; short = [summary(r) for r in runs]
                keep = dict(short[0], peer=peer, gatewayRole=role, repetitions=REPEAT, identicalNegotiation=all({k: v for k, v in x.items() if k != "messages"} == {k: v for k, v in short[0].items() if k != "messages"} for x in short))
                keep["ikeSaInit"] = [{k: v for k, v in m.items() if k not in ("messageId", "src")} for m in runs[0]["wire"]["messages"] if m["exchange"] == "IKE_SA_INIT"]
                sessions.append(keep); print(n, role, "with", peer, short[0].get("refused") or (keep["ikeKeyExchange"], keep.get("childKeyExchangeAtRekey", "CHILD REKEY FAILED"), keep["authentication"]), keep["identicalNegotiation"], flush=True)
        E = {"configuration": n, "observedAt": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "software": ver,
             "settings": {"proposals": ike or "not set", "esp_proposals": esp or "not set", "certificate": {"ecdsa": "ECDSA P-256", "mldsa": "ML-DSA-65"}[kind]}, "sessions": [x for x in sessions if "refused" not in x], "refusedSessions": [x for x in sessions if "refused" in x]}
        json.dump(E, open("%s/%s.json" % (OUT, n), "w"), indent=1)
    shutil.rmtree(W)
