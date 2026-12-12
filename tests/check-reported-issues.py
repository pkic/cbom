#!/usr/bin/env python3
"""Regression checks for evaluator defects reported on GitHub.

Each check rebuilds the reproduction given in its issue and confirms the fixed
behaviour, so the defect cannot come back without a test failing.

  #99   A BOM-Link fragment names a bom-ref, not the interfaceId label.
  #100  A guard key the evaluator does not read is refused, not ignored.
  #102  A claim over a refused document is valid against claim.schema.json.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
EX = os.path.join(M, "examples")
PRODUCT = os.path.join(EX, "cbom-keycloak-product.cdx.json")
DEPLOYMENT = os.path.join(EX, "cbom-keycloak-deployment-configured.cdx.json")

failures = 0


def report(ok, text, detail=""):
    global failures
    print("  %s  %s" % ("ok  " if ok else "FAIL", text))
    if not ok:
        failures += 1
        if detail:
            print("        " + detail.strip().replace("\n", "\n        ")[-1200:])


def run(script, *args):
    return subprocess.run([sys.executable, os.path.join(M, script)] + list(args),
                          cwd=M, capture_output=True, text=True)


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def find(node, bom_ref):
    if isinstance(node, dict):
        if node.get("bom-ref") == bom_ref:
            return node
        for value in node.values():
            hit = find(value, bom_ref)
            if hit is not None:
                return hit
    elif isinstance(node, list):
        for value in node:
            hit = find(value, bom_ref)
            if hit is not None:
                return hit
    return None


print("Reproductions from the issues, rebuilt and checked")
tmp = tempfile.mkdtemp(prefix="cbom-issues-")

# ------------------------------------------------------------------ #99 ---
product = load(PRODUCT)
serial = product["serialNumber"].replace("urn:uuid:", "")
svc = find(product, "service:svc-http")
svc.setdefault("properties", []).append(
    {"name": "pkic:profile:interfaceId", "value": "http-listener"})
data = json.dumps(product, indent=1).encode("utf-8")
labelled = os.path.join(tmp, "product-labelled.cdx.json")
with open(labelled, "wb") as fh:
    fh.write(data)

deployment = load(DEPLOYMENT)
digest = hashlib.sha256(data).hexdigest()
repinned = 0
for ref in deployment.get("metadata", {}).get("component", {}).get("externalReferences", []) \
        + deployment.get("externalReferences", []):
    if serial in str(ref.get("url", "")):
        for h in ref.get("hashes", []):
            h["content"] = digest
            repinned += 1
if not repinned:
    def repin(node):
        global repinned
        if isinstance(node, dict):
            if serial in str(node.get("url", "")) and node.get("hashes"):
                for h in node["hashes"]:
                    h["content"] = digest
                    repinned += 1
            for value in node.values():
                repin(value)
        elif isinstance(node, list):
            for value in node:
                repin(value)
    repin(deployment)
deployed = os.path.join(tmp, "deployment.cdx.json")
with open(deployed, "w", encoding="utf-8") as fh:
    json.dump(deployment, fh, indent=1)

proc = run("validate_cbom.py", deployed, "profile-deployment-disclosure.rules.json",
           "--with", labelled)
report(repinned > 0 and proc.returncode == 0,
       "#99 a join still resolves when the cited product labels its interface with interfaceId",
       proc.stdout)

# ----------------------------------------------------------------- #100 ---
profile = load(os.path.join(M, "profile-pqc-migration-ot.rules.json"))
for rule in profile["interfaceRules"]:
    if rule.get("id") == "I3":
        rule["requiredWhen"] = {"attribute": "interfaceType", "equal": "service"}
# The profile extends a base, which check_profile.py resolves beside it, so the
# published profiles are copied next to the altered one.
for name in os.listdir(M):
    if name.startswith("profile-") and name.endswith(".rules.json"):
        shutil.copy(os.path.join(M, name), tmp)
typo = os.path.join(tmp, "profile-pqc-migration-ot.rules.json")
with open(typo, "w", encoding="utf-8") as fh:
    json.dump(profile, fh, indent=2)
proc = run("check_profile.py", typo)
report(proc.returncode != 0 and "requiredWhen uses equal" in proc.stdout,
       "#100 check_profile.py refuses a guard key the evaluator does not read",
       proc.stdout)

schema = load(os.path.join(M, "profile.schema.json"))
guard = schema["definitions"]["requiredWhen"]
report(guard.get("additionalProperties") is False,
       "#100 profile.schema.json allows only the guard keys the evaluator reads")

# ----------------------------------------------------------------- #102 ---
old = load(PRODUCT)
old["specVersion"] = "1.5"
refused = os.path.join(tmp, "cbom-1.5.cdx.json")
with open(refused, "w", encoding="utf-8") as fh:
    json.dump(old, fh)
proc = run("validate_cbom.py", refused, "profile-interface-disclosure.rules.json", "--claim")
bands = []
try:
    claim = json.loads(proc.stdout[proc.stdout.index("{"):proc.stdout.rindex("}") + 1])
    bands = [e.get("carrierBand") for e in claim.get("profiles", [])]
except ValueError:
    pass
report(proc.returncode == 4 and bands == ["unsupported"],
       "#102 a claim over a refused document states carrierBand 'unsupported'",
       "exit %d, bands %r" % (proc.returncode, bands))

sys.exit(1 if failures else 0)
