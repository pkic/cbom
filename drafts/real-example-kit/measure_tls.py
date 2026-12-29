#!/usr/bin/env python3
"""Measure what a TLS server permits and negotiates, and write the result as an evidence file.

    python3 measure_tls.py <host:port> <evidence file> [--openssl <path>] [--starttls <protocol>] [--name <server name>]

It needs OpenSSL 3.5 or later on the machine that runs it. It needs no root rights and no change to the server.
Every connection comes from this script, so the file shows what the server does with these test clients. It does
not show what the server's real clients negotiate. Measure only a server that you run or may test: the script
opens about a hundred connections.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

GROUPS = ["X25519MLKEM768", "SecP256r1MLKEM768", "SecP384r1MLKEM1024", "MLKEM512", "MLKEM768", "MLKEM1024", "X25519",
          "prime256v1", "secp384r1", "secp521r1", "X448", "ffdhe2048", "ffdhe3072", "ffdhe4096", "ffdhe6144", "ffdhe8192"]
TLS13 = ["TLS_AES_256_GCM_SHA384", "TLS_CHACHA20_POLY1305_SHA256", "TLS_AES_128_GCM_SHA256", "TLS_AES_128_CCM_SHA256",
         "TLS_AES_128_CCM_8_SHA256"]
CLIENTS = [
    ("hybrid and X25519, a key share for each", ["-tls1_3", "-groups", "*X25519MLKEM768:*X25519"], ["X25519MLKEM768", "x25519"]),
    ("hybrid only", ["-tls1_3", "-groups", "X25519MLKEM768"], ["X25519MLKEM768"]),
    ("X25519 only", ["-tls1_3", "-groups", "X25519"], ["x25519"]),
    ("hybrid and X25519, a key share for the hybrid only", ["-tls1_3", "-groups", "*X25519MLKEM768:X25519"],
     ["X25519MLKEM768", "x25519"]),
    ("TLS 1.2", ["-tls1_2"], None)]
NAMES = {"X25519": "x25519", "X448": "x448", "prime256v1": "secp256r1", "P-256": "secp256r1", "P-384": "secp384r1",
         "P-521": "secp521r1"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("server")
    ap.add_argument("out")
    ap.add_argument("--openssl", default="openssl")
    ap.add_argument("--starttls")
    ap.add_argument("--name", help="the server name to ask for (SNI), if it differs from the host")
    a = ap.parse_args()
    version = subprocess.run([a.openssl, "version"], capture_output=True, text=True).stdout.strip()
    m = re.match(r"OpenSSL (\d+)\.(\d+)", version)
    if not m or (int(m[1]), int(m[2])) < (3, 5):
        sys.exit("This needs OpenSSL 3.5 or later. Found: %s. Use --openssl to name another one." % (version or "none"))
    base = [a.openssl, "s_client", "-connect", a.server]
    if a.starttls:
        base += ["-starttls", a.starttls]
    if a.name:
        base += ["-servername", a.name]

    def connect(*args):
        """One handshake: what was negotiated, or None if there was no TLS connection."""
        try:
            r = subprocess.run(base + list(args), stdin=subprocess.DEVNULL, capture_output=True, timeout=15)
        except subprocess.TimeoutExpired:
            return None, "no answer in 15 seconds"
        text = (r.stdout + r.stderr).decode("utf-8", "replace")
        new = re.search(r"^New, (TLSv[\d.]+), Cipher is (\S+)", text, re.M)
        if not new or new[2] == "(NONE)":
            alert = re.search(r"alert number (\d+)", text)
            error = re.search(r"(?:connect:errno=\d+|error:[^\n]*)", text)
            return None, "alert %s" % alert[1] if alert else (error[0][-120:] if error else "no TLS connection")
        out = {"version": re.sub(r"^TLSv", "", re.search(r"^\s*Protocol\s*: (\S+)", text, re.M)[1]
                                 if re.search(r"^\s*Protocol\s*: (\S+)", text, re.M) else new[1]), "cipherSuite": new[2]}
        group = (re.search(r"^Negotiated TLS1\.3 group: (?!<NULL>)(\S+)", text, re.M)
                 or re.search(r"^(?:Peer|Server) Temp Key: (?:ECDH, |DH, )?([^,\s]+)", text, re.M))
        if group:
            out["group"] = NAMES.get(group[1], group[1])
        sig = re.search(r"^Peer signature type: (\S+)", text, re.M)
        if sig:
            out["signature"] = sig[1]
        return out, None

    first, why = connect()
    if not first:
        sys.exit("No TLS connection to %s: %s" % (a.server, why))
    started = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = [dict(client="openssl s_client, default settings", **first)]
    for label, args, offered in CLIENTS:
        got, why = connect(*args)
        rows.append(dict({"client": "openssl s_client: " + label}, **({"groupsOffered": offered} if offered else {}),
                         **(got or {"refused": why})))
    groups = [NAMES.get(g, g) for g in GROUPS if connect("-tls1_3", "-groups", g)[0]]
    suites = {"1.3": [s for s in TLS13 if (connect("-tls1_3", "-ciphersuites", s)[0] or {}).get("cipherSuite") == s], "1.2": []}
    if any(r.get("version") == "1.2" for r in rows):
        names = subprocess.run([a.openssl, "ciphers", "ALL:COMPLEMENTOFALL:@SECLEVEL=0"], capture_output=True, text=True).stdout
        suites["1.2"] = [s for s in names.strip().split(":") if not s.startswith("TLS_")
                         and (connect("-tls1_2", "-cipher", s + ":@SECLEVEL=0")[0] or {}).get("cipherSuite") == s]
    versions = (["1.2"] if suites["1.2"] else []) + (["1.3"] if suites["1.3"] else [])
    result = {"observedAt": started, "client": version, "connections": rows, "acceptedVersions": versions,
              "acceptedGroups": groups, "acceptedCipherSuites": suites, "serverSignature": first.get("signature", "unknown")}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")
    for r in rows:
        print("%-72s %s" % (r["client"], r.get("group") and "%s, TLS %s" % (r["group"], r["version"]) or r.get("refused", "connected")))
    print("The server permits these groups: %s\nwrote %s" % (", ".join(groups) or "none in TLS 1.3", a.out))


if __name__ == "__main__":
    main()
