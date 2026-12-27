#!/usr/bin/env python3
"""cdx17_to_20.py on real 1.x input: the result must be valid CycloneDX 2.0.

Converts every legacy example (docs/methodology/examples/legacy/) and every 1.x
document in tests/fixtures/cdx17/ with cdx17_to_20.py alone, then validates the
output against the pinned 2.0 schema with tests/check-cyclonedx.py. The fixtures
carry 1.x constructs the profile examples do not use, as a scanner writes them:

  legacy/cbom-keycloak-scanner-output   protocolProperties.type 'other', which
                                        2.0 does not list (the type is optional)
  cdx17/cdxgen-ssh2-1.7                 authors and publisher on a component,
                                        evidence.identity keyed by 'field', and no
                                        metadata.component

A document without metadata.component must be refused (2.0 requires the subject);
it is converted again with a subject added. Small documents built here check the
mappings one by one:

  no-subject              no placeholder subject; the command line refuses
  identifiers             cpe, swid, swhid and omniborId become identifiers
  nested                  nested components and services are converted
  tool-service            a tool named in metadata.tools.services becomes a component
                          of type 'service' in metadata.tools.components (#138)
  identity-name           identity evidence for a name is dropped; the element's 1.x
                          occurrences are carried unchanged; the command line names
                          each such element and says whether it has occurrences
                          with a location; an occurrence that is not an object
                          raises nothing
  certificate-key         a certificate's subjectPublicKeyRef is kept as its public
                          key, and is not read as the algorithm that signs it
  no-value                a property without a value (1.x requires only its name) is
                          kept as it is and raises nothing
  callstack               evidence.callstack becomes the one entry of
                          evidence.callStacks, frames unchanged (#179)
  annotations             annotations are kept with their subjects and text; an
                          annotator named as a service becomes a component (#180)
  protocol-type           the 1.x protocol types other and unknown state no protocol,
                          read as 1.x and as converted; pkic:profile:protocol
                          names one (#189)
  dropped-sections        the command line names each top-level section it drops
  dropped-signatures      the command line names each annotation whose signature it
                          drops, by bom-ref or by position (#180)

Skips the schema step, as check-cyclonedx.py does, when jsonschema 4.18 or later
is not installed.

Usage:  python3 tests/check-cdx17-to-20.py
Exit:   0 every check passed (schema step possibly skipped), 1 otherwise
"""
import copy
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
DIRS = [os.path.join(M, "examples", "legacy"), os.path.join(ROOT, "tests", "fixtures", "cdx17")]
sys.path.insert(0, M)
import cdx17_to_20  # noqa: E402
import validate_cbom  # noqa: E402

bad = 0


def check(name, ok, detail=""):
    global bad
    print("  %s  %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else ": " + detail))
    bad += not ok


def run(path, out):
    return subprocess.run([sys.executable, os.path.join(M, "cdx17_to_20.py"), path, out],
                          capture_output=True, text=True)


def doc(metadata, components=(), services=()):
    d = {"bomFormat": "CycloneDX", "specVersion": "1.6", "version": 1, "metadata": metadata,
         "components": list(components)}
    if services:
        d["services"] = list(services)
    return d


def subject_of(out):
    return out["inventories"][0]["subject"]


SUBJECT = {"type": "application", "bom-ref": "app", "name": "app", "version": "1"}
TOOL = {"type": "application", "bom-ref": "tool:scan", "name": "scanner", "version": "2.1"}

inputs = sorted(os.path.join(d, f) for d in DIRS for f in os.listdir(d) if f.endswith(".json"))
with tempfile.TemporaryDirectory() as tmp:
    outs = []
    for path in inputs:
        out = os.path.join(tmp, os.path.basename(path))
        src = json.load(open(path, encoding="utf-8"))
        if not src.get("metadata", {}).get("component"):
            r = run(path, out)
            check("%s has no metadata.component and is refused" % os.path.basename(path),
                  r.returncode == 1 and "metadata.component" in r.stderr and not os.path.exists(out),
                  "exit %d, %s" % (r.returncode, r.stderr.strip()[-200:]))
            src.setdefault("metadata", {})["component"] = copy.deepcopy(SUBJECT)
            path = os.path.join(tmp, "with-subject-" + os.path.basename(path))
            json.dump(src, open(path, "w"))
            out = os.path.join(tmp, "out-" + os.path.basename(path))
        r = run(path, out)
        if r.returncode != 0:
            check("%s converts" % os.path.basename(path), False, r.stderr.strip()[-300:])
        else:
            outs.append(out)

    built = {}
    # no-subject
    o = cdx17_to_20.convert(doc({"tools": {"components": [TOOL]}}))
    check("no-subject: convert() writes no type or name for a subject the document does not give",
          "type" not in subject_of(o) and "name" not in subject_of(o), json.dumps(subject_of(o)))

    # tool-service (#138)
    svc = {"provider": {"name": "Example Org"}, "name": "Example Scanner", "version": "1.0.0"}
    as_component = {"type": "service", "name": "Example Scanner", "version": "1.0.0"}
    o = cdx17_to_20.convert(doc({"tools": {"services": [svc]}, "component": SUBJECT}))
    check("tool-service: a tool named as a service is kept, as a component of type 'service'",
          o["metadata"]["tools"] == {"components": [as_component]}, json.dumps(o["metadata"]["tools"]))
    built["tool-service"] = o
    o = cdx17_to_20.convert(doc({"tools": {"components": [TOOL], "services": [svc]}, "component": SUBJECT}))
    check("tool-service: tools named as components come first, then those named as services",
          o["metadata"]["tools"] == {"components": [TOOL, as_component]}, json.dumps(o["metadata"]["tools"]))
    built["tool-service-and-component"] = o

    # 2.x input passes through the command line unchanged, whatever its subject looks like
    for label, inv in (("a componentReference subject", [{"bom-ref": "i", "subject": {"ref": "x"}}]),
                       ("no inventories", []),
                       ("a string subject", [{"bom-ref": "i", "subject": "x"}])):
        twenty = {"specFormat": "CycloneDX", "specVersion": "2.0", "inventories": inv}
        p20 = os.path.join(tmp, "in20.json")
        o20 = os.path.join(tmp, "out20.json")
        json.dump(twenty, open(p20, "w"))
        if os.path.exists(o20):
            os.remove(o20)
        r = run(p20, o20)
        same = os.path.exists(o20) and json.load(open(o20)) == twenty
        check("2.x input with %s passes the command line unchanged" % label,
              r.returncode == 0 and same, "exit %d, %s" % (r.returncode, r.stderr.strip()[-200:]))

    # identifiers
    comp = {"type": "library", "bom-ref": "lib", "name": "lib", "purl": "pkg:generic/lib@1",
            "cpe": "cpe:2.3:a:x:lib:1:*:*:*:*:*:*:*", "swid": {"tagId": "x.lib.1", "name": "lib", "tagVersion": 1,
                                                  "url": "https://example.org/x.lib.1.swidtag"},
            "swhid": ["swh:1:cnt:94a9ed024d3859793618152ea559a168bbcbb5e2"],
            "omniborId": ["gitoid:blob:sha1:261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64"]}
    o = cdx17_to_20.convert(doc({"component": dict(SUBJECT, cpe="cpe:2.3:a:x:app:1:*:*:*:*:*:*:*")}, [comp]))
    lib = o["inventories"][0]["components"][0]
    schemes = [i["scheme"] for i in (lib.get("identifiers") or [{}])[0].get("identities", [])]
    check("identifiers: purl, cpe, swhid, omniborId and swid become identifiers",
          sorted(schemes) == ["cpe", "omniborid", "purl", "swhid", "swid"], json.dumps(lib.get("identifiers")))
    check("identifiers: no 1.x identity key is left on any element",
          not any(k in el for el in (lib, subject_of(o)) for k in ("cpe", "swid", "swhid", "omniborId", "purl")),
          json.dumps([k for el in (lib, subject_of(o)) for k in el]))
    check("identifiers: swid.url is kept as a swid-tag external reference; other swid fields are dropped",
          lib.get("externalReferences") == [{"type": "swid-tag", "url": "https://example.org/x.lib.1.swidtag"}]
          and "swid" not in json.dumps(lib.get("identifiers")).replace('"swid"', ""), json.dumps(lib))
    sid = (subject_of(o).get("identifiers") or [{}])[0]
    check("identifiers: the subject's cpe is asserted by the author party",
          sid.get("party") == cdx17_to_20.ASSERTER_REF
          and sid.get("identities") == [{"scheme": "cpe", "value": "cpe:2.3:a:x:app:1:*:*:*:*:*:*:*"}],
          json.dumps(sid))
    built["identifiers"] = o

    # no-value
    bare = [{"name": "pkic:profile:subjectIdentifier"}, {"name": "pkic:profile:moduleValidationScheme"}]
    o = cdx17_to_20.convert(doc({"component": dict(SUBJECT, properties=bare), "properties": [{"name": "pkic:example:comment"}]}))
    check("no-value: a property without a value is kept, and becomes no identifier, certification or comment",
          subject_of(o).get("properties") == bare and "identifiers" not in subject_of(o)
          and "certifications" not in subject_of(o) and "$comment" not in o, json.dumps(o))
    built["no-value"] = o

    # nested
    inner = {"type": "library", "bom-ref": "inner", "name": "inner", "purl": "pkg:generic/inner@1",
             "supplier": {"name": "Inner Ltd"}}
    outer = {"type": "library", "bom-ref": "outer", "name": "outer", "components": [inner]}
    svc = {"bom-ref": "svc", "name": "api", "trustZone": "dmz",
           "services": [{"bom-ref": "svc-inner", "name": "inner api", "authenticated": True}]}
    o = cdx17_to_20.convert(doc({"component": SUBJECT}, [outer], [svc]))
    entries = o["inventories"][0]["components"]
    nested = (entries[0].get("components") or [{}])[0]
    check("nested: a nested component is converted (identifiers, parties)",
          "purl" not in nested and "supplier" not in nested and bool(nested.get("identifiers"))
          and bool(nested.get("parties")), json.dumps(nested))
    nsvc = (entries[1].get("components") or [{}])[0]
    check("nested: a nested service is kept, as a nested component of type service",
          nsvc.get("bom-ref") == "svc-inner" and nsvc.get("type") == "service" and "authenticated" not in nsvc
          and "services" not in entries[1], json.dumps(entries[1]))
    built["nested"] = o
    svc["services"][0]["properties"] = [{"name": "pkic:profile:interfaceType", "value": "service"}]
    d = doc({"component": SUBJECT}, [outer], [svc])
    read = [[i["interfaceId"] for i in validate_cbom.extract_interfaces(x)] for x in (d, cdx17_to_20.convert(d))]
    check("nested: the validator finds an interface in a nested service, read as 1.x and as converted",
          read == [["svc-inner"]] * 2, json.dumps(read))

    # certificate-key
    alg = lambda ref: {"type": "cryptographic-asset", "bom-ref": ref, "name": ref, "cryptoProperties": {
        "assetType": "algorithm", "algorithmProperties": {"primitive": "signature"}}}
    tls = {"type": "cryptographic-asset", "bom-ref": "tls", "name": "TLS", "cryptoProperties": {
        "assetType": "protocol", "protocolProperties": {"type": "tls", "version": "1.3", "cryptoRefArray": ["cert"]}},
           "properties": [{"name": "pkic:profile:interfaceType", "value": "service"}]}
    for refs, signs in (({"subjectPublicKeyRef": "RSA-2048"}, None),
                        ({"signatureAlgorithmRef": "ECDSA-P256", "subjectPublicKeyRef": "RSA-2048"}, "ECDSA-P256"),
                        ({"relatedCryptographicAssets": [{"type": "public-key", "ref": "RSA-2048"}]}, None)):
        cert = {"type": "cryptographic-asset", "bom-ref": "cert", "name": "cert", "cryptoProperties": {
            "assetType": "certificate", "certificateProperties": dict(refs)}}
        d = doc({"component": SUBJECT}, [tls, cert, alg("RSA-2048"), alg("ECDSA-P256")])
        o = cdx17_to_20.convert(d)
        read = [validate_cbom.extract_interfaces(x)[0]["authentication"] for x in (d, o)]
        check("certificate-key: authentication is %s, read as 1.x and as converted" % signs, read == [signs] * 2, json.dumps(read))
        built["certificate-key-" + "-".join(refs)] = o

    # identity-name
    name_ev = {"field": "name", "confidence": 1, "concludedValue": "ML-KEM-768",
               "methods": [{"technique": "instrumentation", "confidence": 1}]}
    here = {"location": "src/kex.c", "line": 41, "offset": 1200, "symbol": "kem_encaps",
            "additionalContext": "OQS_KEM_encaps(kem, ct, ss, pk)"}
    alg = {"type": "cryptographic-asset", "cryptoProperties": {"assetType": "algorithm"}}
    located = dict(alg, **{"bom-ref": "alg:mlkem", "name": "ML-KEM-768", "evidence": {
        "identity": [name_ev, dict(name_ev, methods=[{"technique": "source-code-analysis", "confidence": 1,
                                                      "value": "src/kex.c#41"}])],
        "occurrences": [here]}})
    unlocated = dict(alg, **{"bom-ref": "alg:x25519", "name": "X25519",
                             "evidence": {"identity": [dict(name_ev, concludedValue="X25519")]}})
    p = os.path.join(tmp, "identity-name.json")
    json.dump(doc({"component": SUBJECT}, [located, unlocated]), open(p, "w"))
    out = os.path.join(tmp, "out-identity-name.json")
    r = run(p, out)
    o = json.load(open(out)) if r.returncode == 0 else {}
    entries = {c.get("bom-ref"): c for c in (o.get("inventories") or [{}])[0].get("components", [])}
    ev = entries.get("alg:mlkem", {}).get("evidence", {})
    dropped = "identity evidence for the name is dropped (2.0 has no identity scheme for a name); "
    check("identity-name: with a location, the name evidence is dropped, the occurrence is carried unchanged "
          "(location, line, offset, symbol, additionalContext) and the command line says the occurrences are kept",
          r.returncode == 0 and "identity" not in ev and ev.get("occurrences") == [here]
          and "alg:mlkem: " + dropped + "its 1.x occurrences are kept (1 with a location)" in r.stderr,
          "exit %d, %s; %s" % (r.returncode, r.stderr.strip()[-300:], json.dumps(ev)))
    check("identity-name: without a location, the name evidence is dropped and the command line says the element "
          "gives no occurrence location",
          r.returncode == 0 and "evidence" not in entries.get("alg:x25519", {"evidence": 1})
          and "alg:x25519: " + dropped + "it gives no occurrence location" in r.stderr,
          "exit %d, %s; %s" % (r.returncode, r.stderr.strip()[-300:], json.dumps(entries.get("alg:x25519"))))
    if r.returncode == 0:
        outs.append(out)
    odd = dict(alg, **{"bom-ref": "alg:odd", "name": "X25519",
                       "evidence": {"identity": [name_ev], "occurrences": ["src/kex.c"]}})
    p = os.path.join(tmp, "identity-name-odd.json")
    json.dump(doc({"component": SUBJECT}, [odd]), open(p, "w"))
    r = run(p, os.path.join(tmp, "out-identity-name-odd.json"))
    check("identity-name: an occurrence that is not an object raises nothing; the element is reported",
          r.returncode == 0 and "Traceback" not in r.stderr
          and "alg:odd: " + dropped + "it gives no occurrence location" in r.stderr,
          "exit %d, %s" % (r.returncode, r.stderr.strip()[-300:]))

    # protocol-type
    for kind, named, want in (("other", None, None), ("unknown", None, None), ("other", "OPC UA", "OPC UA"),
                              ("unknown", "OPC UA", "OPC UA"), ("tls", None, "TLS")):
        ptype = {"type": "cryptographic-asset", "bom-ref": "p", "name": "p", "cryptoProperties": {
            "assetType": "protocol", "protocolProperties": {"type": kind, "version": "1.0"}},
                 "properties": [{"name": "pkic:profile:interfaceType", "value": "service"}]
                 + ([{"name": "pkic:profile:protocol", "value": named}] if named else [])}
        d = doc({"component": SUBJECT}, [ptype])
        o = cdx17_to_20.convert(d)
        read = [validate_cbom.extract_interfaces(x)[0]["protocol"] for x in (d, o)]
        check("protocol-type: %s%s reads as %s, as 1.x and as converted" % (kind, " with the property" if named else "", want),
              read == [want] * 2, json.dumps(read))
        built["protocol-type-%s-%s" % (kind, bool(named))] = o

    # callstack (#179)
    frames = [{"package": "org.mindrot.jbcrypt", "module": "BCrypt", "function": "hashpw", "line": 12,
               "column": 8, "fullFilename": "src/main/java/App.java"}]
    lib = {"type": "library", "bom-ref": "lib", "name": "jbcrypt", "evidence": {"callstack": {"frames": frames}}}
    o = cdx17_to_20.convert(doc({"component": SUBJECT}, [lib]))
    check("callstack: evidence.callstack becomes the one entry of evidence.callStacks, frames unchanged",
          o["inventories"][0]["components"][0].get("evidence") == {"callStacks": [{"frames": frames}]},
          json.dumps(o["inventories"][0]["components"][0]))
    built["callstack"] = o

    # annotations (#180)
    seen = {"type": "library", "bom-ref": "lib", "name": "lib",
            "evidence": {"occurrences": [{"bom-ref": "occ:1", "location": "src/kex.c", "line": 41}]}}
    note = {"bom-ref": "note:1", "subjects": ["occ:1"], "timestamp": "2026-12-14T00:00:00Z",
            "text": "kind=invocation; resolution=resolved"}
    scanner = {"type": "application", "name": "scanner"}
    annotators = [{"component": dict(scanner, publisher="Example Org")},
                  {"service": {"name": "scan service", "provider": {"name": "Example Org"}}},
                  {"organization": {"name": "Example Org", "url": ["https://example.org"],
                                    "contact": [{"name": "A. Person"}]}},
                  {"individual": {"name": "A. Person", "email": "a@example.org"}}]
    src = doc({"component": SUBJECT}, [seen])
    src["annotations"] = [dict(note, **{"bom-ref": "note:%d" % i, "annotator": a})
                          for i, a in enumerate(annotators)]
    o = cdx17_to_20.convert(src)
    got = o.get("annotations", [])
    check("annotations: each one is kept, with its bom-ref, subjects, timestamp and text",
          [{k: v for k, v in a.items() if k != "annotator"} for a in got]
          == [dict(note, **{"bom-ref": "note:%d" % i}) for i in range(len(annotators))], json.dumps(got))
    who = [a.get("annotator", {}) for a in got] + [{}] * 4
    check("annotations: a component annotator is converted, and a service becomes a component of type 'service'",
          "publisher" not in who[0].get("component", {"publisher": 1})
          and who[1] == {"component": {"type": "service", "name": "scan service"}}, json.dumps(who))
    check("annotations: an organization or a person as annotator is unchanged",
          who[2:4] == annotators[2:4], json.dumps(who))
    built["annotations"] = o

    # dropped-sections
    src["vulnerabilities"] = [{"id": "CVE-2026-0001"}]
    src["definitions"] = {}
    p = os.path.join(tmp, "dropped-sections.json")
    json.dump(src, open(p, "w"))
    r = run(p, os.path.join(tmp, "out-dropped-sections.json"))
    check("dropped-sections: a section with content is named, and an empty or converted one is not",
          r.returncode == 0 and "vulnerabilities: this section is dropped" in r.stderr
          and "definitions" not in r.stderr and "annotations: " not in r.stderr,
          "exit %d, %s" % (r.returncode, r.stderr.strip()[-300:]))

    # dropped-signatures (#180)
    signature = {"algorithm": "ES256", "value": "c2lnbmF0dXJl"}
    src = doc({"component": SUBJECT}, [seen])
    src["annotations"] = [dict(note, annotator=annotators[3]),
                          dict(note, **{"bom-ref": "note:signed", "annotator": annotators[3], "signature": signature}),
                          {k: v for k, v in dict(note, annotator=annotators[2], signature=signature).items()
                           if k != "bom-ref"}]
    p = os.path.join(tmp, "dropped-signatures.json")
    json.dump(src, open(p, "w"))
    out = os.path.join(tmp, "out-dropped-signatures.json")
    r = run(p, out)
    o = json.load(open(out)) if r.returncode == 0 else {}
    dropped = ": the annotation's signature is dropped"
    check("dropped-signatures: each signed annotation is kept without its signature and named, and an unsigned one is not",
          r.returncode == 0 and len(o.get("annotations", [])) == 3 and "signature" not in json.dumps(o["annotations"])
          and "note:signed" + dropped in r.stderr and "annotations[2]" + dropped in r.stderr
          and r.stderr.count(dropped) == 2,
          "exit %d, %s" % (r.returncode, r.stderr.strip()[-300:]))
    if r.returncode == 0:
        outs.append(out)

    for name, o in built.items():
        path = os.path.join(tmp, "built-%s.json" % name)
        json.dump(o, open(path, "w"), indent=2)
        outs.append(path)
    if outs:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "check-cyclonedx.py")] + outs,
                           capture_output=True, text=True)
        print(r.stdout.rstrip())
        bad += r.returncode != 0
print("%d check(s) failed" % bad if bad else "all checks passed")
sys.exit(1 if bad else 0)
