#!/usr/bin/env python3
"""Turn the raw output of one run_lab.sh configuration into one evidence file (JSON on stdout)."""
import json
import os
import re
import sys

import parse_ssh

d, name, port = sys.argv[1:4]


def text(f):
    with open(os.path.join(d, f), encoding="utf-8", errors="replace") as fh:
        return fh.read()


def first(pattern, s):
    m = re.search(pattern, s, re.M)
    return m[1] if m else None


labels = text("clients").splitlines()
seen = parse_ssh.main(os.path.join(d, "capture.pcap"), port)
assert len(labels) == len(seen), "%d clients, %d connections" % (len(labels), len(seen))
lists = seen[0]["serverLists"]
rows = []
for i, (label, row) in enumerate(zip(labels, seen), 1):
    assert row.pop("serverLists") == lists, "the server's lists changed"
    row.pop("serverBanner")
    client, server = text("client-%d" % i), text("server-%d" % i)
    row["clientReports"] = first(r"kex: algorithm: ([a-z]+[0-9][\w@.-]*)(?: |$)", client)
    row["serverLogged"] = first(r"kex: algorithm: ([a-z]+[0-9][\w@.-]*)(?: |$)", server)
    row["userKeyLogged"] = first(r"Accepted publickey for .* ssh2: (\S+)", server)
    if re.search("not using a post-quantum key exchange", client):
        row["clientWarned"] = "connection is not using a post-quantum key exchange algorithm"
    rows.append(dict(client=label, **row))
with open(os.path.join(d, "keyscan"), encoding="utf-8") as fh:
    scan = [json.loads(x) for x in fh if x.startswith("{")]
# ssh-keyscan -O json, a separate tool: the same lists, and every host key
for s in scan:
    k = s["kexinit"]
    ours = [x for x in k["kex_algs"] if not x.startswith(("ext-info-", "kex-strict-"))]
    assert [ours, k["server_host_key_algs"], k["enc_algs_ctos"]] == [lists[x] for x in parse_ssh.LISTS[:3]], "ssh-keyscan differs"
keyscan = {"agreesWithServerLists": bool(scan), "hostKeys": [{"type": s["hostkey"]["type"], "bits": s["hostkey"]["bits"]} for s in scan]}
print(json.dumps({
    "configuration": name, "observedAt": text("at").strip(),
    "software": {"server": "OpenSSH, tag V_10_7_P1", "serverReports": text("version").strip()},
    "sshd_config": text("sshd_config.shown").splitlines(),
    "serverLists": lists, "keyscan": keyscan, "connections": rows}, indent=1))
