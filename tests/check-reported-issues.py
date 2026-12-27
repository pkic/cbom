#!/usr/bin/env python3
"""Regression checks for evaluator defects reported on GitHub.

Each check rebuilds the reproduction given in its issue and confirms the fixed
behaviour, so the defect cannot come back without a test failing.

  #99   A BOM-Link fragment names a bom-ref, not the interfaceId label.
  #100  A guard key the evaluator does not read is refused, not ignored.
  #102  A claim over a refused document is valid against claim.schema.json.
  #139  An interface whose type is declared unknown is reported and fails I7; it
        does not disappear from the report.
  #126  A combiner whose parts include a key-exchange primitive is key exchange
        (review of #126, point 3).
  #143  Malformed or missing input is a usage error (exit 2) with a short
        message, not a traceback and exit 1.
  #195  A 2.0 document of the newer draft, which has refId in place of bom-ref,
        is refused, not judged.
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

# ----------------------------------------------------------------- #139 ---
SENSOR = os.path.join(EX, "cbom-iot-sensor-s1-product.cdx.json")
TYPE, MARKER = "pkic:profile:interfaceType", "pkic:profile:disclosure:interfaceType"


def retyped(case, change, edit=None):
    """Evaluate the sensor record after change(property) on radio-lorawan's interface type, and edit(element)."""
    doc = load(SENSOR)
    el = next(c for c in doc["inventories"][0]["components"]
              if any(p.get("name") == TYPE and p.get("value") == "interconnect" for p in c.get("properties", [])))
    el["properties"] = [q for q in (change(p) if p["name"] == TYPE else p for p in el["properties"]) if q]
    if edit:
        edit(el)
    path = os.path.join(tmp, "type-%s.cdx.json" % case)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(doc, fh)
    proc = run("validate_cbom.py", path, "profile-interface-enumeration.rules.json", "--json")
    rep = json.loads(proc.stdout)["report"]
    rows = {i["interfaceId"]: {r["id"].split("#")[1]: r for r in i["rows"]} for i in rep["interfaces"]}
    return proc.returncode, rows, {r["id"].split("#")[1]: r for r in rep["product"]}


for marker in ("unknown", "withheld"):
    rc, rows, prod = retyped(marker, lambda p: {"name": MARKER, "value": marker})
    i7 = rows.get("radio-lorawan", {}).get("I7", {})
    report(rc == 1 and len(rows) == 2 and i7.get("state") == marker and not i7.get("ok") and prod["P1"]["ok"],
           "#139 an interface type declared %s is reported: the interface is counted and fails I7" % marker,
           "exit %d, %s" % (rc, json.dumps(rows)))
rc, rows, prod = retyped("silent", lambda p: None)
report(rc == 0 and list(rows) == ["sto-keys"],
       "#139 an element that says nothing about an interface type is still not an interface",
       "exit %d, %s" % (rc, json.dumps(rows)))

# ----------------------------------------------------------------- #108 ---
# I1 and I2 apply to every interface except a storage interface. With the type
# declared unknown or withheld, a stated protocol and version are still checked.
def no_version(el):
    el["properties"] = [p for p in el["properties"] if p["name"] != "pkic:profile:protocolVersion"]


for marker in ("unknown", "withheld"):
    def mark(p, marker=marker):
        return {"name": MARKER, "value": marker}
    rc, rows, prod = retyped("stated-" + marker, mark)
    got = rows.get("radio-lorawan", {})
    report(rc == 1 and all(got[r]["state"] == "value" and got[r]["ok"] for r in ("I1", "I2"))
           and [r for r in got if not got[r]["ok"]] == ["I7"],
           "#108 an interface type declared %s: a stated protocol and version are evaluated, and only I7 fails" % marker,
           "exit %d, %s" % (rc, json.dumps(got)))
    rc, rows, prod = retyped("noversion-" + marker, mark, no_version)
    got = rows.get("radio-lorawan", {})
    report(rc == 1 and got["I1"]["state"] == "value" and got["I2"]["ok"] and got["I2"]["state"] == "n/a"
           and got["I2"]["detail"].startswith("undecided") and [r for r in got if not got[r]["ok"]] == ["I7"],
           "#108 an interface type declared %s: a missing version is undecided, not a second failure" % marker,
           "exit %d, %s" % (rc, json.dumps(got)))
report(rows["sto-keys"]["I1"]["detail"] == "not applicable (interfaceType='storage')",
       "#108 a storage interface still owes no protocol", json.dumps(rows["sto-keys"]["I1"]))

# ----------------------------------------------------------------- #126 ---
# A hybrid TLS group written as a combiner that depends on its parts, as the
# lab CBOMs in the #126 report write X25519MLKEM768. The TLS interface links
# the group in place of x25519.
sys.path.insert(0, M)
import validate_cbom as V  # noqa: E402

TLS = "crypto:protocol:tls-https"
X25519 = "crypto:algo:x25519"


def algorithm(ref, name, primitive):
    return {"type": "cryptographic-asset", "bom-ref": ref, "name": name,
            "cryptoProperties": {"assetType": "algorithm",
                                 "algorithmProperties": {"primitive": primitive}}}


def hybrid(case, algorithms, links, parts):
    """The product record with the TLS interface linking links in place of x25519."""
    bom = load(PRODUCT)
    bom["inventories"][0]["components"] += [algorithm(*a) for a in algorithms]
    related = find(bom, TLS)["cryptoProperties"]["protocolProperties"]["relatedCryptographicAssets"]
    related[:] = [r for r in related if r.get("ref") != X25519] + \
                 [{"type": "algorithm", "ref": ref} for ref in links]
    bom["dependencies"] += [{"ref": ref, "dependsOn": on} for ref, on in parts.items()]
    path = os.path.join(tmp, "kex-%s.cdx.json" % case)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(bom, fh, indent=1)
    proc = run("validate_cbom.py", path, "profile-interface-disclosure.rules.json")
    try:
        kex = {i["interfaceId"]: i for i in V.extract_interfaces(bom)}[TLS]["keyExchange"]
    except Exception as exc:  # a crash is a failure of the check, not of the script
        kex = "error: %r" % exc
    return proc, kex


MLKEM = ("crypto:algo:ml-kem-768", "ML-KEM-768", "kem")
GROUP = "crypto:algo:x25519mlkem768"

proc, kex = hybrid("combiner", [MLKEM, (GROUP, "X25519MLKEM768", "combiner")],
                   [GROUP], {GROUP: [MLKEM[0], X25519]})
report(proc.returncode == 0 and kex == "X25519MLKEM768",
       "#126 a combiner of ML-KEM-768 (kem) and x25519 (key-agree) is keyExchange X25519MLKEM768",
       "exit %d, keyExchange %r\n%s" % (proc.returncode, kex, proc.stdout))

proc, kex = hybrid("combiner-no-kex",
                   [("crypto:algo:hkdf", "HKDF-SHA256", "kdf"), ("crypto:algo:sha256", "SHA-256", "hash"),
                    (GROUP, "X25519MLKEM768", "combiner")],
                   [GROUP], {GROUP: ["crypto:algo:hkdf", "crypto:algo:sha256"]})
report(proc.returncode == 1 and kex is None and "[FAIL] interface-disclosure#I3" in proc.stdout,
       "#126 a combiner with no key-exchange part is not key exchange",
       "exit %d, keyExchange %r" % (proc.returncode, kex))

proc, kex = hybrid("kem", [(GROUP, "X25519MLKEM768", "kem")], [GROUP], {})
report(proc.returncode == 0 and kex == "X25519MLKEM768",
       "#126 a single kem entry for the group is read as before",
       "exit %d, keyExchange %r" % (proc.returncode, kex))

OUTER, INNER = "crypto:algo:combiner-a", "crypto:algo:combiner-b"
proc, kex = hybrid("cycle", [MLKEM, (OUTER, "Combiner-A", "combiner"), (INNER, "Combiner-B", "combiner")],
                   [OUTER, INNER], {OUTER: [INNER, MLKEM[0]], INNER: [OUTER]})
report(proc.returncode == 0 and kex == "Combiner-A",
       "#126 combiners that depend on each other are read one level deep, without looping",
       "exit %d, keyExchange %r\n%s" % (proc.returncode, kex, proc.stderr))

proc, kex = hybrid("combiner-ref-object", [MLKEM, (GROUP, "X25519MLKEM768", "combiner")],
                   [GROUP], {GROUP: [{"ref": MLKEM[0]}, X25519]})
report(kex == "X25519MLKEM768" and "Traceback" not in proc.stderr,
       "#126 a dependsOn item that is not a bom-ref string is skipped, not a crash",
       "exit %d, keyExchange %r: %s" % (proc.returncode, kex, proc.stderr[-400:]))

# ----------------------------------------------------------------- #143 ---
# Malformed input is a usage error (exit 2) with a short message, not a
# validation failure (exit 1) with a traceback.
malformed = os.path.join(tmp, "malformed.cdx.json")
with open(malformed, "w", encoding="utf-8") as fh:
    fh.write("{")
proc = run("validate_cbom.py", malformed, "profile-interface-disclosure.rules.json")
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr,
       "#143 malformed CBOM JSON exits 2 with a short message, not a traceback",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

missing = os.path.join(tmp, "missing.cdx.json")
proc = run("validate_cbom.py", missing, "profile-interface-disclosure.rules.json")
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr,
       "#143 a missing CBOM file exits 2 with a short message, not a traceback",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

not_object = os.path.join(tmp, "list.cdx.json")
with open(not_object, "w", encoding="utf-8") as fh:
    fh.write("[]")
proc = run("validate_cbom.py", not_object, "profile-interface-disclosure.rules.json")
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr,
       "#143 a CBOM that is not a JSON object exits 2 with a short message",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

malformed_profile = os.path.join(tmp, "malformed.rules.json")
with open(malformed_profile, "w", encoding="utf-8") as fh:
    fh.write("{")
proc = run("validate_cbom.py", PRODUCT, malformed_profile)
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr,
       "#143 malformed profile JSON exits 2 with a short message, not a traceback",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

not_object_profile = os.path.join(tmp, "list.rules.json")
with open(not_object_profile, "w", encoding="utf-8") as fh:
    fh.write("[]")
proc = run("validate_cbom.py", PRODUCT, not_object_profile)
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr
       and "profile is not a JSON object" in proc.stderr,
       "#143 a profile that is not a JSON object exits 2 with a short message",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

not_object_claim = os.path.join(tmp, "list.claim.json")
with open(not_object_claim, "w", encoding="utf-8") as fh:
    fh.write("[]")
proc = run("validate_cbom.py", PRODUCT, not_object_claim, "--verify-claim")
report(proc.returncode == 2 and proc.stderr.strip() and "Traceback" not in proc.stderr
       and "claim is not a JSON object" in proc.stderr,
       "#143 a claim that is not a JSON object exits 2 with a short message",
       "exit %d, stderr %r" % (proc.returncode, proc.stderr[-400:]))

# ----------------------------------------------------------------- #195 ---
with open(PRODUCT, encoding="utf-8") as fh:
    renamed = fh.read().replace('"bom-ref"', '"refId"')
newer = os.path.join(tmp, "newer-draft.cdx.json")
with open(newer, "w", encoding="utf-8") as fh:
    fh.write(renamed)
proc = run("validate_cbom.py", newer, "profile-interface-disclosure.rules.json")
report(proc.returncode == 4 and "refId" in proc.stdout and "23 October 2026" in proc.stdout,
       "#195 a 2.0 document with refId is refused, and the message names the draft that is read",
       "exit %d, stdout %r" % (proc.returncode, proc.stdout[-600:]))

sys.exit(1 if failures else 0)
