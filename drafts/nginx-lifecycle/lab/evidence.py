#!/usr/bin/env python3
"""Turn the raw output of one run_lab.sh configuration into one evidence file (JSON on stdout)."""
import json
import os
import sys

import parse_capture

d, name, curve = sys.argv[1:4]
clients = [x.rstrip("\n").split("\t") for x in open(os.path.join(d, "clients"), encoding="utf-8")]
seen = parse_capture.main(os.path.join(d, "capture.pcap"))
assert len(clients) == len(seen), "%d clients, %d connections" % (len(clients), len(seen))
rows = []
for (label, reported, logged), row in zip(clients, seen):
    row.pop("clientPort")
    rows.append(dict(client=label, **row, clientReports=reported, nginxLogged=logged))
print(json.dumps({
    "configuration": name,
    "ssl_ecdh_curve": curve or "not set (nginx default: auto)",
    "observedAt": open(os.path.join(d, "at")).read().strip(),
    "software": {"server": "nginx 1.30.6", "tlsLibrary": "OpenSSL 3.5.9"},
    "passiveCapture": rows}, indent=1))
