#!/usr/bin/env python3
"""What happens to the traffic when the two gateways agree on IKE but not on the key exchange of the Child SA. Same arguments as run_lab.py.
The Child SA is rekeyed after 10 seconds and expires after 20, instead of one hour and 66 minutes."""
import json, os, signal, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_lab as L
L.LIFE = "        rekey_time = 10s\n        life_time = 20s\n        rand_time = 0s\n"
os.makedirs(L.ETC, exist_ok=True); L.certs(); out = {}
for a, b in (("hybrid", "hybrid"), ("hybrid-ike-only", "hybrid"), ("hybrid", "hybrid-ike-only")):
    L.net(); L.conf("a", a, "ecdsa"); L.conf("b", b, "ecdsa"); ps = [subprocess.Popen(L.inside(g, L.P + "/libexec/ipsec/charon"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for g in "ab"]
    time.sleep(2); [L.ctl(g, "--load-all") for g in "ab"]; L.ctl("a", "--initiate", "--child", "net", "--timeout", "15"); t0, rows = time.time(), []
    for at in (2, 14, 26, 38):
        time.sleep(max(0, t0 + at - time.time()))
        cap = subprocess.Popen(["ip", "netns", "exec", "laba", "tcpdump", "-i", "va", "--immediate-mode", "-U", "-s0", "-w", L.W + "/cap", "ip"], stderr=subprocess.DEVNULL); time.sleep(.5)
        r = L.sh("ip", "netns", "exec", "laba", "ping", "-c2", "-W1", "-I", "10.0.1.1", "10.0.2.1", ok=False)
        time.sleep(.3); cap.send_signal(signal.SIGINT); cap.wait(); w = L.ike_capture.read(L.W + "/cap")
        rows.append({"second": at, "ping": "answered" if " 0% packet loss" in r else "not answered", "encryptedPackets": w["espPackets"], "clearPackets": w["clearPackets"], "ikeSA": "ESTABLISHED" in L.sas()["text"], "childSAs": L.sas()["child"]})
    out["%s (initiator) with %s" % (a, b)] = {"samples": rows, "log": sorted({l.split("] ", 1)[1].strip() for g in "ab" for l in open("%s/%s/log" % (L.W, g)) if "rekeying failed" in l or "no acceptable" in l or "NO_PROPOSAL" in l})[:6]}
    for g in "ab": os.kill(int(open("%s/%s/run/charon.pid" % (L.W, g)).read()), signal.SIGTERM)
    [p.wait() for p in ps]
json.dump(out, open(L.OUT + "/child-rekey-mismatch.json", "w"), indent=1); print(json.dumps(out, indent=1))
