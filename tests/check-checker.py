#!/usr/bin/env python3
"""Tests for the CBOM checker page. Run: python3 tests/check-checker.py

1. Every rule of the published profiles has guidance, and no guidance names a rule that does not exist.
2. Every example works. For each profile, subject type and stage, a document built only from the
   examples conforms, in CycloneDX 2.0 and 1.7, and leaving one example out makes its rule fail.
3. The page's verdict and failed rules are those of validate_cbom.py for the repository's examples.
4. Every quality check passes a good document and notices the fault it is for.
5. The overview, map and contents can be drawn for every example.
6. Files that are not a usable CBOM give a message, never a traceback.
7. Every file the page loads exists under docs/, which is all that the site publishes, and the page offers
   every published profile.
With jsonschema 4 or later installed, the 2.0 document is also checked against the pinned CycloneDX schema.
"""
import copy
import glob
import json
import os
import re
import sys
import tempfile

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "docs", "checker")
METHOD = os.path.join(ROOT, "docs", "methodology")
sys.path[:0] = [METHOD, HERE]
import cbom_inspect as I  # noqa: E402
import checker_core as C  # noqa: E402
import quality as Q  # noqa: E402
import validate_cbom as V  # noqa: E402

GUIDE = os.path.join(HERE, "guidance.json")
G = json.load(open(GUIDE, encoding="utf-8"))
CATALOGUE = json.load(open(os.path.join(HERE, "profiles.json"), encoding="utf-8"))["profiles"]
PROFILES = [os.path.join(ROOT, p["file"]) for p in CATALOGUE]
PQC = os.path.join(METHOD, "profile-pqc-migration.rules.json")
PURPOSES = json.load(open(PQC, encoding="utf-8"))["cryptographicPurposeVocabulary"]
failures = []


def check(ok, what, detail=""):
    if not ok:
        failures.append(what)
    print("  %s %s%s" % ("ok  " if ok else "FAIL", what, "" if ok else "\n       " + str(detail)[:900]))


def analyse(doc, profile):
    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
        fh.write(doc if isinstance(doc, bytes) else json.dumps(doc).encode())
    try:
        return json.loads(C.analyse_json(fh.name, profile, GUIDE))
    finally:
        os.unlink(fh.name)


def build(profile, subject_type, stage, v2=True, skip=None):
    """A document made of the guidance examples alone, for one profile, subject type and stage, leaving
    out the example of rule 'skip'. It has a service, a storage and, where the profile has rules for
    one, a management interface."""
    rules = C.rule_index(profile)
    context = {"subject": subject_type, "stage": stage}

    def ex(qid, key=""):
        # Two rules can ask for the same property, such as coverage. Leave out both examples.
        if qid == skip or skip and "#P" in qid and C.entry_for(G, qid).get("properties", 0) and \
                set(C.entry_for(G, qid)["properties"]) == set(C.entry_for(G, skip).get("properties", ())):
            return None
        return C.example(C.entry_for(G, qid), v2, key, C.allowed_values(rules[qid][1], profile), context)["json"]

    subject = {"type": "application", "bom-ref": "app", "name": "Example Gateway", "version": "5.1.0", "properties": []}
    if v2:  # the party the examples refer to comes with the identifier; keep it when that is left out
        subject["parties"] = [{"bom-ref": "party:author", "roles": [{"role": "author"}],
                               "organization": {"name": "Example Vendor"}}]
    doc = {"specVersion": "2.0" if v2 else "1.7", "specFormat" if v2 else "bomFormat": "CycloneDX",
           "serialNumber": "urn:uuid:22222222-2222-4222-8222-222222222222", "version": 1,
           "metadata": {}, "externalReferences": []}
    components, service = [], {}
    stated = set()
    local = lambda q: q.split("#")[1]
    for qid, (kind, rule) in rules.items():
        place = C.entry_for(G, qid)["place"]
        body = None if place == "interface-properties" or place == "interface-references" else ex(qid)
        if body is None:
            continue
        if place == "subject":
            properties = body.pop("properties", [])
            subject.update(body)
            subject["properties"] += properties
        elif place == "subject-properties":
            # Two rules of one family can ask for the same property; the stricter one comes later.
            names = {p["name"] for p in body}
            subject["properties"] = [p for p in subject["properties"] if p["name"] not in names] + body
        elif place == "metadata" and not (skip and local(skip) in ("P6", "I8")):
            doc["metadata"].update(body)
        elif place == "document-references":
            if body["properties"][0]["value"] != "cited-document" or "cited" not in stated:
                doc["externalReferences"].append(body)
            if body["properties"][0]["value"] == "cited-document":
                stated.add("cited")
        elif place == "components":
            components.append(body)
        elif place == "interfaces" and local(qid) == "P1" and not service:
            service = body

    guards = [(r.get("requiredWhen") or {}) for _k, r in rules.values()]
    types = ["service", "storage"]
    if any(g.get("attribute") == "interfaceType" and g.get("equals") == "management" for g in guards):
        types.append("management")
    if skip:  # leaving out a statement about a type of interface means leaving out the interface too
        of_type = (rules[skip][1].get("constraint") or {}).get("minInterfacesOfType")
        types = [x for x in types if not of_type or x != of_type["interfaceType"]]
    interfaces = []
    for kind_of in types if service else []:
        element = dict(copy.deepcopy(service), **{"bom-ref": "if-" + kind_of, "name": "Example " + kind_of})
        props = {}
        for qid, (kind, rule) in rules.items():
            place = C.entry_for(G, qid)["place"]
            if kind not in ("interface", "reference") or not place.startswith("interface-"):
                continue
            guard = rule.get("requiredWhen") or {}
            if guard.get("attribute") == "interfaceType" and (
                    "equals" in guard and guard["equals"] != kind_of or guard.get("notEquals") == kind_of):
                continue
            if qid.endswith("disclosure#R5") and kind_of == "storage":
                continue
            body = ex(qid)
            if body is None:
                continue
            if place == "interface-references":
                element.setdefault("externalReferences", []).append(body)
            else:
                for p in body:
                    props.setdefault(p["name"], []).extend([p] if p not in props.get(p["name"], []) else [])
        props[C.P + "interfaceType"] = [{"name": C.P + "interfaceType", "value": kind_of}]
        if kind_of == "storage" and any(local(q) == "I10" and r[1].get("attribute") == "enablementSetting" for q, r in rules.items()):
            props[C.P + "enablementMethod"] = [{"name": C.P + "enablementMethod", "value": "configuration"}]
        props = [p for ps in props.values() for p in ps]
        group = next((q for q, r in rules.items() if r[0] == "group"), None)
        if group and skip != group:
            members = {local(q).split(".")[1]: q for q, r in rules.items() if r[0] == "member"}
            for purpose in PURPOSES:
                # 'key-establishment' is built from the member examples, the others from the group's.
                wanted = [members[m] for m in (("1", "3", "4") if purpose == "key-establishment" else ("3", "5", "6"))
                          if m in members]
                for qid in ([] if purpose == "key-establishment" else [group]) + wanted:
                    props += ex(qid, purpose) or []
            if skip == members["2"]:
                props = [p for p in props if not p["name"].endswith(":blockedBy")]
        element["properties"] = props
        interfaces.append(element)
    if v2:
        doc["inventories"] = [{"bom-ref": "inv", "subject": subject, "components": components + interfaces}]
    else:
        doc["metadata"]["component"], doc["components"], doc["services"] = subject, components, interfaces
    return doc


def sample(skip=None, v2=True):
    return build(V.load_profile(PQC)[0], "product", "implemented", v2, skip)


# A rule that only fails when a cited document is supplied, which the page does not support yet.
NEEDS_CITED = ("system-disclosure#P2",)


def test_guidance():
    print("Guidance")
    rules = {}
    for p in PROFILES:
        rules.update(C.rule_index(V.load_profile(p)[0]))
    check(set(rules) == set(G["rules"]), "every one of the %d rules of the published profiles has guidance, and "
          "nothing else does" % len(rules), set(rules) ^ set(G["rules"]))
    check(all(C.entry_for(G, q).get(k) for q in G["rules"] for k in ("title", "why", "how", "place")),
          "every entry has a title, a reason, instructions and a place")


def test_examples():
    try:
        from jsonschema import Draft202012Validator
        schema = Draft202012Validator(json.load(open(os.path.join(
            ROOT, "tests", "schemas", "cyclonedx-2.0", "cyclonedx-2.0-bundled.schema.json"), encoding="utf-8")))
    except ImportError:
        schema = None
        print("  skip the schema check: jsonschema 4 or later is not installed")
    for path in PROFILES:
        profile = V.load_profile(path)[0]
        print("Examples: %s" % profile["title"])
        dirty, invalid, caught, applied, combos = [], [], set(), set(), 0
        for subject in V.subject_types(profile):
            for stage in profile["scope"]["lifecycleStages"]:
                for v2 in (True, False):
                    combos += 1
                    whole = build(profile, subject, stage, v2)
                    res = analyse(whole, path)
                    # A rule that applies to none of these documents cannot fail, and one whose fact
                    # sits in a cited document is left open.
                    applied |= {r["id"] for r in res["document"] if r["state"] not in ("na", "open")}
                    if res.get("verdict") != "conforms" or res["findings"]:
                        dirty.append((subject, stage, v2, res.get("error") or [(f["id"], f["state"], f["details"][:2])
                                                                             for f in res["findings"]]))
                    if schema and v2:
                        text = json.dumps(whole).replace("REPLACE-WITH-THE-SHA-256-OF-THE-SBOM-FILE", "0" * 64) \
                            .replace("REPLACE-WITH-THE-SHA-256-OF-THE-FILE", "0" * 64)
                        invalid += ["/".join(map(str, e.path)) + " " + e.message[:150]
                                    for e in schema.iter_errors(json.loads(text))][:2]
                    for qid in C.rule_index(profile):
                        if qid.endswith("#I7") and C.rule_index(profile)[qid][1].get("attribute") == "interfaceType":
                            # Without a type the element is not an interface; a wrong value is the test.
                            doc = json.loads(json.dumps(whole).replace('interfaceType", "value": "service"',
                                                                       'interfaceType", "value": "web"'))
                        else:
                            doc = build(profile, subject, stage, v2, qid)
                        out = analyse(doc, path)
                        applied |= {g["id"] for g in out["grid"] if any(c["state"] not in ("na", "open", "waiting")
                                                                       for c in g["cells"])}
                        if qid in {f["id"] for f in out["findings"]} | \
                                {g["id"] for g in out["grid"] if any(c["state"] == "open" for c in g["cells"])}:
                            caught.add(qid)
        check(not dirty, "a document made of the examples alone meets every rule, in %d combinations" % combos, dirty[:3])
        missed = applied - caught - set(NEEDS_CITED)
        check(not missed, "leaving out any one example is reported against its own rule", sorted(missed))
        if schema:
            check(not invalid, "the documents are valid CycloneDX 2.0", invalid[:3])


def test_agreement():
    print("Agreement with validate_cbom.py")
    files = sorted(glob.glob(os.path.join(METHOD, "examples", "*.cdx.json")) +
                   glob.glob(os.path.join(METHOD, "examples", "legacy", "*.cdx.json")) +
                   glob.glob(os.path.join(ROOT, "tests", "fixtures", "*", "*.cdx.json")))
    wrong = []
    for path in files:
        for profile in PROFILES:
            res = C.analyse(path, profile, GUIDE)
            registry = V.Registry()
            bom = registry.add(path)
            verdict, rep = V.validate(bom, V.load_profile(profile)[0], registry)
            rows = rep["product"] + rep["references"] + [r for i in rep["interfaces"] for r in i["rows"]]
            for level in C.LEVELS:
                want = {C.split_id(r["id"])[0] for r in rows if not r["ok"] and r["level"] == level}
                got = {f["id"] for f in res["findings"] if f["level"] == level}
                if want != got or verdict != res["verdict"]:
                    wrong.append((os.path.basename(path), level, want ^ got))
            if sum(n for lv in res["counts"].values() for n in lv.values()) != len(rows):
                wrong.append((os.path.basename(path), "counts"))
    check(files and not wrong, "same verdict and same unmet rules for %d documents and %d profiles"
          % (len(files), len(PROFILES)), wrong[:5])


def test_feedback():
    print("Feedback")
    scan = os.path.join(ROOT, "tests", "fixtures", "scanner", "cbomkit-keycloak-1.6.cdx.json")
    res = C.analyse(scan, PQC, GUIDE)
    ahead = {u["id"] for u in res["upcoming"]}
    check("pqc-migration#I2" in ahead and "pqc-migration#G1" in ahead and "interface-disclosure#R1" in ahead,
          "a scan without interfaces is told which rules will apply later", ahead)
    doc = sample("pqc-migration#I2")
    doc["inventories"][0]["components"][1]["properties"].append(
        {"name": "pkic:profile:keyExchangesupported", "value": "x25519"})
    f = [x for x in analyse(doc, PQC)["findings"] if x["id"] == "pqc-migration#I2"]
    check(f and f[0]["near"] == ["pkic:profile:keyExchangesupported"], "a misspelt property name is pointed out", f)
    doc = sample("pqc-migration#I4")
    up = [u for u in analyse(doc, PQC)["upcoming"]]
    check([u["id"] for u in up] == ["pqc-migration#I5"] and up[0]["reason"] == "waiting",
          "a rule that waits for another answer is listed as such", [u["id"] for u in up])


def inspect(doc):
    with tempfile.NamedTemporaryFile("wb", suffix=".json", delete=False) as fh:
        fh.write(doc if isinstance(doc, bytes) else json.dumps(doc).encode())
    try:
        return json.loads(I.inspect_json(fh.name, ROOT, HERE))
    finally:
        os.unlink(fh.name)


def test_quality():
    print("Quality checks")
    definition = json.load(open(os.path.join(HERE, "quality.json"), encoding="utf-8"))
    states = lambda doc: {c["id"]: c["state"] for c in inspect(doc)["quality"]["checks"]}
    good = sample()
    good["metadata"].update({"timestamp": "2026-12-01T00:00:00Z", "tools": {"components": [{"type": "application", "name": "x"}]}})
    parts = good["inventories"][0]
    parts["components"] += [
        {"type": "cryptographic-asset", "bom-ref": "alg", "name": "AES-256-GCM",
         "cryptoProperties": {"assetType": "algorithm", "algorithmProperties": {"primitive": "ae"}}}]
    good["dependencies"] = [{"ref": "if-service", "dependsOn": ["alg"]}]
    service = next(c for c in parts["components"] if c["bom-ref"] == "if-service")
    service["properties"] = [p for p in service["properties"] if not p["name"].endswith(":enablementMethod")] + \
        [{"name": C.P + "enablementMethod", "value": "already-enabled"}]
    first = states(good)
    check(set(first) == {c["id"] for c in definition["checks"]} and set(first.values()) == {"pass"},
          "a good document passes all %d checks" % len(first), first)

    def broken(change):
        doc = copy.deepcopy(good)
        subject, comps = doc["inventories"][0]["subject"], doc["inventories"][0]["components"]
        svc = next(c for c in comps if c["bom-ref"] == "if-service")
        change(doc, subject, comps, svc)
        return {k for k, v in states(doc).items() if v == "look"}

    def put(element, name, value):
        element["properties"] = [p for p in element["properties"] if p["name"] != C.P + name] + \
            ([{"name": C.P + name, "value": value}] if value else [])

    def drop_interfaces(doc, subject, comps, svc):
        comps[:] = [c for c in comps if c["type"] != "service"]

    faults = {
        "Q1": drop_interfaces,
        "Q2": lambda d, s, c, v: put(s, "coverage", "partial"),
        "Q3": lambda d, s, c, v: put(v, "disclosure:encryption", "unknown"),
        "Q4": lambda d, s, c, v: put(v, "authenticationSupported", None),
        "Q5": lambda d, s, c, v: d.update(dependencies=[]),
        "Q6": lambda d, s, c, v: d["dependencies"][0]["dependsOn"].append("gone"),
        "Q7": lambda d, s, c, v: c.append(dict(c[-1])),
        "Q8": lambda d, s, c, v: c[-1].update(name="AES256-GCM"),
        "Q9": lambda d, s, c, v: next(x for x in c if x["type"] == "library").pop("identifiers"),
        "Q10": lambda d, s, c, v: put(v, "protocl", "TLS"),
        "Q11": lambda d, s, c, v: put(v, "moduleValidationScheme", "none"),
        "Q12": lambda d, s, c, v: put(v, "capabilityByPurpose:key-establishment:capabilityStatus", "planned"),
        "Q13": lambda d, s, c, v: d["metadata"].pop("timestamp"),
        "Q14": lambda d, s, c, v: s.pop("parties"),
        "Q15": lambda d, s, c, v: d["metadata"].pop("tools"),
        "Q16": lambda d, s, c, v: d.pop("serialNumber"),
    }
    wrong = {q: sorted(broken(f)) for q, f in faults.items() if q not in broken(f)}
    check(set(faults) == set(first) and not wrong, "each check notices the fault it is for", wrong)
    names = json.load(open(os.path.join(HERE, "registry-names.json"), encoding="utf-8"))
    registry = Q.Registry(names)
    fine = ["AES-256-GCM", "ML-KEM-768", "x25519", "ECDSA-P-256-SHA-256", "RSA-OAEP", "SHA-256", "HKDF-SHA-256",
            "X25519MLKEM768", "RSA-2048", "Ed25519", "SLH-DSA-SHA2-128s"]
    other = ["AES256-GCM", "SHA1", "RS256", "md5", "X25519", "ml-kem-768"]
    check(not [n for n in fine if registry.check(n)] and all(registry.check(n) for n in other),
          "registry names are recognised, and other spellings are reported",
          [n for n in fine if registry.check(n)] + [n for n in other if not registry.check(n)])


def test_inspect():
    print("Overview, map and contents")
    files = sorted(glob.glob(os.path.join(METHOD, "examples", "**", "*.cdx.json"), recursive=True) +
                   glob.glob(os.path.join(ROOT, "tests", "fixtures", "*", "*.cdx.json")) +
                   glob.glob(os.path.join(ROOT, "drafts", "*", "examples", "*.cdx.json")))
    wrong = []
    for path in files:
        res = json.loads(I.inspect_json(path, ROOT, HERE))
        name = os.path.basename(path)
        if "error" in res or "refused" in res:
            if "facts" not in res or V.ver_tuple(json.load(open(path, encoding="utf-8")).get("specVersion")) >= (1, 6):
                wrong.append((name, res.get("error") or res.get("refused")))
            continue
        bom = json.load(open(path, encoding="utf-8"))
        for p in res["profiles"]:
            if V.validate(bom, V.load_profile(os.path.join(ROOT, p["file"]))[0])[0] != p["verdict"]:
                wrong.append((name, "verdict", p["name"]))
        nodes = {n["id"] for k in ("interfaces", "algorithms", "libraries") for n in res["map"][k]}
        if any(e["from"] not in nodes or e["to"] not in nodes for e in res["map"]["edges"]):
            wrong.append((name, "an edge of the map leads nowhere"))
        steps = [s["reached"] for s in res["depth"]["steps"]]
        if steps != sorted(steps, reverse=True):
            wrong.append((name, "a depth is reached without the one before it"))
        n = len(V.extract_interfaces(bom))
        if n and (len(res["map"]["interfaces"]) != n or len(res["contents"][0]["rows"]) != n):
            wrong.append((name, "an interface is not shown"))
    check(files and not wrong, "%d documents are shown completely, with the validator's verdicts" % len(files), wrong[:5])


def test_inputs():
    print("Unusable files")
    cases = {"empty": b"", "not JSON": b"{", "XML": b"<bom/>", "a list": b"[]", "other JSON": b"{}",
             "SPDX": b'{"spdxVersion":"SPDX-2.3"}', "binary": b"\xff\xfe\x00",
             "components is a string": b'{"bomFormat":"CycloneDX","specVersion":"1.6","components":"x"}',
             "metadata is a list": b'{"bomFormat":"CycloneDX","specVersion":"1.6","metadata":[1]}',
             "properties hold a number": b'{"specFormat":"CycloneDX","specVersion":"2.0","inventories":[{"subject":{"properties":[1]}}]}',
             "nested too deeply": b'{"a":' * 100000}
    for name, raw in cases.items():
        res = analyse(raw, PQC)
        check("error" in res and "error" in inspect(raw), name, res.get("verdict"))
    old = analyse(b'{"bomFormat":"CycloneDX","specVersion":"1.4"}', PQC)
    check(old.get("verdict") == "refused", "CycloneDX 1.4 is refused, not failed", old)


def test_published():
    print("What the site publishes")
    script = open(os.path.join(HERE, "checker.js"), encoding="utf-8").read()
    ours = re.search(r"const FILES = \[(.*?)\]\.map", script, re.S).group(1)
    paths = ["docs/checker/" + f for f in re.findall(r'"([\w-]+\.(?:py|json))"', ours)]
    paths += re.findall(r'"(\w[\w./-]*/[\w.-]+\.(?:py|json))"', script) + [p["file"] for p in CATALOGUE]
    lost = [p for p in paths if not p.startswith("docs/") or not os.path.isfile(os.path.join(ROOT, p))]
    check(len(paths) > 20 and not lost, "the %d files the page loads are published" % len(paths), lost)
    there = {os.path.basename(p) for p in glob.glob(os.path.join(METHOD, "profile-*.rules.json"))}
    offered = {os.path.basename(p["file"]) for p in CATALOGUE}
    check(there == offered, "the page offers every published profile", sorted(there ^ offered))


if __name__ == "__main__":
    for t in (test_guidance, test_examples, test_agreement, test_feedback, test_quality, test_inspect, test_inputs, test_published):
        t()
    print("%d failure(s)" % len(failures) if failures else "All checks pass.")
    sys.exit(1 if failures else 0)
