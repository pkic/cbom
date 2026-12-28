#!/usr/bin/env python3
"""Check the starter kit for real examples, drafts/real-example-kit/.

1. Every example that has a facts.yml: its published records are exactly what the kit writes from it.
2. The template, with each TODO filled in: at all three levels, every record conforms to its profiles.
3. Mistakes that a contributor can make are reported: a TODO left in place, a misspelt key, missing evidence.

Usage:  python3 tests/check-real-example-kit.py
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    import yaml  # noqa: F401
except ImportError:
    print("    SKIPPED: PyYAML is not installed")
    sys.exit(0)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(ROOT, "drafts", "real-example-kit")
failures = 0

EVIDENCE = {
    "observedAt": "2027-01-15T10:00:00Z", "client": "OpenSSL 3.5.9",
    "connections": [
        {"client": "default", "version": "1.3", "cipherSuite": "TLS_AES_256_GCM_SHA384", "group": "X25519MLKEM768"},
        {"client": "both", "version": "1.3", "cipherSuite": "TLS_AES_256_GCM_SHA384", "group": "X25519MLKEM768"},
        {"client": "refused", "refused": "alert 40"},
        {"client": "1.2", "version": "1.2", "cipherSuite": "ECDHE-ECDSA-AES128-GCM-SHA256", "group": "x25519"}],
    "acceptedVersions": ["1.2", "1.3"], "acceptedGroups": ["X25519MLKEM768", "x25519"],
    "acceptedCipherSuites": {"1.3": ["TLS_AES_256_GCM_SHA384"], "1.2": ["ECDHE-ECDSA-AES128-GCM-SHA256"]},
    "serverSignature": "ecdsa_secp256r1_sha256"}
VALUES = {"written": "2027-01-15T10:00:00Z", "purl": "pkg:generic/example@1.0", "url": "https://example.org",
          "keyExchange": "X25519MLKEM768", "enablementMethod": "configuration", "defaultState": "disabled",
          "encryption": "none", "id": "example", "version": "1.0", "licence": "MIT", "tag": "tag:example.org,2027:lab"}


def report(label, good, detail=""):
    global failures
    failures += not good
    print("    %s %s%s" % ("ok  " if good else "FAIL", label, "" if good else "\n         " + detail))


def build(folder, *args):
    r = subprocess.run([sys.executable, os.path.join(KIT, "build.py"), *args, folder], capture_output=True, text=True,
                       encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
    return r.returncode, (r.stdout + r.stderr).strip()


def filled(text):
    out = []
    for line in text.splitlines():
        key = re.match(r"[\s-]*(\w+):", line)
        out.append(line.replace("TODO", VALUES.get(key[1] if key else "", "Example text")))
    return "\n".join(out) + "\n"


for facts in sorted(glob.glob(os.path.join(ROOT, "drafts", "*", "facts.yml"))):
    folder = os.path.dirname(facts)
    if folder != KIT:
        code, out = build(folder, "--check")
        report("%s: %s" % (os.path.basename(folder), "the records match facts.yml"), code == 0, out)

with open(os.path.join(KIT, "facts.yml"), encoding="utf-8") as fh:
    template = fh.read()
work = tempfile.mkdtemp()


def attempt(name, text, evidence=True):
    folder = os.path.join(work, name)
    os.makedirs(os.path.join(folder, "evidence"))
    with open(os.path.join(folder, "facts.yml"), "w", encoding="utf-8") as fh:
        fh.write(text)
    if evidence:
        with open(os.path.join(folder, "evidence", "default.json"), "w", encoding="utf-8") as fh:
            json.dump(EVIDENCE, fh)
    code, out = build(folder)
    made = len(glob.glob(os.path.join(folder, "examples", "*.json")))
    return code, out, made


try:
    full = filled(template)
    code, out, made = attempt("full", full)
    report("the filled template gives four documents, and every record conforms", code == 0 and made == 4, out)
    one = full[:full.index("# ================================================ Level 2")]
    code, out, made = attempt("product-only", one)
    report("level 1 alone gives a product record that conforms, and its SBOM", code == 0 and made == 2, out)
    code, out, _ = attempt("todo", template)
    report("a TODO left in place is reported with its line", code == 1 and "still say TODO" in out, out)
    code, out, _ = attempt("typo", full.replace("licence:", "license:"))
    report("a misspelt key is reported", code == 1 and "unknown key 'license'" in out, out)
    code, out, _ = attempt("no-evidence", full, evidence=False)
    report("missing evidence is reported", code == 1 and "Measure it first" in out, out)
finally:
    shutil.rmtree(work)
print("    %s" % ("all kit checks passed" if not failures else "%d kit checks failed" % failures))
sys.exit(1 if failures else 0)
