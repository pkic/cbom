#!/usr/bin/env python3
"""Convert a CycloneDX 1.6 or 1.7 CBOM to CycloneDX 2.0.

Covers the constructs the PKIC CBOM profiles use. It targets the 2.0 schema the
profiles are pinned to (CycloneDX/specification, 2.0-dev, commit 76f185c), and
will need revisiting when 2.0 is released.

  1.x                                         2.0
  bomFormat                                   specFormat
  metadata.component                          inventories[0].subject (the command line
                                              refuses a document without one: 2.0 requires it)
  components[], services[]                    inventories[0].components[]
                                              (a service becomes type 'service'); nested
                                              components and services become nested components
  metadata.tools.services[]                   metadata.tools.components[], type 'service'
  purl, cpe, swid, swhid, omniborId           identifiers[] asserted by a party (swid: the
                                              tagId only; swid.url becomes a 'swid-tag'
                                              external reference; other SWID fields dropped)
  supplier / manufacturer on a component      parties[] with a role
  authors, author, publisher on a component   parties[] with role author (a person) or
                                              publisher
  evidence.identity field                     evidence.identity scheme, as an array; group,
                                              version and hash dropped (no 2.0 scheme)
  evidence.identity field 'name'              dropped (2.0 has no scheme for a name); the
                                              element's 1.x occurrences are carried unchanged;
                                              the command line names each element whose name
                                              evidence is dropped, and says whether it has
                                              occurrences with a location
  evidence.callstack                          evidence.callStacks, an array with that one
                                              call stack; its frames are unchanged
  protocolProperties.cryptoRefArray           protocolProperties.relatedCryptographicAssets
  protocolProperties.type 'other', 'unknown'  dropped; 2.0 has no such value and the type
                                              is optional. Neither names a protocol, and the
                                              validator reads both as "protocol not stated" in
                                              a 1.x document too (#189)
  relatedCryptoMaterialProperties.algorithmRef  relatedCryptographicAssets
  certificateProperties.signatureAlgorithmRef   relatedCryptographicAssets
  securedBy.algorithmRef (string)             securedBy.algorithmRef (array)
  algorithmProperties.curve                   algorithmProperties.ellipticCurve
  algorithmProperties.certificationLevel      dropped; use certifications[]
  algorithmProperties.implementationPlatform  array
  service.data, authenticated, x-trust-boundary, trustZone, provider   dropped
  compositions[].assemblies                   compositions[].targets, kind 'components'
  annotations[]                               annotations[]; subjects, timestamp and text are
                                              unchanged; an annotator named as a service
                                              becomes a component of type 'service'; an
                                              annotation's signature is dropped, and the command
                                              line names each annotation that had one
  metadata.properties pkic:example:comment    $comment
  vulnerabilities, formulation, declarations, dropped; the command line names each one that
  definitions, citations, signature           the document contains

Properties named pkic:profile:* are carried unchanged. The CycloneDX 1.x
property 'pkic:profile:subjectIdentifier' becomes an identifier with the custom
scheme 'tag-uri'. The property 'pkic:profile:moduleValidationScheme' on a
library, with a 'certification-report' external reference, becomes a
certifications[] entry.

Usage: python3 cdx17_to_20.py <in-1.x.json> <out-2.0.json>
Exit code: 0 converted; 1 a 1.x input has no metadata.component (nothing is written);
2 wrong arguments. A 2.x input is copied unchanged. On stderr the command line names
each element whose identity evidence for the name is dropped, and says whether it has
occurrences with a location. It also names each top-level section that is
dropped, and each annotation whose signature is dropped.
"""
import copy
import json
import sys

P = "pkic:profile:"
INVENTORY_REF = "inventory:subject"
ASSERTER_REF = "party:document-author"
CURVES = {"x25519": "other/Curve25519", "x448": "other/Curve448", "ed25519": "other/Ed25519",
          "ed448": "other/Ed448", "secp256r1": "secg/secp256r1", "p-256": "nist/P-256",
          "secp384r1": "secg/secp384r1", "p-384": "nist/P-384", "secp521r1": "secg/secp521r1",
          "p-521": "nist/P-521"}
VALIDATION_SCHEMES = {"fips-140-3": "FIPS 140-3", "fips-140-2": "FIPS 140-2",
                      "iso-19790": "ISO/IEC 19790", "cavp": "CAVP"}


# 1.x evidence.identity 'field' to the 2.0 identity scheme. group, name, version and
# hash are not identifier schemes in 2.0, so identity evidence for them is dropped; see
# name_evidence_report() for a name.
IDENTITY_SCHEMES = {"purl": "purl", "cpe": "cpe", "swid": "swid", "swhid": "swhid",
                    "omniborId": "omniborid"}


# Top-level 1.x sections that this converter does not carry to 2.0.
DROPPED_SECTIONS = ("vulnerabilities", "formulation", "declarations", "definitions", "citations",
                    "signature")


def org(entity):
    if not entity:
        return None
    o = {"name": entity.get("name", "unnamed")}
    urls = entity.get("url") or []
    if urls:
        o["url"] = [{"name": "website", "url": u} for u in urls]
    return o


def party(ref, role, entity):
    p = {"bom-ref": ref, "roles": [{"role": role}]}
    o = org(entity)
    if o:
        p["organization"] = o
    return p


def every(items):
    """Every component and service of a 1.x list, nested ones included."""
    for c in items or []:
        yield c
        yield from every(c.get("components"))
        yield from every(c.get("services"))


def name_evidence_report(bom):
    """One line per 1.x element whose identity evidence for the name is dropped (2.0 has no
    identity scheme for a name), saying whether its 1.x occurrences, carried unchanged, give
    a location. Entries that are not JSON objects are skipped."""
    if str(bom.get("specVersion", "")).startswith("2."):
        return []
    md = bom.get("metadata", {})
    tools = md.get("tools") if isinstance(md.get("tools"), dict) else {}
    lines = []
    for c in every([md.get("component") or {}] + (tools.get("components") or [])
                   + (bom.get("components") or []) + (bom.get("services") or [])):
        ev = c.get("evidence") if isinstance(c.get("evidence"), dict) else {}
        ident = ev.get("identity")
        ident = [ident] if isinstance(ident, dict) else ident if isinstance(ident, list) else []
        if not any(isinstance(e, dict) and e.get("field") == "name" for e in ident):
            continue
        occ = ev.get("occurrences") if isinstance(ev.get("occurrences"), list) else []
        located = sum(1 for o in occ if isinstance(o, dict) and o.get("location"))
        lines.append("%s: identity evidence for the name is dropped (2.0 has no identity scheme for a "
                     "name); %s" % (c.get("bom-ref") or c.get("name") or "(element with no bom-ref or name)",
                                    "its 1.x occurrences are kept (%d with a location)" % located if located
                                    else "it gives no occurrence location"))
    return lines


def dropped_sections_report(bom):
    """One line per top-level 1.x section that has content and is not converted."""
    if str(bom.get("specVersion", "")).startswith("2."):
        return []
    return ["%s: this section is dropped; the converter does not carry it to 2.0" % k
            for k in DROPPED_SECTIONS if bom.get(k)]


def dropped_signatures_report(bom):
    """One line per 1.x annotation whose signature is dropped. The conversion changes what was
    signed, so the signature would not verify."""
    if str(bom.get("specVersion", "")).startswith("2."):
        return []
    return ["%s: the annotation's signature is dropped; the conversion changes the signed content"
            % (a.get("bom-ref") or "annotations[%d]" % i)
            for i, a in enumerate(bom.get("annotations") or []) if a.get("signature")]


def convert_annotation(a, comps, asserter):
    """A 1.x annotation in the 2.0 form. The bom-refs it names are the same in both. A signature
    is dropped; see dropped_signatures_report()."""
    a = {k: v for k, v in a.items() if k != "signature"}
    who = dict(a.get("annotator") or {})
    if who.get("component"):
        who["component"] = convert_component(who["component"], comps, asserter)
    service = who.pop("service", None)
    if service:
        who["component"] = convert_component(service, comps, asserter, is_service=True)
    a["annotator"] = who
    return a


def related(refs, comps, default="algorithm"):
    out = []
    for r in refs:
        kind = comps.get(r, {}).get("cryptoProperties", {}).get("assetType", default)
        out.append({"type": {"algorithm": "algorithm", "certificate": "certificate",
                             "related-crypto-material": "key", "protocol": "protocol"}.get(kind, default),
                    "ref": r})
    return out


def convert_component(c, comps, asserter, is_service=False):
    c = copy.deepcopy(c)
    if is_service:
        c["type"] = "service"
        for k in ("data", "authenticated", "x-trust-boundary", "trustZone", "provider"):
            c.pop(k, None)
    nested = [convert_component(x, comps, asserter) for x in c.pop("components", None) or []]
    nested += [convert_component(s, comps, asserter, is_service=True) for s in c.pop("services", None) or []]
    if nested:
        c["components"] = nested
    parties = []
    for role in ("supplier", "manufacturer"):
        ent = c.pop(role, None)
        if ent:
            parties.append(party("party:%s:%s" % (c.get("bom-ref", "c"), role), role, ent))
    # Authors are contacts (people); the publisher and the deprecated 'author' are names.
    people = c.pop("authors", None) or []
    if c.get("author"):
        people.append({"name": c["author"]})
    c.pop("author", None)
    for i, who in enumerate(people):
        person = {k: who[k] for k in ("name", "email", "phone") if who.get(k)}
        if person:
            parties.append({"bom-ref": "party:%s:author:%d" % (c.get("bom-ref", "c"), i),
                            "roles": [{"role": "author"}], "person": person})
    publisher = c.pop("publisher", None)
    if publisher:
        parties.append(party("party:%s:publisher" % c.get("bom-ref", "c"), "publisher",
                             {"name": publisher}))
    ev = c.get("evidence")
    if ev and "identity" in ev:
        ident = ev.pop("identity")
        ident = [ident] if isinstance(ident, dict) else ident or []
        kept = []
        for e in ident:
            scheme = IDENTITY_SCHEMES.get(e.get("field"))
            if scheme:
                e = {k: v for k, v in e.items() if k != "field"}
                kept.append(dict(e, scheme=scheme))
        if kept:
            ev["identity"] = kept
        if not ev:
            c.pop("evidence")
    if ev and "callstack" in ev:
        # 1.x gives one call stack; 2.0 takes an array of them.
        stack = ev.pop("callstack")
        if stack:
            ev["callStacks"] = [stack]
        if not ev:
            c.pop("evidence")
    props = c.get("properties", [])
    idents = []
    for key, scheme in (("purl", "purl"), ("cpe", "cpe"), ("swhid", "swhid"), ("omniborId", "omniborid")):
        values = c.pop(key, None) or []
        for v in values if isinstance(values, list) else [values]:
            idents.append({"scheme": scheme, "value": v})
    swid = c.pop("swid", None)
    if swid and swid.get("tagId"):
        idents.append({"scheme": "swid", "value": swid["tagId"]})
    if swid and swid.get("url"):
        # 2.0 has a reference type for a SWID tag; name, version, tagVersion, patch and
        # the embedded tag text have no 2.0 place and are dropped.
        c.setdefault("externalReferences", []).append({"type": "swid-tag", "url": swid["url"]})
    # A 1.x property needs no value; one without a value states nothing and stays a property.
    tag = [p for p in props if p["name"] == P + "subjectIdentifier" and "value" in p]
    if tag:
        idents.append({"scheme": {"name": "tag-uri", "description": "A tag URI (RFC 4151)."},
                       "value": tag[0]["value"]})
        props = [p for p in props if p not in tag]
    if idents:
        c["identifiers"] = [{"party": asserter, "identities": idents}]
    # Module validation moves to certifications[] when the scheme is a real one.
    scheme = [p["value"] for p in props if p["name"] == P + "moduleValidationScheme" and "value" in p]
    if scheme and scheme[0] != "none":
        cert = {"standard": VALIDATION_SCHEMES.get(scheme[0], scheme[0])}
        for ref in c.get("externalReferences", []):
            if ref.get("type") == "certification-report":
                cert["url"] = ref.get("url")
        c["certifications"] = [cert]
    if parties:
        c["parties"] = parties
    if props:
        c["properties"] = props
    elif "properties" in c:
        del c["properties"]

    cp = c.get("cryptoProperties")
    if cp:
        ap = cp.get("algorithmProperties")
        if ap:
            ap.pop("certificationLevel", None)
            curve = ap.pop("curve", None)
            if curve:
                mapped = CURVES.get(str(curve).lower())
                if mapped:
                    ap["ellipticCurve"] = mapped
            plat = ap.get("implementationPlatform")
            if plat and not isinstance(plat, list):
                ap["implementationPlatform"] = [plat]
        pp = cp.get("protocolProperties")
        if pp and pp.get("type") in ("other", "unknown"):
            # 2.0 lists only named protocol families and makes the type optional.
            pp.pop("type")
        if pp and "cryptoRefArray" in pp:
            rel = related(pp.pop("cryptoRefArray"), comps)
            pp["relatedCryptographicAssets"] = rel + pp.get("relatedCryptographicAssets", [])
        if pp and not pp.get("relatedCryptographicAssets"):
            pp.pop("relatedCryptographicAssets", None)
        rm = cp.get("relatedCryptoMaterialProperties")
        if rm:
            alg = rm.pop("algorithmRef", None)
            if alg:
                rm["relatedCryptographicAssets"] = related([alg], comps)
            sb = rm.get("securedBy")
            if sb and isinstance(sb.get("algorithmRef"), str):
                sb["algorithmRef"] = [sb["algorithmRef"]]
        cert = cp.get("certificateProperties")
        if cert:
            rel = []
            sig, key = cert.pop("signatureAlgorithmRef", None), cert.pop("subjectPublicKeyRef", None)
            if sig:
                rel += related([sig], comps)
            if key:
                # Whatever it names, a key or its algorithm: it does not sign the certificate.
                rel.append({"type": "publicKey", "ref": key})
            if rel:
                cert["relatedCryptographicAssets"] = rel + cert.get("relatedCryptographicAssets", [])
    return c


def convert(bom):
    if str(bom.get("specVersion", "")).startswith("2."):
        return copy.deepcopy(bom)
    src = copy.deepcopy(bom)
    md = src.get("metadata", {})
    comps = {c.get("bom-ref"): c for c in every(src.get("components", []) + src.get("services", []))}
    # A document without metadata.component gets a subject without type and name.
    subject = md.pop("component", None) or {}
    asserter = ASSERTER_REF

    out = {"specFormat": "CycloneDX", "specVersion": "2.0"}
    note = src.pop("$comment", None)
    mprops = [p for p in md.get("properties", []) if p.get("name") != "pkic:example:comment"]
    for p in md.get("properties", []):
        if p.get("name") == "pkic:example:comment":
            note = p.get("value")
    if note:
        out["$comment"] = note
    for k in ("serialNumber", "version"):
        if k in src:
            out[k] = src[k]
    md = {k: v for k, v in md.items() if k != "properties"}
    if mprops:
        md["properties"] = mprops
    if "tools" in md and isinstance(md["tools"], dict):
        tools = md["tools"]
        tools["components"] = [convert_component(t, {}, asserter) for t in tools.get("components") or []]
        # 2.0 allows only components here: a tool named as a service becomes a component of type 'service'.
        tools["components"] += [convert_component(s, {}, asserter, is_service=True)
                                for s in tools.pop("services", None) or []]
    out["metadata"] = md

    subj = convert_component(subject, comps, asserter)
    author = md.get("supplier") or {"name": "document author"}
    subj.setdefault("parties", []).insert(0, party(asserter, "author", author))
    entries = [convert_component(c, comps, asserter) for c in src.get("components", [])]
    entries += [convert_component(s, comps, asserter, is_service=True) for s in src.get("services", [])]
    out["inventories"] = [{"bom-ref": INVENTORY_REF, "subject": subj, "components": entries}]
    if src.get("dependencies"):
        out["dependencies"] = src["dependencies"]
    comps_out = []
    for comp in src.get("compositions", []):
        comps_out.append({"kind": "components", "aggregate": comp.get("aggregate", "not-specified"),
                          "targets": [INVENTORY_REF]})
    if comps_out:
        out["compositions"] = comps_out
    if src.get("annotations"):
        out["annotations"] = [convert_annotation(a, comps, asserter) for a in src["annotations"]]
    if src.get("externalReferences"):
        out["externalReferences"] = src["externalReferences"]
    if src.get("properties"):
        out["properties"] = src["properties"]
    return out


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    bom = json.load(open(argv[1], encoding="utf-8"))
    out = convert(bom)
    legacy = not str(bom.get("specVersion", "")).startswith("2.")
    subject = out["inventories"][0]["subject"] if legacy else {}
    if legacy and not (subject.get("type") and subject.get("name")):
        print("%s names no subject (metadata.component); CycloneDX 2.0 requires the subject's type and "
              "name. Add metadata.component and convert again." % argv[1], file=sys.stderr)
        return 1
    dropped = name_evidence_report(bom) + dropped_sections_report(bom) + dropped_signatures_report(bom)
    with open(argv[2], "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    for line in dropped:
        print("%s: %s" % (argv[1], line), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
