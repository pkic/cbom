#!/usr/bin/env python3
"""Checks for docs/methodology/scanner_to_profile.py (issue #108).

Inputs, in tests/fixtures/ unless noted:

  scanner/source-scan-1.6        written by hand in the shape a source-code scanner writes: no
                                 subject, no lifecycle phase, algorithms at call sites, a TLS
                                 element with no version and no related algorithms;
                                 answers-complete.json for it, whose SBOM reference is the SHA-256
                                 of example-idp-sbom-1.6.cdx.json
  scanner/source-scan-2.0        a static 2.0 document written by hand: a subject the scanner
                                 names with a system party of its own, the TLS element nested in a
                                 library that provides it, and an annotation on the TLS element
  scanner/suite-links-1.6        written by hand: a TLS element that names its algorithms only
                                 through cipherSuites[].algorithms (#188)
  scanner/cbomkit-keycloak-1.6   trimmed from CBOMkit's published scan of Keycloak (Apache-2.0)
  cdx17/cdxgen-ssh2-1.7          trimmed from cdxgen 12.9.3 output for mscdex/ssh2
  examples/legacy/cbom-keycloak-scanner-output   the working group's network scanner example
  scanner/lab-tls-1.7            not a scanner's: the CBOM a lab page's own code writes for a TLS 1.3
                                 handshake over X25519MLKEM768, written as a combiner, with identity
                                 evidence for each name and no SBOM pointer; answers-lab-tls.json for
                                 it, by the lab's author

One section per property of the converter, numbered as printed. The facts compared (facts_of)
are every attribute validate_cbom.py extract_interfaces() returns for an element, with its markers,
not a list kept here.

Usage:  python3 tests/check-scanner-converter.py
Exit:   0 every check as expected (the last line counts the checks skipped for want of
        jsonschema), 1 otherwise
"""
import copy
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
FIX = os.path.join(ROOT, "tests", "fixtures", "scanner")
CONVERTER = os.path.join(M, "scanner_to_profile.py")
VALIDATOR = os.path.join(M, "validate_cbom.py")
BASE = os.path.join(M, "profile-interface-disclosure.rules.json")
ENTRY = os.path.join(M, "profile-interface-enumeration.rules.json")
SCAN = os.path.join(FIX, "source-scan-1.6.cdx.json")
SCAN20 = os.path.join(FIX, "source-scan-2.0.cdx.json")
ANSWERS = os.path.join(FIX, "answers-complete.json")
SBOM = os.path.join(FIX, "example-idp-sbom-1.6.cdx.json")
CBOMKIT = os.path.join(FIX, "cbomkit-keycloak-1.6.cdx.json")
CBOMKIT_ANSWERS = os.path.join(FIX, "answers-cbomkit-keycloak.json")
NETSCAN = os.path.join(M, "examples", "legacy", "cbom-keycloak-scanner-output.cdx.json")
NETANSWERS = os.path.join(FIX, "answers-network-scan.json")
CDXGEN = os.path.join(ROOT, "tests", "fixtures", "cdx17", "cdxgen-ssh2-1.7.cdx.json")
CDXGEN_ANSWERS = os.path.join(FIX, "answers-cdxgen-ssh2.json")
LAB = os.path.join(FIX, "lab-tls-1.7.cdx.json")
LAB_ANSWERS = os.path.join(FIX, "answers-lab-tls.json")
PY = sys.executable
sys.path.insert(0, M)
import cdx17_to_20  # noqa: E402
import validate_cbom as V  # noqa: E402

try:
    import jsonschema  # noqa: F401
    import referencing  # noqa: F401
    SCHEMA = True
except ImportError:
    SCHEMA = False

NO_REPORT = {"verdict": None, "report": {"product": [], "references": [], "interfaces": []}}
PRODUCER, SCANNER = "party:producer", "party:scanner"
NOT_FACTS = ("interfaceType", "interfaceId", "endpointRoles")
TMP = tempfile.mkdtemp()
bad = skipped = 0


def T(name):
    return os.path.join(TMP, name)


def report(ok, what, detail=None):
    global bad
    print("  %s  %s" % ("ok  " if ok else "FAIL", what))
    if not ok:
        bad += 1
        if detail is not None:
            print("        %s" % (str(detail)[:600],))


def skip(what, why):
    global skipped
    skipped += 1
    print("  SKIP  %s (%s)" % (what, why))


def check(what, fn):
    """Report one check. A check that raises fails, and the others still run."""
    try:
        ok, detail = fn()
    except Exception as err:  # noqa: BLE001
        ok, detail = False, "raised %s: %s" % (type(err).__name__, err)
    report(bool(ok), what, detail)


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def save(obj, path):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2)
    return path


def edit(path, fn):
    """A changed copy of a JSON file."""
    obj = load(path)
    fn(obj)
    return obj


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def convert(scan, answers, name="out.json", profile=BASE, text=False):
    """Run the converter (scan and answers: a path, or an object saved first); return (exit code, JSON
    report, stderr, output path), or with text=True (exit code, stdout, stderr, output path)."""
    scan = save(scan, T("in-" + name)) if isinstance(scan, dict) else scan
    answers = save(answers, T("a-" + name)) if isinstance(answers, (dict, list)) else answers
    out = T(name)
    if os.path.exists(out):
        os.remove(out)
    r = subprocess.run([PY, CONVERTER, scan, answers, out] + ([] if text else ["--json"]) + ["--profile", profile],
                       capture_output=True, text=True)
    if text:
        return r.returncode, r.stdout, r.stderr, out
    try:
        rep = json.loads(r.stdout) if r.stdout.strip() else None
    except ValueError:
        rep = None
    return r.returncode, rep or NO_REPORT, r.stderr, out


def refuses(label, scan, answers, needle):
    rc, _, err, out = convert(scan, answers, "refused.json")
    check("%s is refused, and nothing is written" % label,
          lambda: (rc == 2 and needle in err and not os.path.exists(out), (rc, err[-400:])))


def failed(rep):
    """Every MUST row that fails: product, reference and interface rows."""
    rows = rep["report"]["product"] + rep["report"].get("references", []) + \
        [dict(x, id="%s/%s" % (i["interfaceId"], x["id"])) for i in rep["report"]["interfaces"] for x in i["rows"]]
    return sorted(r["id"] for r in rows if r["level"] == "MUST" and not r["ok"])


def row(rep, iface, rid):
    rows = (rep["report"]["product"] + rep["report"].get("references", [])) if iface is None else next(
        (i["rows"] for i in rep["report"]["interfaces"] if i["interfaceId"] == iface), [])
    return next((x for x in rows if x["id"].endswith("#" + rid)), None)


def facts_of(doc, ref):
    """Every fact validate_cbom.py reads for the interface element ref: each attribute
    extract_interfaces() returns, its 'unknown' markers and its group entries."""
    for i in V.extract_interfaces(doc):
        if i["_element"].get("bom-ref") != ref:
            continue
        out = {k: v for k, v in i.items() if not k.startswith("_") and k not in NOT_FACTS and V.present(v)}
        out.update({"disclosure:" + k: v for k, v in i["_disclosure"].items()})
        for prefix, groups in (("", i["_groups"]), ("disclosure:", i["_groupMarkers"])):
            for g, entries in groups.items():
                for key, attrs in entries.items():
                    out.update({"%s%s:%s:%s" % (prefix, g, key, a): v for a, v in attrs.items()})
        return out
    return {}


def output(path):
    """A converted document, or {} when the converter wrote none."""
    return load(path) if os.path.exists(path) else {}


def facts(path, ref):
    return facts_of(output(path), ref)


def as_interface(scan, ref):
    """What the validator would read from a scanner element, were it itself marked as an interface."""
    doc = cdx17_to_20.convert(load(scan) if isinstance(scan, str) else copy.deepcopy(scan))
    component(doc, ref).setdefault("properties", []).append({"name": "pkic:profile:interfaceType", "value": "x"})
    return facts_of(doc, ref)


def has_facts(f, g):
    """f states every fact g states, the same, ignoring case and the order of a list."""
    norm = lambda v: sorted(str(x).casefold() for x in v) if isinstance(v, list) else [str(v).casefold()]  # noqa: E731
    return set(g) <= set(f) and all(norm(f[k]) == norm(g[k]) for k in g)


def component(doc, ref):
    return next((c for c in V.document_parts(doc)[1] if c.get("bom-ref") == ref), {})


def subject(path):
    return V.document_parts(output(path))[0]


def dependencies(doc):
    return {d["ref"]: d.get("dependsOn", []) for d in doc.get("dependencies", [])}


def pointer(doc, ptr):
    node = doc
    for part in ptr.lstrip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def cited(doc, ref, producer=False):
    """{value: party} for every value of the interface ref cited to the scan (or, with producer=True,
    to the producer)."""
    out = {}
    for c in doc.get("citations", []):
        if (c["attributedTo"] == PRODUCER) != producer:
            continue
        for p in c["pointers"]:
            if p.startswith("/inventories/0/components/") and \
                    doc["inventories"][0]["components"][int(p.split("/")[4])].get("bom-ref") == ref or \
                    p.startswith("/dependencies/") and doc["dependencies"][int(p.split("/")[2])]["ref"] == ref:
                v = pointer(doc, p)
                out[v if isinstance(v, str) else json.dumps(v, sort_keys=True)] = c["attributedTo"]
    return out


def citation_of(doc, ptr):
    return [c for c in doc.get("citations", []) if ptr in c["pointers"]]


def kept(scan, out):
    """The scanner's content, as cdx17_to_20.py converts it, is in the output unchanged; the producer's
    statements are only added: list entries at the end, and subject fields the scanner left out."""
    before, after = cdx17_to_20.convert(load(scan)), output(out)
    problems = []
    b_el = V.document_parts(before)[1] if before.get("inventories") else []
    if V.document_parts(after)[1][:len(b_el)] != b_el:
        problems.append("elements differ")
    bs, as_ = (before.get("inventories") or [{}])[0].get("subject") or {}, V.document_parts(after)[0]
    for k, v in bs.items():
        if (as_.get(k, [])[:len(v)] if isinstance(v, list) else as_.get(k)) != v:
            problems.append("subject %s differs" % k)
    if set(as_) - set(bs) - {"type", "name", "version", "parties", "identifiers", "properties"}:
        problems.append("subject has new keys %s" % sorted(set(as_) - set(bs)))
    bm, am = dict(before.get("metadata") or {}), dict(after.get("metadata") or {})
    bl, al = bm.pop("lifecycles", []), am.pop("lifecycles", [])
    if bm != am or al[:len(bl)] != bl:
        problems.append("metadata differs")
    lists = ("dependencies", "annotations", "compositions", "externalReferences", "properties", "citations")
    for key in lists:
        if (after.get(key) or [])[:len(before.get(key) or [])] != (before.get(key) or []):
            problems.append("%s differ" % key)
    for key in set(before) - set(lists) - {"inventories", "metadata", "serialNumber", "version"}:
        if after.get(key) != before[key]:
            problems.append("%s differs" % key)
    return problems


def fscan():
    """A 1.6 scan whose TLS element gives every kind of fact the validator reads from one."""
    def alg(ref, name, primitive, env=None):
        ap = dict({"primitive": primitive}, **({"executionEnvironment": env} if env else {}))
        return {"type": "cryptographic-asset", "bom-ref": ref, "name": name,
                "cryptoProperties": {"assetType": "algorithm", "algorithmProperties": ap}}
    return {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
            "serialNumber": "urn:uuid:11111111-2222-3333-4444-555555555555",
            "metadata": {"timestamp": "2026-01-01T00:00:00Z", "lifecycles": [{"phase": "build"}],
                         "component": {"type": "application", "name": "App", "version": "1.0", "bom-ref": "app"}},
            "components": [
                {"type": "library", "bom-ref": "lib", "name": "openssl", "purl": "pkg:generic/openssl@3.0",
                 "properties": [{"name": "pkic:profile:moduleValidationScheme", "value": "fips-140-3"}]},
                {"type": "cryptographic-asset", "bom-ref": "tls", "name": "TLS",
                 "cryptoProperties": {"assetType": "protocol", "protocolProperties": {
                     "type": "tls", "version": "1.3", "cryptoRefArray": ["ecdh", "aes", "key"],
                     "cipherSuites": [{"name": "TLS_AES_256_GCM_SHA384", "tlsGroups": ["x25519", "secp256r1"],
                                       "tlsSignatureSchemes": ["ecdsa_secp256r1_sha256"]}]}}},
                alg("ecdh", "ECDH", "key-agree", "hardware"), alg("aes", "AES-256-GCM", "ae", "hardware"),
                alg("aes128", "AES-128-GCM", "ae", "hardware"),
                alg("chacha", "ChaCha20-Poly1305", "ae", "software-plain-ram"), alg("kw", "AES-KW", "key-wrap"),
                {"type": "cryptographic-asset", "bom-ref": "key", "name": "server-key",
                 "cryptoProperties": {"assetType": "related-crypto-material", "relatedCryptoMaterialProperties": {
                     "type": "private-key", "algorithmRef": "ecdh", "format": "PEM",
                     "securedBy": {"mechanism": "Software", "algorithmRef": "kw"}}}}],
            "dependencies": [{"ref": "lib", "provides": ["tls"]}]}


def fans(props=None, **kw):
    f = dict({"bom-ref": "svc", "name": "Listener", "interfaceType": "service", "scannerElement": "TLS",
              "endpointRoles": {"server": "App"}}, **({"properties": props} if props else {}), **kw)
    return {"producer": {"name": "Org", "timestamp": "2026-12-13T08:00:00Z"},
            "subject": {"type": "product", "identifier": "pkg:generic/app@1.0"},
            "coverage": "all", "absent": {"management-interface": "no-configuration-surface"}, "interfaces": [f]}


print("0. The source scan, alone and with the producer's answers")
r = subprocess.run([PY, VALIDATOR, SCAN, BASE, "--json"], capture_output=True, text=True)
want = ["interface-disclosure#P%d" % n for n in range(1, 7)]
check("alone fails P1 to P6", lambda: (r.returncode == 1 and [x for x in failed(json.loads(r.stdout)) if "#P" in x] == want,
                                       r.stdout[-300:]))
rc, rep, err, out = convert(SCAN, ANSWERS)
doc = output(out)
check("with the answers conforms to the baseline, written as CycloneDX 2.0 with the three answered interfaces",
      lambda: (rc == 0 and rep["verdict"] == "conforms" and doc["specVersion"] == "2.0"
               and sorted(i["interfaceId"] for i in rep["report"]["interfaces"]) == ["int-cluster", "mgmt-admin",
                                                                                     "svc-tokens"],
               (rc, failed(rep), err[-400:])))
f = facts(out, "svc-tokens")
check("reads I3 to I5 from the algorithms the answers link: ECDH, AES128-GCM, RSASSA-PSS and Ed25519",
      lambda: (f.get("keyExchange") == "ECDH" and f.get("encryption") == "AES128-GCM"
               and sorted(f.get("authentication") or []) == ["Ed25519", "RSASSA-PSS"], f))
deps, tls = dependencies(doc), component(doc, "4e1f6f0a-0001")
check("an interface the scanner did not see is a new service that depends on those algorithms; the one over the "
      "scanner's TLS element depends on it, and the TLS element carries no answer",
      lambda: (sorted(deps.get("svc-tokens", [])) == ["4e1f6f0a-0002", "4e1f6f0a-0003", "4e1f6f0a-0004", "4e1f6f0a-0005"]
               and component(doc, "svc-tokens")["type"] == component(doc, "int-cluster")["type"] == "service"
               and deps.get("int-cluster") == ["4e1f6f0a-0001"] and tls["name"] == "TLS" and not tls.get("properties"),
               (deps, tls)))
check("says what stays as inventory", lambda: ("2 scanner element(s) are not linked" in err, err[-300:]))
src = load(SCAN)["serialNumber"]
link = [x for x in doc.get("externalReferences", []) if x.get("url") == "urn:cdx:%s/1" % src[len("urn:uuid:"):]]
sbom = [x for x in doc.get("externalReferences", []) if V.ref_props(x).get("context") == "sbom"]
check("is a new document that points to the scanner's by BOM-Link and SHA-256; the SBOM reference carries the "
      "SHA-256 of a real file",
      lambda: (doc["serialNumber"] != src and link[0]["hashes"][0]["content"] == sha256(SCAN)
               and sbom[0]["hashes"][0]["content"] == sha256(SBOM), (link, sbom)))
check("cites only the cluster interface's protocol, TLS, to the scan; every link to an algorithm is the producer's",
      lambda: (cited(doc, "int-cluster") == {"TLS": SCANNER} and not cited(doc, "svc-tokens")
               and not cited(doc, "mgmt-admin"), cited(doc, "int-cluster")))

print("1. The scanner's content is kept as cdx17_to_20.py converts it; the answers only add")
for scan, answers, name in ((SCAN, ANSWERS, "out.json"), (SCAN20, ANSWERS, "from-2.0.json"),
                            (CBOMKIT, CBOMKIT_ANSWERS, "cbomkit.json"), (CDXGEN, CDXGEN_ANSWERS, "cdxgen-base.json"),
                            (NETSCAN, NETANSWERS, "net-base.json")):
    rc, rep, err, out = convert(scan, answers, name)
    problems = kept(scan, out) if os.path.exists(out) else ["no output (%d): %s" % (rc, err[-200:])]
    check("%s: every element, the subject, the metadata, dependencies and annotations are kept; the timestamp is "
          "the scanner's" % os.path.basename(scan),
          lambda: (not problems and output(out)["metadata"].get("timestamp") == load(scan)["metadata"].get("timestamp"),
                   problems))
rc, rep, err, out = convert(CDXGEN, CDXGEN_ANSWERS, "cdxgen-name.json")
md5 = ("crypto/algorithm/md5@1.2.840.113549.2.5: identity evidence for the name is dropped (2.0 has no identity "
       "scheme for a name); its 1.x occurrences are kept (2 with a location)")
check("cdxgen-ssh2-1.7.cdx.json: each element whose identity evidence for the name is dropped is a note, on stderr "
      "and in the --json report, saying whether its occurrences with a location are kept",
      lambda: (os.path.exists(out) and "note: " + md5 in err and md5 in rep.get("converter", {}).get("notes", []),
               err[-400:]))
doc = output(T("net-base.json"))
check("the answered names are on the new elements; the scanner's names stay on its elements",
      lambda: (component(doc, "crypto:protocol:443")["name"] == "TLS on port 443"
               and component(doc, "svc-https")["name"] == "Main HTTPS listener (port 443)", None))
scan = load(NETSCAN)
scan["components"].append({"type": "cryptographic-asset", "bom-ref": "crypto:algo:rsa", "name": "RSA", "cryptoProperties":
                           {"assetType": "algorithm", "algorithmProperties": {"primitive": "signature"}}})
rc, rep, err, out = convert(scan, edit(NETANSWERS, lambda a: a["interfaces"][0].__setitem__("uses", ["RSA"])),
                            "net-rsa-out.json")
doc = output(out)
pp = component(doc, "crypto:protocol:443").get("cryptoProperties", {}).get("protocolProperties", {})
check("an algorithm the answer links is a dependency of the new element, not a related asset of the scanner's "
      "element, and is not cited to the scan",
      lambda: ([x["ref"] for x in pp["relatedCryptographicAssets"]] ==
               ["crypto:algo:x25519", "crypto:algo:aes-256-gcm", "crypto:algo:ecdsa-p256"]
               and "crypto:algo:rsa" in dependencies(doc)["svc-https"]
               and "crypto:algo:rsa" not in cited(doc, "svc-https"), (pp, dependencies(doc).get("svc-https"))))

print("2. Each interface is a new element; what it takes from the scanner element is cited to party:scanner")
doc = output(T("net-base.json"))
f, g = facts(T("net-base.json"), "svc-https"), as_interface(NETSCAN, "crypto:protocol:443")
check("the validator reads every fact from the new element that it reads from the scanner's element",
      lambda: (has_facts(f, g) and f["protocolVersion"] == "1.3" and f["keyExchange"] == "x25519", (f, g)))
check("the TLS version and the three algorithms, which the operator did not answer, are cited to party:scanner",
      lambda: (cited(doc, "svc-https") == {"TLS": SCANNER, "1.3": SCANNER, "crypto:algo:x25519": SCANNER,
                                           "crypto:algo:aes-256-gcm": SCANNER, "crypto:algo:ecdsa-p256": SCANNER},
               cited(doc, "svc-https")))
notes = [c["note"] for c in doc.get("citations", []) if c["attributedTo"] == SCANNER]
check("the note of a citation to the scan says the values are as read from the scanner's element (the validator's "
      "reading, 'TLS' for the scanner's 'tls'), not as the scanner wrote them",
      lambda: (notes and all("as read from the scanner's element" in n and "as the scanner wrote" not in n
                             for n in notes), notes))
check("on the element the 1.x scanner typed 'other', the answered protocol (HTTP) is the producer's, cited to it",
      lambda: (cited(doc, "mgmt-health") == {} and facts(T("net-base.json"), "mgmt-health")["protocol"] == "HTTP"
               and cited(doc, "mgmt-health", True).get("HTTP") == PRODUCER, cited(doc, "mgmt-health", True)))
fpath = save(fscan(), T("facts-scan.json"))
rc, rep, err, out = convert(fpath, fans(), "facts-out.json")
f, g, c = facts(out, "svc"), as_interface(fscan(), "tls"), cited(output(out), "svc")
check("every fact the scanner's element gives (%d, read from validate_cbom.py) is read from the new element, the "
      "groups and signature schemes in cipherSuites and the library's validation scheme included" % len(g),
      lambda: (len(g) >= 12 and has_facts(f, g) and sorted(f.get("keyExchangeSupported") or []) == ["secp256r1", "x25519"]
               and f.get("moduleValidationScheme") == "fips-140-3", (rc, f, g, err[-300:])))
check("what is written on the new element from the scan is cited to party:scanner: protocol, version, library, "
      "validation scheme, supported group",
      lambda: (all(c.get(v) == SCANNER for v in ("TLS", "1.3", "pkg:generic/openssl@3.0", "fips-140-3", "x25519")), c))

print("3. A closed set of answer keys with typed values")
for label, mutate, needle in (
        ("an unknown top-level key (coverge)", lambda a: a.__setitem__("coverge", a.pop("coverage")),
         "unknown key 'coverge'"),
        ("an unknown interface key (protocolversion)",
         lambda a: a["interfaces"][0].__setitem__("protocolversion", a["interfaces"][0].pop("protocolVersion")),
         "unknown key 'protocolversion'"),
        ("protocol inside properties", lambda a: a["interfaces"][1]["properties"].__setitem__("protocol", "SSH"),
         "give it as protocol, not inside properties"),
        ("an attribute no profile names", lambda a: a["interfaces"][1]["properties"].__setitem__("cipher", "x"),
         "'cipher' is not an attribute"),
        ("a subject property no profile names", lambda a: a.__setitem__("properties", {"foo": "x"}),
         "'foo' is not an attribute"),
        ("an object as a property value",
         lambda a: a["interfaces"][0]["properties"].__setitem__("implementingLibrary", {"x": 1}),
         "must be a string or a list of strings"),
        ("a number as a reason for absence", lambda a: a.__setitem__("absent", {"management-interface": 5}),
         "absent.management-interface must be a string"),
        ("a sha256 that is not 64 hex digits", lambda a: a["references"][0].__setitem__("sha256", "nothex"),
         "sha256 must be 64 hexadecimal digits"),
        ("a number as a url", lambda a: a["references"][0].__setitem__("url", 5), "url is required and must be a string"),
        ("uses that is not a list", lambda a: a["interfaces"][1].__setitem__("uses", "ECDH"), "uses must list"),
        ("empty endpointRoles", lambda a: a["interfaces"][0].__setitem__("endpointRoles", {}), "endpointRoles must map"),
        ("an interface with no type", lambda a: a["interfaces"][1].pop("interfaceType"), "interfaceType is required"),
        ("an interface with no name", lambda a: a["interfaces"][1].pop("name"), "name is required"),
        ("no producer", lambda a: a.pop("producer"), "producer is required"),
        ("answers without a producer timestamp", lambda a: a["producer"].pop("timestamp"),
         "INPUT: producer.timestamp is required"),  # with its prefix: a traceback quotes the source line, too
        ("a producer timestamp that is not a date-time", lambda a: a["producer"].__setitem__("timestamp", "yesterday"),
         "producer.timestamp is required"),
        ("subject.author, which in CycloneDX 2.0 names who created the subject",
         lambda a: a["subject"].__setitem__("author", "Example Org"), "who answers is producer.name"),
        ("a subject type not in the vocabulary", lambda a: a["subject"].__setitem__("type", "prodcut"),
         "subject.type 'prodcut' is not one of"),
        ("an unknown lifecycle stage", lambda a: a.__setitem__("lifecycleStage", "deployed"), "lifecycleStage 'deployed'"),
        ("an identifier of no known scheme", lambda a: a["subject"].__setitem__("identifier", "https://example.org/idp"),
         "is not a package URL"),
        ("an interface that is not an object", lambda a: a.__setitem__("interfaces", ["x"]), "must be an object")):
    refuses(label, SCAN, edit(ANSWERS, mutate), needle)
refuses("answers that are not an object", SCAN, [], "the answers file is not a JSON object")
for label, ts in (("25:61:61", "2026-02-30T25:61:61Z"), ("30 February", "2026-02-30T10:00:00Z"),
                  ("a date alone", "2026-12-12")):
    refuses("a producer timestamp that names no instant (%s)" % label, SCAN,
            edit(ANSWERS, lambda a: a["producer"].__setitem__("timestamp", ts)), "producer.timestamp is required")
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a["producer"].__setitem__("timestamp", "2026-12-12t10:00:00z")),
                            "lower-ts.json")
check("an RFC 3339 timestamp with a lowercase 't' and 'z' is accepted and written as given",
      lambda: (rc == 0 and any(c["timestamp"] == "2026-12-12t10:00:00z" for c in output(out)["citations"]),
               (rc, err[-300:])))
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a["producer"].__setitem__(
    "timestamp", "2016-12-31T23:59:60Z")), "leap-ts.json")
check("a leap second (23:59:60), which RFC 3339 allows, is accepted and written as given",
      lambda: (rc == 0 and any(c["timestamp"] == "2016-12-31T23:59:60Z" for c in output(out)["citations"]),
               (rc, err[-300:])))
refuses("a producer timestamp with second 61", SCAN,
        edit(ANSWERS, lambda a: a["producer"].__setitem__("timestamp", "2016-12-31T23:59:61Z")),
        "producer.timestamp is required")

print("4. Answered values are in the profiles' and the schema's vocabularies, spelt as they are")
for label, mutate, needle in (
        ("interfaceType 'servcie'", lambda a: a["interfaces"][1].__setitem__("interfaceType", "servcie"),
         "'servcie' is not in the vocabulary of interfaceType"),
        ("coverage 'Partial' (the validator compares a vocabulary value exactly)",
         lambda a: a.__setitem__("coverage", "Partial"), "'Partial' is not in the vocabulary of coverage"),
        ("reference context 'sbmo'", lambda a: a["references"][0].__setitem__("context", "sbmo"),
         "context 'sbmo' is not a context the profiles name"),
        ("executionEnvironment 'sofware'",
         lambda a: a["interfaces"][0]["properties"].__setitem__("executionEnvironment", "sofware"),
         "'sofware' is not in the vocabulary of executionEnvironment"),
        ("accessProtocol 'web-pgae'",
         lambda a: a["interfaces"][0]["references"][0].__setitem__("accessProtocol", "web-pgae"),
         "'web-pgae' is not in the vocabulary of accessProtocol"),
        ("a reason for an absent management interface outside its vocabulary ('none')",
         lambda a: a.__setitem__("absent", {"management-interface": "none"}),
         "'none' is not in the vocabulary of absent:management-interface"),
        ("an absence kind no profile names", lambda a: a.__setitem__("absent", {"anything": "x"}),
         "'anything' is not a kind"),
        ("absent sbom, which no profile lets a document declare absent", lambda a: a["absent"].__setitem__(
            "sbom", "not-published"), "'sbom' is not a kind"),
        ("a component type 'aplication'", lambda a: a["subject"].__setitem__("componentType", "aplication"),
         "'aplication' is not in the vocabulary of componentType"),
        ("an external reference type CycloneDX 2.0 does not name",
         lambda a: a["references"][0].__setitem__("type", "bogus-type"),
         "type 'bogus-type' is not in the vocabulary of referenceType")):
    refuses(label, SCAN, edit(ANSWERS, mutate), needle)
elsewhere = T("profiles")
os.makedirs(elsewhere, exist_ok=True)
shutil.copy(BASE, os.path.join(elsewhere, "profile-interface-disclosure.rules.json"))
save({"profileId": "x", "interfaceRules": [{"id": "X1", "attribute": "madeUpAttribute", "level": "MAY"}]},
     os.path.join(elsewhere, "profile-sibling.rules.json"))
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a["interfaces"][0]["properties"].__setitem__(
    "madeUpAttribute", "x")), "madeup.json", os.path.join(elsewhere, "profile-interface-disclosure.rules.json"))
check("an attribute only a file beside the --profile path names is refused: the closed set does not depend on "
      "where the profile lives", lambda: (rc == 2 and "'madeUpAttribute' is not an attribute" in err, err[-300:]))
import scanner_to_profile as S  # noqa: E402
sch = load(os.path.join(ROOT, "tests", "schemas", "cyclonedx-2.0", "cyclonedx-2.0-bundled.schema.json"))["$defs"]
check("the external reference and component types an answer may use are read from the pinned schema",
      lambda: (S.schema_enums() == {
          "referenceType": sch["cyclonedx-common-2.0"]["$defs"]["externalReference"]["properties"]["type"]["enum"],
          "componentType": sch["cyclonedx-component-2.0"]["$defs"]["component"]["properties"]["type"]["enum"]}, None))

# Group attributes: the capability answers of the PQC migration profile (#142).
PQC = os.path.join(M, "profile-pqc-migration.rules.json")
CAP = "capabilityByPurpose:%s:%s"
kem = {CAP % ("key-establishment", "capabilityStatus"): "available",
       CAP % ("key-establishment", "validatedModeAvailability"): "no-validated-mode",
       CAP % ("key-establishment", "roadmapRef"): "https://example.org/roadmap",
       CAP % ("entity-authentication", "capabilityStatus"): "planned",
       CAP % ("entity-authentication", "blockedBy"): load(PQC)["blockedByVocabulary"][0]}
rc, rep, err, out = convert(fscan(), fans(kem), "groups.json", PQC)
rows17 = {x["id"]: x for i in rep["report"]["interfaces"] for x in i["rows"]}
passed = ["pqc-migration#G1.1[key-establishment]", "pqc-migration#G1.4[key-establishment]",
          "pqc-migration#G1.1[entity-authentication]", "pqc-migration#G1.2[entity-authentication]"]
check("a capability answer is accepted, and the validator reads each one from the output",
      lambda: (rc == 1 and all(rows17[x]["ok"] and rows17[x]["state"] == "value" for x in passed),
               (rc, err[-300:], sorted(rows17))))
check("each is written on the new element as answered, and none is counted as a fact from the scan",
      lambda: (all(facts(out, "svc").get(k) == v for k, v in kem.items())
               and not [k for k in rep["converter"]["factsFromScan"]["svc"] if k.startswith("capabilityByPurpose")],
               (facts(out, "svc"), rep["converter"]["factsFromScan"])))
refuses("a purpose outside the vocabulary", fscan(), fans({CAP % ("key-exchange", "capabilityStatus"): "available"}),
        "is not an attribute the profiles name")
refuses("a group attribute no profile names", fscan(), fans({CAP % ("key-establishment", "status"): "available"}),
        "is not an attribute the profiles name")
refuses("a status outside the vocabulary", fscan(), fans({CAP % ("key-establishment", "capabilityStatus"): "yes"}),
        "is not in the vocabulary")
refuses("two values for one group attribute", fscan(),
        fans({CAP % ("key-establishment", "capabilityStatus"): ["available", "planned"]}), "has one value")

print("5. Answers must agree with what the scan supplies; comparison ignores case and order")
for label, mutate, needle in (
        ("protocolVersion 1.2 where the scanner found TLS 1.3",
         lambda a: a["interfaces"][0].__setitem__("protocolVersion", "1.2"), "contradicts the scanner's element"),
        ("protocol SSH over the scanner's TLS element",
         lambda a: a["interfaces"][0].__setitem__("protocol", "SSH"), "contradicts the scanner's element"),
        ("keyExchange none where the scanner related x25519",
         lambda a: a["interfaces"][0].__setitem__("properties", {"keyExchange": "none"}), "contradicts"),
        ("a subject name and version other than the scanner's",
         lambda a: a["subject"].update(name="other.example.com", version="9.9"), "contradicts the scanner's document")):
    refuses(label, NETSCAN, edit(NETANSWERS, mutate), needle)
rc, rep, err, out = convert(NETSCAN, edit(NETANSWERS, lambda a: a["interfaces"][0].update(
    protocol="tls", protocolVersion="1.3", properties={"authentication": "ecdsa-p-256-sha-256"})), "net-same.json")
names = [p["name"] for p in component(output(out), "svc-https").get("properties", [])]
check("restating the scanner's values in another case is accepted and adds nothing",
      lambda: (rc == 1 and names.count("pkic:profile:protocol") == 1 and "pkic:profile:authentication" not in names,
               (rc, names, err[-300:])))
s = load(NETSCAN)
next(c for c in s["components"] if c["bom-ref"] == "crypto:protocol:443")["properties"] = [
    {"name": "pkic:profile:disclosure:implementingLibrary", "value": "unknown"}]
rc, rep, err, out = convert(s, edit(NETANSWERS, lambda a: a["interfaces"][0].__setitem__(
    "properties", {"implementingLibrary": "pkg:generic/openssl@3.0"})), "net-unknown-filled.json")
names = [p["name"] for p in component(output(out), "svc-https").get("properties", [])]
check("a fact the scanner's element declares unknown is filled by the answer: no contradiction, the value is cited "
      "to the producer, the marker is not carried, and the fact is the producer's, not the scan's",
      lambda: (rc in (0, 1) and facts(out, "svc-https").get("implementingLibrary") == "pkg:generic/openssl@3.0"
               and cited(output(out), "svc-https", True).get("pkg:generic/openssl@3.0") == PRODUCER
               and "pkic:profile:disclosure:implementingLibrary" not in names
               and "implementingLibrary" not in rep["converter"]["factsFromScan"]["svc-https"]
               and "implementingLibrary, which the scanner's element 'TLS on port 443' declares unknown, is the "
                   "producer's answer" in err, (rc, names, err[-400:])))
refuses("a lifecycle stage other than the one the scanner's phase gives", CDXGEN,
        edit(CDXGEN_ANSWERS, lambda a: a.__setitem__("lifecycleStage", "observed")),
        "contradicts the scanner's document, whose lifecycle phase 'pre-build'")
s = load(SCAN)
s["metadata"]["component"] = {"type": "application", "bom-ref": "subject", "name": "Example IdP", "version": "4.1.0",
                              "supplier": {"name": "Real Supplier Inc"}, "cpe": "cpe:2.3:a:example:idp:4.1.0:*:*:*:*:*:*:*"}
scan_sup = save(s, T("scan-supplier.json"))
refuses("a supplier other than the scanner's", scan_sup, ANSWERS, "subject.supplier 'Example IdP project' contradicts")
refuses("a subject version other than the scanner's", scan_sup,
        edit(ANSWERS, lambda a: a["subject"].update(version="9.9.9", supplier="Real Supplier Inc")),
        "subject.version '9.9.9' contradicts")
refuses("an answered CPE other than the scanner's", scan_sup, edit(ANSWERS, lambda a: a["subject"].update(
    identifier="cpe:2.3:a:example:idp:9.9:*:*:*:*:*:*:*", supplier="Real Supplier Inc")), "contradicts the scanner's")
rc, rep, err, out = convert(scan_sup, edit(ANSWERS, lambda a: a["subject"].update(
    supplier="real supplier inc", identifier="cpe:2.3:A:EXAMPLE:IDP:4.1.0:*:*:*:*:*:*:*")), "supplier-same.json")
check("the same supplier and CPE in another case are accepted, and the scanner's are kept",
      lambda: (rc in (0, 1) and V.authorship(output(out), subject(out))["supplier"] == "Real Supplier Inc"
               and [v for s_, v in V.identities(subject(out)) if s_ == "cpe"] ==
               ["cpe:2.3:a:example:idp:4.1.0:*:*:*:*:*:*:*"], (rc, err[-300:])))
refuses("a scannerElement that is not a protocol element (SHA1)", SCAN,
        edit(ANSWERS, lambda a: a["interfaces"][1].__setitem__("scannerElement", "SHA1")), "is not a protocol element")
refuses("a protocol element in uses", SCAN, edit(ANSWERS, lambda a: a["interfaces"][1]["uses"].append("TLS")),
        "uses names the protocol element 'TLS'")
refuses("an interface bom-ref a scanner element has", SCAN,
        edit(ANSWERS, lambda a: a["interfaces"][0].__setitem__("bom-ref", "4e1f6f0a-0002")),
        "already uses or refers to this bom-ref")
s = load(SCAN20)
s["externalReferences"] = [{"type": "vulnerability-assertion", "url": "https://example.org/vex.json",
                            "properties": [{"name": "pkic:profile:context", "value": "vulnerability-statements"}]}]
refuses("a reference declared absent that the scanner's document gives", s, ANSWERS,
        "absent.vulnerability-statements contradicts the scanner's document")
rc, rep, err, _ = convert(SCAN, edit(ANSWERS, lambda a: a["interfaces"][1]["properties"].update(
    keyExchange="ecdh", authentication=["ed25519", "RSASSA-PSS"])), "ecdh.json")
check("keyExchange 'ecdh' and the linked signatures in another order are accepted", lambda: (rc == 0, err[-300:]))
refuses("keyExchange none with the algorithm ECDH linked", SCAN,
        edit(ANSWERS, lambda a: a["interfaces"][1]["properties"].__setitem__("keyExchange", "none")),
        "contradicts the assets it is linked to, which gives 'ECDH'")
refuses("an interface lifecycleStage other than the document's (the message names the document's phase)", SCAN,
        edit(ANSWERS, lambda a: a["interfaces"][0]["properties"].__setitem__("lifecycleStage", "configured")),
        "lifecycleStage 'configured' contradicts the document's lifecycle phase 'build', which gives 'implemented'")
for key, value in (("keyWrapping", "none"), ("keyTypes", "RSA"), ("keyStoreFormats", "pkcs12"),
                   ("executionEnvironment", "software"), ("moduleValidationScheme", "none"),
                   ("keyExchangeSupported", "ffdhe2048"), ("authenticationSupported", ["rsa_pss_rsae_sha256"])):
    refuses("%s %s where the scanner's element gives another" % (key, value), fpath, fans({key: value}), "contradicts")
rc, rep, err, out = convert(fpath, fans({"keyWrapping": "aes-kw", "executionEnvironment": "hsm",
                                         "keyExchangeSupported": ["SECP256R1", "X25519"]}), "fact-same.json")
names = [p["name"] for p in component(output(out), "svc").get("properties", [])]
check("the scanner's own values (another case and order) are accepted and add nothing",
      lambda: (rc in (0, 1) and "pkic:profile:keyWrapping" not in names
               and names.count("pkic:profile:keyExchangeSupported") == 2, (rc, names, err[-300:])))
refuses("an algorithm in uses that changes a fact read from the scanner's element (execution environment)", fpath,
        fans(uses=["ChaCha20-Poly1305"]), "change executionEnvironment")

print("6. Selectors are resolved against the scanner's document first")
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a["interfaces"].append(
    {"bom-ref": "int-replication", "scannerElement": "TLS", "name": "Replication", "interfaceType": "peer"})), "twice.json")
deps = dependencies(output(out))
check("a later answer can name the TLS element an earlier one declared an interface over",
      lambda: (rc in (0, 1) and deps.get("int-cluster") == deps.get("int-replication") == ["4e1f6f0a-0001"], deps))
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a["interfaces"].reverse()), "reversed.json")
check("answers in reverse order give the same facts",
      lambda: (rc == 0 and all(facts(out, r) == facts(T("out.json"), r) for r in ("int-cluster", "svc-tokens")), err))
s = load(SCAN)
s["components"].append(dict(s["components"][1], **{"bom-ref": "4e1f6f0a-0099"}))
refuses("a name that matches two elements", s, ANSWERS, "matches 2 elements")
s = load(SCAN)
s["components"][2]["bom-ref"] = s["components"][1]["bom-ref"]
refuses("a scanner document that gives one bom-ref to two elements", s, ANSWERS, "to more than one")
s = load(SCAN)
for c in s["components"]:
    c.pop("bom-ref", None)
s["dependencies"] = []
refuses("an answer that links to a scanner element with no bom-ref", s, ANSWERS, "has no bom-ref, so nothing can refer")
s = fscan()
s["dependencies"].append({"ref": "svc", "dependsOn": ["aes"]})
refuses("a new bom-ref that a scanner dependency entry already names", s, fans(), "already uses or refers to this bom-ref")

print("7. I9 from the scanner only where the scanner links a library")
rc, rep, err, out = convert(SCAN20, ANSWERS, "from-2.0.json")
check("an answered library that agrees with the scanner's is accepted, and the report says so",
      lambda: (rc == 0 and "int-cluster: implementingLibrary agrees with the scanner's element 'TLS'" in err, err[-300:]))
rc, rep, err, out = convert(SCAN20, edit(ANSWERS, lambda a: a["interfaces"][0]["properties"].pop(
    "implementingLibrary")), "nolib.json")
check("unanswered, it is the package URL of the library the scanner says provides the TLS element, cited to the scan",
      lambda: (facts(out, "int-cluster")["implementingLibrary"] == "pkg:generic/openjdk@21"
               and cited(output(out), "int-cluster").get("pkg:generic/openjdk@21") == SCANNER
               and row(rep, "int-cluster", "I9")["ok"], facts(out, "int-cluster")))
other_lib = edit(ANSWERS, lambda a: a["interfaces"][0]["properties"].__setitem__("implementingLibrary",
                                                                                  "pkg:generic/openssl@3"))
refuses("a library other than the scanner's", SCAN20, other_lib, "contradicts the scanner's element")
rc, rep, err, out = convert(SCAN, other_lib, "nolib16.json")
check("where the scanner links no library, the answered one is written and cited to the producer",
      lambda: (rc == 0 and cited(output(out), "int-cluster", True).get("pkg:generic/openssl@3") == PRODUCER, err[-300:]))

print("8. Facts from the scan: only values cited to the scan; 'scan + producer' when the answers add")
rc, rep, err, out = convert(SCAN, ANSWERS, "facts-from-scan.json")
check("the JSON report lists, per interface, the facts the validator reads from the scan",
      lambda: (rep["converter"]["factsFromScan"] == {"int-cluster": {"protocol": "scan"}, "svc-tokens": {},
                                                     "mgmt-admin": {}} and rep["converter"]["noScanFacts"] is False,
               rep.get("converter")))
rc, rep, err, out = convert(fpath, fans(uses=["AES-128-GCM"]), "fact-add.json")
check("an algorithm in uses that adds to a scan fact (encryption) is accepted; the fact is 'scan + producer', "
      "never 'from the scan'",
      lambda: (rc in (0, 1) and sorted(facts(out, "svc")["encryption"]) == ["AES-128-GCM", "AES-256-GCM"]
               and rep["converter"]["factsFromScan"]["svc"]["encryption"] == "scan + producer"
               and rep["converter"]["factsFromScan"]["svc"]["protocol"] == "scan", rep.get("converter")))
rc, so, err, out = convert(fpath, fans(uses=["AES-128-GCM"]), "fact-add-text.json", text=True)
check("the text report says so on the line after the verdict",
      lambda: ("encryption (scan + producer)" in so.split("VERDICT")[1].splitlines()[1], so[-400:]))
empty = save({"bomFormat": "CycloneDX", "specVersion": "1.7", "version": 1}, T("empty.json"))
rc, rep, err, out = convert(empty, CDXGEN_ANSWERS, "empty-entry.json", ENTRY)
check("the same answers conform to the entry profile on an empty CBOM; the JSON report says noScanFacts",
      lambda: (rc == 0 and rep["converter"]["noScanFacts"] is True
               and rep["converter"]["factsFromScan"] == {"ssh-server": {}, "ssh-client": {}}, rep.get("converter")))
rc, so, err, out = convert(empty, CDXGEN_ANSWERS, "empty-entry-text.json", ENTRY, text=True)
lines = so.splitlines()
at = next((i for i, x in enumerate(lines) if x.startswith("VERDICT")), -2)
check("the text report says it on the line after the verdict; the exit code stays the validator's; the document "
      "carries no converter property",
      lambda: (rc == 0 and "from the scan: nothing; every interface fact is the producer's answer" in lines[at + 1]
               and not output(out).get("properties"), so[-400:]))
rc, rep, err, out = convert(CDXGEN, edit(CDXGEN_ANSWERS, lambda a: a["interfaces"][0].__setitem__(
    "uses", [x["name"] for x in load(CDXGEN)["components"] if x.get("cryptoProperties")][:1])), "cdxgen-uses.json")
check("an algorithm the producer links in uses is the producer's fact: on cdxgen's scan no interface takes one",
      lambda: (rep["converter"]["noScanFacts"] is True, rep.get("converter")))

print("9. A fact nobody supplied is recorded as unknown; unanswered subject facts fail by name")
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: (a["interfaces"][0].pop("protocolVersion"), a["interfaces"][0][
    "properties"].pop("implementingLibrary"))), "gaps.json")
check("fails exactly I2 and I9, and reports them and the SHOULD fact I11 as unknown",
      lambda: (rc == 1 and failed(rep) == ["int-cluster/interface-disclosure#I2", "int-cluster/interface-disclosure#I9"]
               and [row(rep, "int-cluster", x)["state"] for x in ("I2", "I9", "I11")] == ["unknown"] * 3, failed(rep)))
marks = sorted(p["name"] for p in component(output(out), "int-cluster")["properties"]
               if p["name"].startswith("pkic:profile:disclosure:"))
may = [x["state"] for x in rep["report"]["interfaces"][0]["rows"] if x["level"] == "MAY" and x["state"] != "n/a"]
check("writes a disclosure marker for each on the new element, and leaves MAY facts undeclared",
      lambda: (marks == ["pkic:profile:disclosure:defaultState", "pkic:profile:disclosure:implementingLibrary",
                         "pkic:profile:disclosure:protocolVersion"] and may and "unknown" not in may, (marks, may)))
rc, rep, err, _ = convert(SCAN, edit(ANSWERS, lambda a: [a.pop(k) for k in ("coverage", "lifecycleStage")] and [
    a["subject"].pop(k) for k in ("type", "identifier")]), "subject.json")
check("no subject type, identifier, coverage or stage: P3 to P6 fail, stderr names each, coverage is unknown",
      lambda: (rc == 1 and all("interface-disclosure#P%d" % n in failed(rep) for n in (3, 4, 5, 6))
               and all("P%d will fail" % n in err for n in (3, 4, 5, 6))
               and "declared unknown" in row(rep, None, "P4")["detail"], (failed(rep), err[-400:])))
rc, rep, err, _ = convert(SCAN, edit(ANSWERS, lambda a: a.__setitem__("interfaces", a["interfaces"][:2])), "nomgmt.json")
check("no management interface and no reason: P2 fails, and stderr says so",
      lambda: ("P2 will fail" in err and "interface-disclosure#P2" in failed(rep), err[-300:]))
rc, rep, err, out = convert(SCAN, edit(ANSWERS, lambda a: a.pop("references")), "norefs-r.json")
check("without the SBOM reference R1 fails, by name", lambda: (failed(rep) == ["interface-disclosure#R1"], failed(rep)))
refuses("where the scanner names no subject, an answer without its name", SCAN,
        edit(ANSWERS, lambda a: a["subject"].pop("name")), "names no subject")

# A scanner element that declares its own interface type unknown (#139).
MARK = {"name": "pkic:profile:disclosure:interfaceType", "value": "unknown"}


def marked(extra=()):
    s = fscan()
    next(c for c in s["components"] if c["bom-ref"] == "tls")["properties"] = list(extra) + [MARK]
    return s


keep = {"name": "example:note", "value": "kept"}
rc0, rep0, _, _ = convert(fscan(), fans(), "unmarked.json")
rc, rep, err, out = convert(marked([keep]), fans(), "marked.json")
check("once answered, it is one interface with the producer's type, and the verdict is that of the same scan unmarked",
      lambda: ([i["interfaceId"] for i in rep["report"]["interfaces"]] == ["svc"] and row(rep, "svc", "I7")["ok"]
               and (rc, failed(rep)) == (rc0, failed(rep0)), (rc, failed(rep), err[-300:])))
check("the marker is removed from the scanner's element and not carried; its other properties stay; a note says so",
      lambda: (component(output(out), "tls")["properties"] == [keep]
               and MARK not in component(output(out), "svc")["properties"]
               and any("the marker is removed" in n for n in rep["converter"]["notes"]),
               (component(output(out), "tls").get("properties"), rep["converter"]["notes"])))
rc, rep, err, out = convert(marked(), dict(fans(), interfaces=[]), "marked-unanswered.json")
check("left unanswered, it stays in the report as an interface of unknown type: P1 passes and I7 fails",
      lambda: (rc == 1 and row(rep, None, "P1")["ok"] and row(rep, "tls", "I7")["state"] == "unknown"
               and MARK in component(output(out), "tls")["properties"], (rc, failed(rep), err[-300:])))

print("10. The subject and the parties: the producer and party:scanner")
rc, rep, err, out = convert(SCAN20, edit(ANSWERS, lambda a: a["producer"].__setitem__(
    "timestamp", "2026-12-13T08:00:00Z")), "subject20.json")
doc, subj = output(out), subject(out)
producer = [p for p in subj.get("parties", []) if p.get("bom-ref") == PRODUCER]
check("the producer is a party of its own with the role asserter; no party is given the role author",
      lambda: (len(producer) == 1 and producer[0]["roles"] == [{"role": "asserter"}]
               and not [p for p in subj["parties"] if "author" in [r.get("role") for r in p["roles"]]], subj))
added = ["/inventories/0/subject/version", "/metadata/lifecycles/0", "/externalReferences/0"] + \
    ["/inventories/0/subject/properties/%d/value" % i for i, p in enumerate(subj.get("properties", []))
     if not p["name"].startswith("pkic:profile:disclosure:")] + \
    ["/inventories/0/subject/identifiers/%d" % i for i, x in enumerate(subj.get("identifiers", []))
     if x["party"] == PRODUCER] + \
    ["/inventories/0/subject/parties/%d" % i for i, p in enumerate(subj["parties"]) if p["bom-ref"] ==
     "party:subject-supplier"]
check("each value the answers add to the subject and the document (%d) is cited to the producer, with the answers' "
      "time" % len(added),
      lambda: (len(added) == 8 and all([(c["attributedTo"], c["timestamp"]) for c in citation_of(doc, p)] ==
                                       [(PRODUCER, "2026-12-13T08:00:00Z")] for p in added), added))
writers = {c["attributedTo"] for c in doc.get("citations", [])}
check("a 2.0 subject's own system party (party:scan-system) is not guessed as the writer: values from the scan are "
      "cited to party:scanner, a system with no label, since metadata.tools names none",
      lambda: (writers == {PRODUCER, SCANNER} and [p for p in subj["parties"] if p["bom-ref"] == SCANNER] ==
               [{"bom-ref": SCANNER, "roles": [{"role": "asserter"}], "system": {}}]
               and "a system the document does not name" in err, (writers, err[-300:])))
doc = output(T("net-base.json"))
el = component(doc, "svc-https")
at = "/inventories/0/components/%d" % doc["inventories"][0]["components"].index(el)
uncited = [p["name"] for i, p in enumerate(el["properties"]) if not citation_of(doc, "%s/properties/%d/value" % (at, i))
           and not p["name"].startswith("pkic:profile:disclosure:")]
check("every value of a new element is cited, to the scan or to the producer; only 'unknown' markers are not",
      lambda: (not uncited and citation_of(doc, at + "/name")[0]["attributedTo"] == PRODUCER, uncited))
s = load(SCAN)
s["metadata"].update(tools={"components": [{"type": "application", "name": "cbomkit", "version": "2.0"}]},
                     authors=[{"name": "Alice Analyst"}], supplier={"name": "ACME Corp"})
rc, rep, err, out = convert(s, edit(ANSWERS, lambda a: a["subject"].pop("supplier")), "tools.json")
check("a 1.x document with authors and tools: party:scanner is labelled from the first tool, not named after a "
      "person; metadata.supplier stays",
      lambda: ([p["system"] for p in subject(out)["parties"] if p["bom-ref"] == SCANNER] == [{"label": "cbomkit 2.0"}]
               and output(out)["metadata"]["supplier"] == {"name": "ACME Corp"}
               and "labelled 'cbomkit 2.0' from metadata.tools" in err, (rc, err[-300:])))
s = load(SCAN20)
s["inventories"][0]["subject"]["parties"][0]["bom-ref"] = SCANNER
s["inventories"][0]["components"][0]["identifiers"][0]["party"] = SCANNER
refuses("a scanner document that already uses the bom-ref party:scanner", s, ANSWERS, "'party:scanner' is already used")
s = load(NETSCAN)
del s["metadata"]["timestamp"]
rc, rep, err, out = convert(s, NETANSWERS, "net-nots-out.json")
took = [c for c in output(out).get("citations", []) if c["attributedTo"] == SCANNER]
check("without a scanner timestamp the values from the scan are cited with the answers' time, and the note says so",
      lambda: (took and all(c["timestamp"] == "2026-12-12T10:00:00Z" and "has no timestamp" in c["note"] for c in took),
               took))

print("11. What real scanners supply, and what the answers supply")
r = subprocess.run([PY, VALIDATOR, CBOMKIT, BASE, "--json"], capture_output=True, text=True)
rc, rep, err, out = convert(CBOMKIT, CBOMKIT_ANSWERS, "cbomkit.json")
f = facts(out, "svc-oidc")
check("CBOMkit alone fails P1 to P6; with the answers, the cluster interface takes one fact from the scan, its "
      "protocol (TLS), and its version and key exchange are unknown",
      lambda: ([x for x in failed(json.loads(r.stdout)) if "#P" in x] == want
               and set(cited(output(out), "int-cache")) == {"TLS"}
               and [row(rep, "int-cache", x)["state"] for x in ("I2", "I3")] == ["unknown"] * 2, failed(rep)))
check("the token endpoint's ECDH and EdDSA come from the tester's links to CBOMkit's algorithms, not from the scan",
      lambda: (f.get("keyExchange") == "ECDH" and f.get("authentication") == "EdDSA"
               and not cited(output(out), "svc-oidc"), f))
rc, rep, err, out = convert(CBOMKIT, edit(CBOMKIT_ANSWERS, lambda a: a["interfaces"][1].pop("uses")), "nouses.json")
check("without the tester's links the same facts are unknown",
      lambda: ([(row(rep, "svc-oidc", x) or {}).get("state") for x in ("I3", "I5")] == ["unknown"] * 2, None))
r = subprocess.run([PY, VALIDATOR, CDXGEN, BASE, "--json"], capture_output=True, text=True)
rc, rep, err, out = convert(CDXGEN, CDXGEN_ANSWERS, "cdxgen-entry.json", ENTRY)
check("cdxgen alone fails P1 to P5 (it writes a phase); with a tester's answers it conforms to the entry profile",
      lambda: ([x["id"] for x in json.loads(r.stdout)["report"]["product"] if not x["ok"]] == want[:5]
               and rc == 0 and rep["verdict"] == "conforms", (rc, failed(rep), err[-300:])))
rc, rep, err, out = convert(CDXGEN, CDXGEN_ANSWERS, "cdxgen-base.json")
check("cdxgen found no algorithm an interface uses: I3 to I5 and I9 are unknown; the answered stage agrees with "
      "its phase pre-build, which is kept",
      lambda: (sorted({row(rep, i, x)["state"] for i in ("ssh-server", "ssh-client") for x in ("I3", "I4", "I5", "I9")})
               == ["unknown"] and [x["phase"] for x in output(out)["metadata"]["lifecycles"]] == ["pre-build"]
               and row(rep, None, "P6")["ok"], failed(rep)))
s = load(CDXGEN)
s["metadata"]["lifecycles"] = [{"phase": "pre-build"}, {"phase": "operations"}]
rc, rep, err, out = convert(s, CDXGEN_ANSWERS, "two-phases-out.json")
check("two scanner phases: an answered stage that is one of them is accepted, the phases are kept, and P6 fails",
      lambda: (rc == 1 and len(output(out)["metadata"]["lifecycles"]) == 2 and "interface-disclosure#P6" in failed(rep),
               failed(rep)))
rc, rep, err, _ = convert(NETSCAN, NETANSWERS, "net-entry.json", ENTRY)
check("the WG's network scan with the operator's answers conforms to the entry profile",
      lambda: (rc == 0 and rep["verdict"] == "conforms", (rc, failed(rep), err[-300:])))
rc, rep, err, out = convert(NETSCAN, NETANSWERS, "net-base.json")
check("and fails only I9 against the baseline, reported as unknown",
      lambda: (failed(rep) == ["mgmt-health/interface-disclosure#I9", "svc-https/interface-disclosure#I9"]
               and [row(rep, i, "I9")["state"] for i in ("svc-https", "mgmt-health")] == ["unknown"] * 2, failed(rep)))

print("12. The output is deterministic")
runs = []
for i, (seed, tz) in enumerate((("0", "UTC"), ("1", "Asia/Tokyo"), ("12345", "America/Los_Angeles"))):
    subprocess.run([PY, CONVERTER, SCAN, ANSWERS, T("det%d.json" % i)], capture_output=True,
                   env=dict(os.environ, PYTHONHASHSEED=seed, TZ=tz))
    runs.append(open(T("det%d.json" % i), "rb").read() if os.path.exists(T("det%d.json" % i)) else None)
check("the same inputs give the same bytes, in processes with other hash seeds and time zones",
      lambda: (runs[0] and len(set(runs)) == 1, [len(r or b"") for r in runs]))
rc, _, _, out = convert(SCAN, edit(ANSWERS, lambda a: a.__setitem__("coverage", "partial")), "det3.json")
check("other answers give another serialNumber", lambda: (output(out)["serialNumber"] != output(T("det0.json"))[
    "serialNumber"], None))

print("13. The output is valid CycloneDX 2.0; without jsonschema the verdict says it was not checked")
outs = [T(n) for n in ("out.json", "from-2.0.json", "cbomkit.json", "cdxgen-base.json", "net-base.json",
                       "net-rsa-out.json", "nolib.json", "twice.json", "supplier-same.json", "tools.json",
                       "leap-ts.json", "net-unknown-filled.json")]
s20 = load(SCAN20)
next(c for c in s20["inventories"][0]["components"] if c.get("bom-ref") == "4e1f6f0a-0006").pop("name")
rc, rep, err, out = convert(s20, ANSWERS, "noname.json")
if SCHEMA:
    r = subprocess.run([PY, os.path.join(ROOT, "tests", "check-cyclonedx.py")] + outs, capture_output=True, text=True)
    last = (r.stdout.strip().splitlines() or [""])[-1]
    check("the converted documents (%s)" % last, lambda: (r.returncode == 0 and " 0 skipped" in last, r.stdout[-600:]))
    check("a scanner element the schema rejects (no name) is refused with the place named, and nothing is written",
          lambda: (rc == 2 and "is not valid CycloneDX 2.0" in err and not os.path.exists(out), err[-300:]))
    rc, so, err, out = convert(SCAN, ANSWERS, "checked-text.json", text=True)
    check("with jsonschema the verdict line carries no caveat and the JSON report says schemaChecked",
          lambda: ("VERDICT : CONFORMS  [" in so and convert(SCAN, ANSWERS, "c.json")[1]["converter"]["schemaChecked"]
                   is True, so[-300:]))
else:
    skip("the %d converted documents are valid CycloneDX 2.0" % len(outs), "needs jsonschema 4.18+ with referencing")
code = ("import sys; sys.modules['jsonschema'] = None; sys.path.insert(0, %r); import scanner_to_profile as S\n"
        "sys.exit(S.main(['x', %r, %r, %r]))" % (M, SCAN, ANSWERS, T("noschema.json")))
r = subprocess.run([PY, "-c", code], capture_output=True, text=True)
check("without jsonschema: exit 0, the verdict line reads 'VERDICT : CONFORMS (schema not checked)', and stderr says "
      "neither document was checked",
      lambda: (r.returncode == 0 and "\nVERDICT : CONFORMS (schema not checked)" in r.stdout
               and "neither the scanner's document nor the output was checked" in r.stderr, r.stdout[-300:]))

print("14. Malformed input")
for label, mutate, needle in (
        ("metadata null", lambda s: s.__setitem__("metadata", None), "metadata must be an object"),
        ("components null", lambda s: s.__setitem__("components", None), "components must be a list of objects"),
        ("components a string", lambda s: s.__setitem__("components", "x"), "components must be a list of objects"),
        ("cryptoProperties null", lambda s: s["components"].append(
            {"type": "cryptographic-asset", "bom-ref": "x", "name": "X", "cryptoProperties": None}),
         "components[8].cryptoProperties must be an object"),
        ("a cryptoRefArray that is a string", lambda s: s["components"][1]["cryptoProperties"]["protocolProperties"]
         .__setitem__("cryptoRefArray", "ecdh"), "cryptoRefArray must be a list of strings"),
        ("a cryptoRefArray with a number", lambda s: s["components"][1]["cryptoProperties"]["protocolProperties"]
         .__setitem__("cryptoRefArray", ["ecdh", 5]), "cryptoRefArray must be a list of strings"),
        ("an algorithmRef that is a list", lambda s: s["components"][7]["cryptoProperties"][
            "relatedCryptoMaterialProperties"].__setitem__("algorithmRef", ["ecdh"]), "algorithmRef must be a string"),
        ("dependencies an object", lambda s: s.__setitem__("dependencies", {"ref": "lib"}),
         "dependencies must be a list of objects"),
        ("a dependency that is not an object", lambda s: s["dependencies"].append("tls"),
         "dependencies must be a list of objects"),
        ("provides a string", lambda s: s["dependencies"][0].__setitem__("provides", "tls"),
         "dependencies[0].provides must be a list of strings")):
    s = fscan()
    mutate(s)
    refuses("a 1.x document with %s (the message names the place)" % label, s, fans(), needle)
for label, mutate, needle in (
        ("inventories an object", lambda s: s.__setitem__("inventories", {}), "inventories must be a list of objects"),
        ("components a string", lambda s: s["inventories"][0].__setitem__("components", "x"),
         "inventories[0].components must be a list of objects"),
        ("relatedCryptographicAssets a string",
         lambda s: s["inventories"][0]["components"][0]["components"][0]["cryptoProperties"].__setitem__(
             "protocolProperties", {"relatedCryptographicAssets": "x"}),
         "relatedCryptographicAssets must be a list of objects"),
        ("dependsOn a string", lambda s: s.__setitem__("dependencies", [{"ref": "a", "dependsOn": "b"}]),
         "dependencies[0].dependsOn must be a list of strings")):
    s = load(SCAN20)
    mutate(s)
    refuses("a 2.0 document with %s" % label, s, ANSWERS, needle)
stale = T("stale.json")
with open(stale, "w") as fh:
    fh.write('{"stale": 1}')
r = subprocess.run([PY, CONVERTER, NETSCAN, save(edit(NETANSWERS, lambda a: a["interfaces"][0].__setitem__(
    "protocolVersion", "1.2")), T("a-stale.json")), stale], capture_output=True, text=True)
check("on a refusal an existing output file is left untouched, and no partial file is left",
      lambda: (r.returncode == 2 and open(stale).read() == '{"stale": 1}' and not os.path.exists(stale + ".partial"),
               r.stderr[-300:]))
r = subprocess.run([PY, CONVERTER, NETSCAN, NETANSWERS, stale], capture_output=True, text=True)
check("on success it is replaced, and no partial file is left",
      lambda: (r.returncode in (0, 1) and load(stale).get("specVersion") == "2.0"
               and not os.path.exists(stale + ".partial"), r.stderr[-300:]))
with open(T("dup-scan.json"), "w") as fh:
    fh.write(json.dumps(fscan())[:-1] + ', "version": 2}')
refuses("a scanner document that repeats a key in one object", T("dup-scan.json"), fans(), "appears twice")
with open(T("a-dup.json"), "w") as fh:
    fh.write(json.dumps(fans())[:-1] + ', "coverage": "partial"}')
refuses("answers that repeat a key in one object", fpath, T("a-dup.json"), "appears twice")
for version in ("1.5", "2.9"):
    refuses("a CycloneDX %s document" % version, edit(SCAN, lambda s: s.__setitem__("specVersion", version)), ANSWERS,
            "1.6, 1.7 or 2.0 is required")
with open(os.path.join(M, "examples", "cbom-keycloak-product.cdx.json"), encoding="utf-8") as fh:
    renamed = fh.read().replace('"bom-ref"', '"refId"')
with open(T("refid-scan.json"), "w", encoding="utf-8") as fh:
    fh.write(renamed)
# The words are the converter's own, not jsonschema's, so the refusal does not depend on that package.
refuses("a 2.0 document of the newer draft, with refId in place of bom-ref (#195),", T("refid-scan.json"), ANSWERS,
        "the draft read here is that of 23 October 2026")
rc, _, err, _ = convert(SCAN, ANSWERS, os.path.join("no-such-dir", "out.json"))
check("an output that cannot be written: exit 2", lambda: (rc == 2 and "cannot write output" in err, err[-200:]))

print("15. A hybrid key exchange written as a combiner")
hyb = {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1,
       "serialNumber": "urn:uuid:11111111-2222-3333-4444-666666666666",
       "metadata": {"timestamp": "2026-01-01T00:00:00Z",
                    "component": {"type": "application", "name": "App", "version": "1.0", "bom-ref": "app"}},
       "components": [{"type": "cryptographic-asset", "bom-ref": ref, "name": name, "cryptoProperties": {
           "assetType": "algorithm", "algorithmProperties": {"primitive": prim}}}
           for ref, name, prim in (("mlkem", "ML-KEM-768", "kem"), ("x25519", "X25519", "key-agree"),
                                   ("hybrid", "X25519MLKEM768", "combiner"))],
       "dependencies": [{"ref": "hybrid", "dependsOn": ["mlkem", "x25519"]}]}
a = fans(uses=["X25519MLKEM768"], protocol="TLS", protocolVersion="1.3")
del a["interfaces"][0]["scannerElement"]
rc, rep, err, out = convert(hyb, a, "hybrid-out.json")
said = [n for n in rep["converter"]["notes"] if "is a combiner" in n]
check("I3 passes with the combiner's name, X25519MLKEM768, and the report has no note on the combiner",
      lambda: (row(rep, "svc", "I3")["ok"] and row(rep, "svc", "I3")["state"] == "value"
               and facts(out, "svc")["keyExchange"] == "X25519MLKEM768" and not said, (said, err[-300:])))
hyb["components"].append({"type": "cryptographic-asset", "bom-ref": "outer", "name": "Outer", "cryptoProperties": {
    "assetType": "algorithm", "algorithmProperties": {"primitive": "combiner"}}})
hyb["dependencies"].append({"ref": "outer", "dependsOn": ["hybrid"]})
a["interfaces"][0]["uses"] = ["Outer"]
rc, rep, err, out = convert(hyb, a, "outer-out.json")
said = [n for n in rep["converter"]["notes"] if "'Outer' is a combiner" in n]
check("a combiner that reaches key exchange only through another combiner: I3 is unknown, and the report says so",
      lambda: (said and "depends directly on no key-exchange algorithm" in said[0]
               and row(rep, "svc", "I3")["state"] == "unknown", (said, err[-300:])))

print("16. A defect of the converter")
code = ("import sys; sys.path.insert(0, %r); import scanner_to_profile as S\n"
        "def boom(*a, **k):\n    raise TypeError('boom')\n"
        "S.scan_facts = boom\nsys.exit(S.main(['x', %r, %r, %r, '--json']))" % (M, SCAN, ANSWERS, T("defect.json")))
r = subprocess.run([PY, "-c", code], capture_output=True, text=True)
check("is reported as one (exit 2), not as a fault of the scanner's document; nothing is written%s"
      % (": INTERNAL ERROR, since the document was found valid" if SCHEMA else ""),
      lambda: (r.returncode == 2 and "a defect of the converter" in r.stderr
               and (r.stderr.startswith("INTERNAL ERROR") or not SCHEMA) and not os.path.exists(T("defect.json")),
               r.stderr[-300:]))

print("17. A CBOM a lab page's own code wrote, not a scanner: a TLS 1.3 handshake over X25519MLKEM768")
lab = load(LAB)
rc, rep, err, out = convert(LAB, LAB_ANSWERS, "lab-tls.json")
iface = next((i for i in rep["report"]["interfaces"] if i["interfaceId"] == "int-tls13"), {})
states = [(x, (row(rep, "int-tls13", x) or {}).get("state")) for x in ("I%d" % n for n in range(1, 10))]
check("the interface over the CBOM's TLS element conforms: I1 to I9 pass, each with a value",
      lambda: (iface.get("conforms") is True and states == [(x, "value") for x, _ in states]
               and all(row(rep, "int-tls13", x)["ok"] for x, _ in states), (rc, states, err[-300:])))
prims = {c["bom-ref"]: ((c.get("cryptoProperties") or {}).get("algorithmProperties") or {}).get("primitive")
         for c in lab["components"]}
tls = next(c for c in lab["components"] if c["bom-ref"] == "protocol/tls-1.3")
check("I3 is read through the combiner: keyExchange is X25519MLKEM768, which the CBOM writes as a combiner of "
      "ML-KEM-768 (kem) and x25519 (key-agree) related to the TLS element; it is from the scan, and no note is on it",
      lambda: (prims["algorithm/X25519MLKEM768"] == "combiner"
               and [prims[r] for r in dependencies(lab)["algorithm/X25519MLKEM768"]] == ["kem", "key-agree"]
               and "algorithm/X25519MLKEM768" in [r["ref"] for r in tls["cryptoProperties"]["protocolProperties"][
                   "relatedCryptographicAssets"]]
               and facts(out, "int-tls13").get("keyExchange") == "X25519MLKEM768"
               and rep["converter"]["factsFromScan"]["int-tls13"].get("keyExchange") == "scan"
               and cited(output(out), "int-tls13").get("algorithm/X25519MLKEM768") == SCANNER
               and not [n for n in rep["converter"]["notes"] if "is a combiner" in n],
               (facts(out, "int-tls13"), rep["converter"].get("factsFromScan"))))
named = [c for c in lab["components"] if [e.get("field") for e in (c.get("evidence") or {}).get("identity", [])]
         == ["name"]]
dropped = ["%s: identity evidence for the name is dropped (2.0 has no identity scheme for a name); it gives no "
           "occurrence location" % c["bom-ref"] for c in named]
got = [n for n in rep["converter"]["notes"] if "identity evidence for the name is dropped" in n]
check("the eight algorithms the lab's code called carry identity evidence for the name, by instrumentation and with "
      "no occurrence; each is a note, on stderr and in the --json report, that it is dropped and gives no location",
      lambda: (len(named) == 8 and all(m.get("technique") == "instrumentation" and not c["evidence"].get("occurrences")
                                       for c in named for e in c["evidence"]["identity"] for m in e["methods"])
               and sorted(got) == sorted(dropped) and all("note: " + n in err for n in dropped),
               ([c["bom-ref"] for c in named], got)))
check("no location is invented: none of the eight converted elements has an occurrence",
      lambda: (named and all(component(output(out), c["bom-ref"]) and not (component(output(out), c["bom-ref"]).get(
          "evidence") or {}).get("occurrences") for c in named), [component(output(out), c["bom-ref"]) for c in named]))
r1 = row(rep, None, "R1") or {}
check("the document fails only R1: it points to no SBOM and states no absence, since the lab publishes none",
      lambda: (rc == 1 and rep["verdict"] == "does-not-conform" and failed(rep) == ["interface-disclosure#R1"]
               and (r1.get("attribute"), r1.get("state"), r1.get("detail")) ==
               ("sbom", "undeclared", "no pointer to sbom, and no statement of absence"), (rc, failed(rep), r1)))
refuses("the same answers declaring the SBOM absent ('sbom' is not a kind a document may declare absent)", LAB,
        edit(LAB_ANSWERS, lambda a: a["absent"].__setitem__("sbom", "not-published")),
        "'sbom' is not a kind the profiles let a document declare absent")

print("18. The algorithms a cipher suite links to are what the interface can offer (#188)")
SUITES = os.path.join(FIX, "suite-links-1.6.cdx.json")
OFFERED = {"keyExchangeSupported": ["ML-KEM-768", "X25519"], "authenticationSupported": ["ECDSA-P256-SHA256", "ML-DSA-65"]}
rc, rep, err, out = convert(SUITES, fans(), "suites.json")
f, c = facts(out, "svc"), cited(output(out), "svc")
check("they are recorded as supported, each cited to party:scanner",
      lambda: (all(sorted(f.get(k) or []) == v and all(c.get(x) == SCANNER for x in v) for k, v in OFFERED.items()), (f, c)))
check("and not as in use: key exchange, encryption and authentication stay unknown, and I3, I4 and I5 fail",
      lambda: (all(f.get("disclosure:" + k) == "unknown" for k in ("keyExchange", "encryption", "authentication"))
               and {"svc/interface-disclosure#I%d" % n for n in (3, 4, 5)} <= set(failed(rep)), (f, failed(rep))))
rc, rep, err, out = convert(SUITES, fans(uses=["X25519", "AES-256-GCM", "ECDSA-P256-SHA256"]), "suites-used.json")
f = facts(out, "svc")
check("what the producer answers is in use, beside what is supported",
      lambda: ((f.get("keyExchange"), f.get("encryption"), f.get("authentication")) == ("X25519", "AES-256-GCM", "ECDSA-P256-SHA256")
               and sorted(f["keyExchangeSupported"]) == OFFERED["keyExchangeSupported"], f))
def with_groups(suite, groups):
    scan = load(SUITES)
    scan["components"][0]["cryptoProperties"]["protocolProperties"]["cipherSuites"][suite]["tlsGroups"] = groups
    return facts(convert(scan, fans(), "suites-groups.json")[3], "svc").get("keyExchangeSupported")


for suite, groups, want in ((0, ["X25519MLKEM768"], ["X25519MLKEM768", "X25519"]), (1, ["x25519"], ["x25519", "ML-KEM-768", "X25519"])):
    got = with_groups(suite, groups)
    check("a suite that gives its own TLS groups is not read for its links, and the other suite still is (suite %d)" % suite,
          lambda: (got == want, got))
scan = load(SUITES)
scan["components"][0].setdefault("properties", []).append({"name": "pkic:profile:keyExchangeSupported", "value": "X448"})
f = facts(convert(scan, fans(), "suites-property.json")[3], "svc")
check("a set the element states itself, by property, is left as it is",
      lambda: (f.get("keyExchangeSupported") in ("X448", ["X448"]), f))

shutil.rmtree(TMP, ignore_errors=True)
print(("%d check(s) failed" % bad if bad else "all checks passed") +
      ("; %d SKIPPED (no jsonschema with referencing in this Python)" % skipped if skipped else ""))
sys.exit(1 if bad else 0)
