#!/usr/bin/env python3
"""Turn the raw output of one run_lab.sh configuration into one evidence file (JSON on stdout)."""
import json
import os
import sys

import parse_capture

d, name = sys.argv[1], sys.argv[2]


def lines(f):
    with open(os.path.join(d, f), encoding="utf-8") as fh:
        return [x.rstrip("\n") for x in fh if x.strip()]


clients, seen = lines("clients"), parse_capture.main(os.path.join(d, "capture.pcap"))
assert len(clients) == len(seen), "%d clients, %d connections" % (len(clients), len(seen))
for row, client in zip(seen, clients):
    row.pop("clientPort")
seen = [dict(client=c, **r) for c, r in zip(clients, seen)]
seen[1]["result"] = lines("plain")[-1].split("failed: ")[-1]
settings = {}
for s in lines("settings"):
    key, value, source = s.split("|")
    settings[key] = {"value": value, "source": source}
suites = {}
for s in lines("suites"):
    v, suite = s.split()
    suites.setdefault(v, []).append(suite)
print(json.dumps({
    "configuration": name, "observedAt": lines("at")[0],
    "software": {"server": "PostgreSQL 18.7 (tag REL_18_7)", "tlsLibrary": "OpenSSL 3.5.9 (tag openssl-3.5.9)"},
    "settings": settings, "pg_hba.conf": lines("hba"),
    "passwordVerifierFormat": lines("verifier")[0],
    "passiveCapture": seen,
    "activeProbe": {
        "serverSignature": [x.split(": ")[1] for x in lines("probe") if x.startswith("Peer signature type")][0],
        "acceptedCipherSuites": suites,
        "reportedToPsql": lines("psql")[-1]}}, indent=1))
