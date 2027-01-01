#!/usr/bin/env python3
"""Turn the raw output of one run_lab.sh setting into one evidence file (JSON on stdout)."""
import collections
import json
import os
import re
import subprocess
import sys

import parse_ntp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "nginx-lifecycle", "lab"))
import parse_capture  # noqa: E402

parse_capture.PORT = 4460

d, name, curves, version, cnf = sys.argv[1:6]
limited = cnf.endswith("mlkem768.cnf")  # the OpenSSL and Python clients offered MLKEM768 only, unless they say otherwise


def text(f):
    with open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def tls(f):
    rows = parse_capture.main(os.path.join(d, f))
    for r in rows:
        r.pop("clientPort")
    return rows


def ntp(f):
    """Identical packets are counted, not repeated."""
    count = collections.Counter(json.dumps(r) for r in parse_ntp.main(os.path.join(d, f)))
    return [dict(json.loads(k), packets=v) for k, v in count.items()]


def log(f, pattern):
    """Matching log lines without their time stamp, and without what changes: address, port and duration."""
    lines = [re.sub(r"^.*?ntpd\[\d+\]: |^\S+T\S+ ", "", x) for x in text(f).splitlines() if re.search(pattern, x)]
    for find, put in ((r"10\.99\.\d+\.\d+(:\d+)?", "<address>"), (r"\d+\.\d+ sec", "<time> sec"), (r", CPU: .*", ""),
                      (r"/var/tmp/\S+/", "")):
        lines = [re.sub(find, put, x) for x in lines]
    return ["%d x %s" % (n, x) for x, n in collections.Counter(lines).items()]


LABEL = {"default": "default settings", "aead-512": "asks for AES-SIV-CMAC-512", "x25519-only": "tlsecdhcurves X25519",
         "mlkem768-added": "tlsecdhcurves X25519MLKEM768:X25519:MLKEM768"}
clients, capture, packets = {}, [], []
for c in LABEL:
    f = "client-" + c
    capture += [dict(client="ntpd, " + LABEL[c], **r) for r in tls(f + ".pcap")]
    packets += [dict(client="ntpd, " + LABEL[c], **r) for r in ntp(f + ".pcap")]
    clients[c] = {"clientLog": log(f + ".log", "NTSc: (Using|NTS-KE req|SSL_connect|Got)"),
                  "clientCounters": [x.strip() for x in text(f + ".ntpq").splitlines() if re.search("NTS client", x)]}
ke = json.loads(text("ke.json"))
wire = tls("ke.pcap")
if len(ke) != len(wire):
    sys.exit("ke.json has %d results, but ke.pcap has %d handshakes" % (len(ke), len(wire)))
for row, seen in zip(ke, wire):
    row["group"] = seen.get("group")
    capture.append(dict(client="Python ssl, AEAD offers" + (", MLKEM768 only" if limited else ""), **seen))
measured = json.loads(text("tls.json"))
if limited:
    measured["connections"][0].update(client="openssl s_client: MLKEM768 only", groupsOffered=["MLKEM768"])
openssl = subprocess.run(["openssl", "version"], capture_output=True, text=True).stdout.strip()
print(json.dumps(dict({
    "configuration": name, "observedAt": text("at").strip(), "software": {"server": version.strip(), "library": openssl},
    "tlsecdhcurves": curves or "not set"},
    **{k: measured[k] for k in ("acceptedVersions", "acceptedGroups", "acceptedCipherSuites", "serverSignature", "connections")},
    passiveCapture=capture, timePackets=packets, ntpdClients=clients, aeadOffers=ke, replayedRequests=json.loads(text("replay.json")),
    serverLog=log("server.log", "NTSs: NTS-KE|NTS: set ecdhcurves"),
    serverCounters=[x.strip() for x in text("server.ntpq").splitlines() if re.search(r"(?i)nts", x)]), indent=1))
