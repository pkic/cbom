"""Turn a scanner's CBOM into the profile form, from the producer's answers.

A scanner cannot know what only the producer knows: what the document describes, at which stage,
how complete the interface list is, which interfaces there are and what each one uses. This script
adds the producer's answers to the scanner's CBOM (CycloneDX 1.6, 1.7 or 2.0; 1.x is converted with
cdx17_to_20.py first) as new elements cited to the producer, and evaluates the result with
validate_cbom.py. scanner-to-profile.md describes the answers file, what is kept, cited and
refused, and the limits.

Usage: python scanner_to_profile.py <scanner-cbom.json> <answers.json> <out.json>
                                    [--profile <profile.rules.json>] [--json]
Exit: the validator's (0 conforms, 1 does not conform, 3 profile error, 4 refused), or 2 when an
input is refused, the output is not valid CycloneDX 2.0 or cannot be written, or on an internal
error of the converter (the message says which). On exit 2 nothing is written; the output is
written to <out.json>.partial and renamed when complete.
"""

import copy
import datetime
import glob
import hashlib
import io
import json
import os
import re
import sys
import traceback
import uuid
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cdx17_to_20  # noqa: E402
import validate_cbom as V  # noqa: E402

P = "pkic:profile:"
DEFAULT_PROFILE = os.path.join(HERE, "profile-interface-disclosure.rules.json")
SCHEMA_DIR = os.path.join(HERE, os.pardir, os.pardir, "tests", "schemas", "cyclonedx-2.0")
STAGE_TO_PHASE = {"intended": "design", "implemented": "build", "configured": "operations",
                  "observed": "discovery"}
SCANNER_REF = "party:scanner"
PRODUCER_REF = "party:producer"
SUPPLIER_REF = "party:subject-supplier"
OWN_REFS = (PRODUCER_REF, SUPPLIER_REF, SCANNER_REF)
SPEC_VERSIONS = ("1.6", "1.7", "2.0")
MARKED_LEVELS = ("MUST", "SHOULD")
# Facts the validator reads through the assets an interface is linked to; links may add to them.
LINKED = ("keyExchange", "encryption", "authentication", "keyWrapping", "keyTypes", "keyStoreFormats")
# What extract_interfaces() returns that names the element rather than stating a fact about it.
NOT_FACTS = ("interfaceType", "interfaceId", "endpointRoles")
# Answered with their own keys, never inside "properties".
DEDICATED = ("protocol", "protocolVersion", "interfaceType", "endpointRoles")

TOP_KEYS = ("$comment", "producer", "subject", "lifecycleStage", "coverage", "absent", "properties",
            "references", "interfaces")
PRODUCER_KEYS = ("$comment", "name", "timestamp")
SUBJECT_KEYS = ("$comment", "type", "componentType", "name", "version", "identifier", "supplier")
REFERENCE_KEYS = ("context", "type", "url", "sha256", "accessProtocol", "comment")
INTERFACE_KEYS = ("$comment", "bom-ref", "name", "interfaceType", "scannerElement", "endpointRoles",
                  "protocol", "protocolVersion", "uses", "properties", "references")
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")
ROLE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
DATE_TIME = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?(Z|[+-]\d\d:\d\d)$", re.IGNORECASE)
# Keys whose values name an element of the document by its bom-ref.
REF_KEYS = ("bom-ref", "ref", "dependsOn", "provides", "targets", "subjects", "attributedTo", "process", "party",
            "algorithmRef", "signatureAlgorithmRef", "subjectPublicKeyRef", "cryptoRefArray", "assemblies")


class AnswerError(Exception):
    pass


def _need(cond, message):
    if not cond:
        raise AnswerError(message)


def load_json(raw):
    """Parse JSON, refusing an object that repeats a key (json.loads keeps the last one silently)."""
    def pairs(items):
        keys = [k for k, _ in items]
        for k in keys:
            if keys.count(k) > 1:
                raise ValueError("the key %r appears twice in one object" % k)
        return dict(items)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)


def _norm(v):
    return frozenset(str(x).strip().casefold() for x in (v if isinstance(v, list) else [v]))


def same(a, b):
    """Equal, ignoring case and the order of a list ('ECDH' and ['ecdh'] are the same)."""
    return _norm(a) == _norm(b)


def show(v):
    return ", ".join(repr(x) for x in v) if isinstance(v, list) else repr(v)


def _text(v):
    return isinstance(v, str) and v.strip() != ""


def _texts(v):
    return _text(v) or isinstance(v, list) and bool(v) and all(_text(x) for x in v)


def is_date_time(s):
    """An RFC 3339 date-time ('T' and 'Z' in either case) that names a real instant; a leap second
    (:60), which RFC 3339 allows, is checked as :59."""
    try:
        iso = re.sub(r":60(?=(\.\d+)?[+-]\d\d:\d\d$)", ":59", re.sub(r"Z$", "+00:00", s.upper()))
        return bool(DATE_TIME.match(s) and datetime.datetime.fromisoformat(iso))
    except (TypeError, ValueError):
        return False


# The answers: a closed set of keys with typed values from closed vocabularies
def schema_enums():
    """The component types and external reference types of the pinned CycloneDX 2.0 schema, read as
    plain JSON (no jsonschema needed); None for each when the schema is not found."""
    try:
        with open(os.path.join(SCHEMA_DIR, "cyclonedx-2.0-bundled.schema.json"), encoding="utf-8") as fh:
            defs = json.load(fh)["$defs"]
        return {"componentType": defs["cyclonedx-component-2.0"]["$defs"]["component"]["properties"]["type"]["enum"],
                "referenceType": defs["cyclonedx-common-2.0"]["$defs"]["externalReference"]["properties"]["type"]
                ["enum"]}
    except (OSError, ValueError, KeyError):
        return {"componentType": None, "referenceType": None}


def vocabulary(profile):
    """What an answer may say, from the profiles shipped next to this script and the given profile:
    the attribute names, the kinds a document may declare absent, the reference contexts, and for
    each attribute every rule constrains to a vocabulary, the values it allows. Files elsewhere are
    not read, so the same answers are judged the same wherever the profile lives."""
    docs = [profile]
    for path in sorted(glob.glob(os.path.join(HERE, "profile-*.rules.json"))):
        with open(path, encoding="utf-8") as fh:
            docs.append(json.load(fh))
    docs = [d for d in docs if isinstance(d, dict)]
    vocabs, contexts = {}, set()
    for d in docs:
        for k, v in d.items():
            if k.endswith("Vocabulary") and isinstance(v, list):
                vocabs.setdefault(k, set()).update(x for x in v if isinstance(x, str))
        contexts.update(d.get("contextKinds") or {})
    names = {"interface": set(), "product": set(), "absent": set()}
    enums, free = {}, set()

    def allow(attr, constraint):
        values = constraint.get("enum") if isinstance(constraint.get("enum"), list) else \
            vocabs.get(constraint.get("enumRef"))
        if values is None:
            free.add(attr)
        else:
            enums.setdefault(attr, set()).update(values)

    for d in docs:
        for r in d.get("interfaceRules") or []:
            if isinstance(r, dict) and isinstance(r.get("attribute"), str):
                names["interface"].add(r["attribute"])
                allow(r["attribute"], r.get("constraint") or {})
        # A group attribute is named as the document writes it, <group>:<key>:<attribute>, with a key
        # from the group's vocabulary.
        for g in d.get("groupRules") or []:
            for key in sorted(vocabs.get(g.get("keyVocabularyRef"), ())):
                for m in g.get("members") or []:
                    name = "%s:%s:%s" % (g["group"], key, m["attribute"])
                    names["interface"].add(name)
                    allow(name, m.get("constraint") or {})
        for r in d.get("productRules") or []:
            c = (r or {}).get("constraint") or {}
            if isinstance(c.get("productAttribute"), str):
                names["product"].add(c["productAttribute"])
                allow(c["productAttribute"], c)
            if str(c.get("orDeclaredAbsent", "")).startswith("absent:"):
                kind = c["orDeclaredAbsent"][len("absent:"):]
                names["absent"].add(kind)
                allow("absent:" + kind, {"enumRef": c.get("absenceEnumRef")})
        for r in d.get("referenceRules") or []:
            if isinstance(r, dict) and r.get("at") == "document" and isinstance(r.get("orDeclaredAbsent"), str):
                names["absent"].add(r["context"])
                allow("absent:" + r["context"], {"enumRef": r["orDeclaredAbsent"]})
    enums = {k: sorted(v) for k, v in enums.items() if k not in free}
    enums["accessProtocol"] = sorted(vocabs.get("accessProtocolVocabulary", ()))
    enums.update(schema_enums())
    return {"interface": names["interface"] - set(DEDICATED), "product": names["product"] - {"coverage", "subjectType"},
            "absent": names["absent"], "contexts": contexts, "enums": enums}


def _in_vocabulary(vocab, attr, value, where):
    """A vocabulary value must be spelt as the vocabulary spells it: the validator compares exactly."""
    allowed = vocab["enums"].get(attr)
    for v in (value if isinstance(value, list) else [value]) if allowed is not None else ():
        _need(v in allowed, "%s %r is not in the vocabulary of %s (%s)" % (where, v, attr, ", ".join(allowed)))


def _selector(sel):
    return _text(sel) or isinstance(sel, dict) and set(sel) == {"bom-ref"} and _text(sel["bom-ref"])


def _keys(obj, allowed, where, hint=None):
    for k in obj:
        if k not in allowed:
            extra = (hint or {}).get(k)
            raise AnswerError("%s: unknown key %r%s; the keys are %s"
                              % (where, k, "; %s" % extra if extra else "",
                                 ", ".join(x for x in allowed if x != "$comment")))


def _check_references(refs, where, vocab):
    _need(isinstance(refs, list), "%s must be a list" % where)
    for i, r in enumerate(refs):
        at = "%s[%d]" % (where, i)
        _need(isinstance(r, dict), "%s must be an object" % at)
        _keys(r, REFERENCE_KEYS, at)
        for k in ("context", "type", "url"):
            _need(_text(r.get(k)), "%s.%s is required and must be a string" % (at, k))
        _need(r["context"] in vocab["contexts"], "%s.context %r is not a context the profiles name (%s)"
              % (at, r["context"], ", ".join(sorted(vocab["contexts"]))))
        _in_vocabulary(vocab, "referenceType", r["type"], "%s.type" % at)
        for k in ("accessProtocol", "comment"):
            _need(k not in r or _text(r[k]), "%s.%s must be a string" % (at, k))
        if "accessProtocol" in r:
            _in_vocabulary(vocab, "accessProtocol", r["accessProtocol"], "%s.accessProtocol" % at)
        _need("sha256" not in r or isinstance(r["sha256"], str) and SHA256.match(r["sha256"]),
              "%s.sha256 must be 64 hexadecimal digits" % at)


def _check_properties(props, allowed, where, vocab):
    _need(isinstance(props, dict), "%s must be an object" % where)
    for k, v in props.items():
        if k not in allowed:
            raise AnswerError("%s: %r is not an attribute the profiles name%s" % (
                where, k, "; give it as %s, not inside properties" % k if k in DEDICATED else ""))
        _need(_texts(v), "%s.%s must be a string or a list of strings" % (where, k))
        # The validator keeps one value per group attribute, so a second one would be lost.
        _need(isinstance(v, str) or k.count(":") != 2, "%s.%s must be a string: a group attribute has one value"
              % (where, k))
        _in_vocabulary(vocab, k, v, "%s.%s" % (where, k))


def check_answers(a, vocab):
    """Refuse malformed answers with a message, rather than fail part way through."""
    _need(isinstance(a, dict), "the answers file is not a JSON object")
    _keys(a, TOP_KEYS, "answers")
    _need("$comment" not in a or isinstance(a["$comment"], str), "$comment must be a string")
    who = a.get("producer")
    _need(isinstance(who, dict), "producer is required: {\"name\": who answers, \"timestamp\": when}; every "
          "statement the answers add is cited to it")
    _keys(who, PRODUCER_KEYS, "producer")
    for k, v in who.items():
        _need(_text(v), "producer.%s must be a non-empty string" % k)
    _need("name" in who, "producer.name is required: who answers")
    _need(is_date_time(who.get("timestamp", "")), "producer.timestamp is required: when the answers were given, as an "
          "RFC 3339 date-time that exists (2026-12-12T10:00:00Z)")
    subj = a.get("subject", {})
    _need(isinstance(subj, dict), "subject must be an object")
    _keys(subj, SUBJECT_KEYS, "subject",
          {"author": "who answers is producer.name (in CycloneDX 2.0 the role 'author' is the party that "
                     "created the subject)"})
    for k, v in subj.items():
        _need(_text(v), "subject.%s must be a non-empty string" % k)
    _need("type" not in subj or subj["type"] in V.SUBJECT_TYPES,
          "subject.type %r is not one of %s" % (subj.get("type"), ", ".join(V.SUBJECT_TYPES)))
    if "componentType" in subj:
        _in_vocabulary(vocab, "componentType", subj["componentType"], "subject.componentType")
    if "identifier" in subj:
        identifier_scheme(subj["identifier"])
    for key in ("lifecycleStage", "coverage"):
        _need(key not in a or _text(a[key]), "%s must be a string" % key)
    _need("lifecycleStage" not in a or a["lifecycleStage"] in STAGE_TO_PHASE,
          "lifecycleStage %r is not one of %s" % (a.get("lifecycleStage"), ", ".join(STAGE_TO_PHASE)))
    if "coverage" in a:
        _in_vocabulary(vocab, "coverage", a["coverage"], "coverage")
    absent = a.get("absent", {})
    _need(isinstance(absent, dict), "absent must be an object")
    for k, v in absent.items():
        _need(k in vocab["absent"], "absent: %r is not a kind the profiles let a document declare absent (%s)"
              % (k, ", ".join(sorted(vocab["absent"]))))
        _need(_text(v), "absent.%s must be a string: the reason" % k)
        _in_vocabulary(vocab, "absent:" + k, v, "absent.%s" % k)
    _check_properties(a.get("properties", {}), vocab["product"], "properties", vocab)
    _check_references(a.get("references", []), "references", vocab)
    faces = a.get("interfaces", [])
    _need(isinstance(faces, list), "interfaces must be a list")
    seen = set()
    for i, f in enumerate(faces):
        at = "interfaces[%d]" % i
        _need(isinstance(f, dict), "%s must be an object" % at)
        _keys(f, INTERFACE_KEYS, at)
        ref = f.get("bom-ref")
        _need(_text(ref) and not ref.startswith("urn:cdx:"), "%s: bom-ref is required" % at)
        at = "interface %r" % ref
        _need(ref not in seen, "two interface answers have the bom-ref %r" % ref)
        seen.add(ref)
        _need(_text(f.get("name")), "%s: name is required (CycloneDX 2.0 requires one)" % at)
        _need(_text(f.get("interfaceType")),
              "%s: interfaceType is required; an element is an interface only when its type is stated (I7)" % at)
        _in_vocabulary(vocab, "interfaceType", f["interfaceType"], "%s: interfaceType" % at)
        for key in ("protocol", "protocolVersion", "$comment"):
            _need(key not in f or _text(f[key]), "%s: %s must be a string" % (at, key))
        roles = f.get("endpointRoles")
        _need(roles is None or isinstance(roles, dict) and roles
              and all(ROLE.match(k) and _text(v) for k, v in roles.items()),
              "%s: endpointRoles must map each role (letters, digits, '.', '_', '-') to who holds it; "
              "leave it out when no role is known" % at)
        _need("scannerElement" not in f or _selector(f["scannerElement"]),
              "%s: scannerElement must be a name or {\"bom-ref\": ...}" % at)
        _need(isinstance(f.get("uses", []), list) and all(_selector(u) for u in f.get("uses", [])),
              "%s: uses must list names or {\"bom-ref\": ...}" % at)
        _check_properties(f.get("properties", {}), vocab["interface"], "%s: properties" % at, vocab)
        _check_references(f.get("references", []), "%s: references" % at, vocab)
    types = {f["interfaceType"] for f in faces}
    for kind in absent:
        _need(not (kind.endswith("-interface") and kind[:-len("-interface")] in types),
              "absent.%s contradicts the answers, which declare an interface of that type" % kind)
        _need(kind not in {r["context"] for r in a.get("references", [])},
              "absent.%s contradicts the answers, which give a reference of that context" % kind)


def identifier_scheme(ident):
    for prefix, scheme in (("pkg:", "purl"), ("cpe:", "cpe"),
                           ("tag:", {"name": "tag-uri", "description": "A tag URI (RFC 4151)."})):
        if ident.startswith(prefix):
            return scheme
    raise AnswerError("subject identifier %r is not a package URL (pkg:), a tag URI (tag:) or a "
                      "CPE (cpe:)" % ident)


# The scanner's document
def is_1x(scanner):
    return scanner.get("specVersion") != "2.0"


def flatten(items, keys=("components",)):
    """Every element of a component tree, nested ones included."""
    out = []
    for c in items or []:
        if isinstance(c, dict) and not ("ref" in c and len(c) <= 2):
            out.append(c)
            for k in keys:
                out += flatten(c.get(k), keys)
    return out


def elements_1x(scanner):
    return flatten((scanner.get("components") or []) + (scanner.get("services") or []), ("components", "services"))


def _list_of(value, kind, where):
    _need(isinstance(value, list) and all(isinstance(x, kind) for x in value),
          "the scanner's document is malformed: %s must be a list of %s"
          % (where, "strings" if kind is str else "objects"))


def _object(value, where):
    _need(isinstance(value, dict), "the scanner's document is malformed: %s must be an object" % where)


def check_structure(scanner):
    """Refuse a scanner document whose structure the converter reads has the wrong JSON types,
    rather than fail part way through or read a string as a list of characters: metadata and its
    lifecycles, the inventories, the element lists, each element's properties and cryptographic
    references, and the dependencies. This is not validation against a schema (schema_errors() is)."""
    one_x = is_1x(scanner)
    md = scanner.get("metadata", {})
    _object(md, "metadata")
    if "lifecycles" in md:
        _list_of(md["lifecycles"], dict, "metadata.lifecycles")
    if one_x:
        _object(md.get("component", {}), "metadata.component")
        tops, nested = [(k, scanner[k]) for k in ("components", "services") if k in scanner], ("components", "services")
    else:
        _list_of(scanner.get("inventories", []), dict, "inventories")
        tops, nested = [], ("components",)
        for i, inv in enumerate(scanner.get("inventories", [])):
            _object(inv.get("subject", {}), "inventories[%d].subject" % i)
            if "components" in inv:
                tops.append(("inventories[%d].components" % i, inv["components"]))

    def walk(items, where):
        _list_of(items, dict, where)
        for i, el in enumerate(items):
            at = "%s[%d]" % (where, i)
            if "properties" in el:
                _list_of(el["properties"], dict, at + ".properties")
            cp = el.get("cryptoProperties", {})
            _object(cp, at + ".cryptoProperties")
            for group, value in cp.items():
                if group.endswith("Properties"):
                    _object(value, "%s.cryptoProperties.%s" % (at, group))
                    if "relatedCryptographicAssets" in value:
                        _list_of(value["relatedCryptographicAssets"], dict,
                                 "%s.cryptoProperties.%s.relatedCryptographicAssets" % (at, group))
                        _need(all(isinstance(r.get("ref", ""), str) for r in value["relatedCryptographicAssets"]),
                              "the scanner's document is malformed: %s.cryptoProperties.%s.relatedCryptographicAssets"
                              " gives a ref that is not a string" % (at, group))
            if one_x:
                pp = cp.get("protocolProperties", {})
                if "cryptoRefArray" in pp:
                    _list_of(pp["cryptoRefArray"], str, at + ".cryptoProperties.protocolProperties.cryptoRefArray")
                for group, key in (("relatedCryptoMaterialProperties", "algorithmRef"),
                                   ("certificateProperties", "signatureAlgorithmRef"),
                                   ("certificateProperties", "subjectPublicKeyRef")):
                    value = cp.get(group, {}).get(key, "")
                    _need(isinstance(value, str), "the scanner's document is malformed: %s.cryptoProperties.%s.%s "
                          "must be a string" % (at, group, key))
                secured = cp.get("relatedCryptoMaterialProperties", {}).get("securedBy", {})
                _object(secured, at + ".cryptoProperties.relatedCryptoMaterialProperties.securedBy")
                _need(isinstance(secured.get("algorithmRef", ""), str), "the scanner's document is malformed: %s."
                      "cryptoProperties.relatedCryptoMaterialProperties.securedBy.algorithmRef must be a string" % at)
            for key in nested:
                if key in el:
                    walk(el[key], "%s.%s" % (at, key))

    for where, items in tops:
        walk(items, where)
    deps = scanner.get("dependencies", [])
    _list_of(deps, dict, "dependencies")
    for i, d in enumerate(deps):
        _need(isinstance(d.get("ref"), str), "the scanner's document is malformed: dependencies[%d].ref must be a "
              "string" % i)
        for key in ("dependsOn", "provides"):
            if key in d:
                _list_of(d[key], str, "dependencies[%d].%s" % (i, key))


def as_v2(scanner):
    """The scanner's document as cdx17_to_20.py converts it, with an inventory to add to."""
    _need(isinstance(scanner, dict), "the scanner's document is not a JSON object")
    _need(scanner.get("specVersion") in SPEC_VERSIONS,
          "the scanner's document is CycloneDX %r; 1.6, 1.7 or 2.0 is required" % (scanner.get("specVersion"),))
    _need(not V.newer_draft(scanner), "the scanner's document is refused: " + V.NEWER_DRAFT)
    check_structure(scanner)
    base = cdx17_to_20.convert(scanner)
    if not base.get("inventories"):
        base["inventories"] = [{"subject": {}, "components": []}]
    base["inventories"][0].setdefault("components", [])
    base["inventories"][0].setdefault("subject", {})
    return base


def all_refs(node):
    """Every value in a document that is a bom-ref or refers to one."""
    if isinstance(node, list):
        return [r for v in node for r in all_refs(v)]
    if not isinstance(node, dict):
        return []
    return [x for k, v in node.items() if k in REF_KEYS for x in (v if isinstance(v, list) else [v])
            if isinstance(x, str)] + [r for v in node.values() for r in all_refs(v)]


def check_unique_refs(scanner, base):
    """The elements an answer can name, and an interface depend on, must have distinct bom-refs."""
    elements = elements_1x(scanner) if is_1x(scanner) else flatten(base["inventories"][0]["components"])
    refs = [c.get("bom-ref") for c in elements if c.get("bom-ref")]
    dup = sorted({r for r in refs if refs.count(r) > 1})
    _need(not dup, "the scanner's document gives the bom-ref %s to more than one element; a reference "
          "must name one" % ", ".join(repr(d) for d in dup))


def find(entries, sel, what):
    """The one scanner element a selector names: a name, or {"bom-ref": ...}."""
    key, value = ("bom-ref", sel["bom-ref"]) if isinstance(sel, dict) else ("name", sel)
    hits = [c for c in entries if c.get(key) == value]
    label = "%s %r" % (key, value)
    if len(hits) != 1:
        raise AnswerError("%s: %s matches %d elements of the scanner's document; it must match exactly one%s"
                          % (what, label, len(hits), " (use {\"bom-ref\": ...})" if hits else ""))
    _need(hits[0].get("bom-ref"), "%s: the scanner element %s has no bom-ref, so nothing can refer to it"
          % (what, label))
    return hits[0]


def asset_type(el):
    return ((el or {}).get("cryptoProperties") or {}).get("assetType")


def related_refs(el):
    """The assets a protocol element relates, as the validator reads them."""
    pp = ((el or {}).get("cryptoProperties") or {}).get("protocolProperties") or {}
    return [r["ref"] for r in pp.get("relatedCryptographicAssets", []) or [] if isinstance(r, dict) and r.get("ref")]


def reading(doc, ref):
    """{fact: value}: every fact the validator reads for the interface element ref, taken from
    validate_cbom.py extract_interfaces() rather than from a list kept here: every attribute, its
    'unknown' markers (disclosure:<attribute>) and group entries (<group>:<key>:<attribute>)."""
    for iface in V.extract_interfaces(doc):
        if iface["_element"].get("bom-ref") != ref:
            continue
        out = {k: v for k, v in iface.items() if not k.startswith("_") and k not in NOT_FACTS and V.present(v)}
        out.update({"disclosure:" + k: v for k, v in iface["_disclosure"].items()})
        for prefix, groups in (("", iface["_groups"]), ("disclosure:", iface["_groupMarkers"])):
            for group, entries in groups.items():
                for key, attrs in entries.items():
                    out.update({"%s%s:%s:%s" % (prefix, group, key, a): v for a, v in attrs.items()})
        return out
    return {}


def scanner_reading(base, el):
    """What the validator reads from a scanner element, were it the interface itself."""
    probe = copy.deepcopy(base)
    target = next(c for c in flatten(probe["inventories"][0]["components"]) if c.get("bom-ref") == el["bom-ref"])
    target.setdefault("properties", []).append({"name": P + "interfaceType", "value": "probe"})
    found = reading(probe, el["bom-ref"])
    found.pop("disclosure:interfaceType", None)  # the type is always the producer's answer
    stated = {p.get("name") for p in el.get("properties") or []}
    for key, names in offered(base, el).items():
        if names and P + key not in stated and "disclosure:" + key not in found:
            found[key] = V._unique((found.get(key) or []) + names)
    return found


def offered(base, el):
    """The algorithms the element's cipher suites link to (cipherSuites[].algorithms), as what the interface can
    offer. The validator reads a suite's TLS groups and signature schemes and not these links; no suite says what is
    in use (mapping-cyclonedx-spdx.md, "Supported and in use"). A suite that gives its own groups or schemes is
    not read for its links to the same kind."""
    suites = ((el.get("cryptoProperties") or {}).get("protocolProperties") or {}).get("cipherSuites") or []

    def links(own):
        return [r for s in suites if isinstance(s, dict) and not s.get(own)
                for r in s.get("algorithms") or [] if isinstance(r, str)]
    comps = {c.get("bom-ref"): c for c in flatten(base["inventories"][0]["components"])}
    parts = {d.get("ref"): d.get("dependsOn", []) or [] for d in base.get("dependencies", []) or []}
    return {"keyExchangeSupported": V._algorithms(links("tlsGroups"), comps, V.KEX_PRIMS, parts),
            "authenticationSupported": V._algorithms(links("tlsSignatureSchemes"), comps, V.SIG_PRIMS)}


def drop_type_marker(doc, ref):
    """Remove the marker that declares the interface type of the element ref unknown or withheld; return
    whether there was one. The answered interface states the type, and the validator would otherwise read
    the scanner's element as a second interface, whose type nobody can supply."""
    el = next(c for c in flatten(doc["inventories"][0]["components"]) if c.get("bom-ref") == ref)
    kept = [p for p in el.get("properties") or [] if p.get("name") != P + "disclosure:interfaceType"]
    if len(kept) == len(el.get("properties") or []):
        return False
    if kept:
        el["properties"] = kept
    else:
        del el["properties"]
    return True


def prop(name, value):
    return {"name": P + name, "value": value}


def add_properties(el, values):
    """Write attributes as profile properties (a list becomes a repeated property); return the index of
    each property written, by attribute."""
    props = el.setdefault("properties", [])
    at = {}
    for name, value in values.items():
        for v in value if isinstance(value, list) else [value]:
            if not isinstance(v, str):
                raise RuntimeError("%s would be written as %r, not a string" % (name, v))
            at.setdefault(name, []).append(len(props))
            props.append(prop(name, v))
    return at


def external_reference(r):
    """A reference the producer names: its context kind becomes pkic:profile:context."""
    ref = {k: r[k] for k in ("type", "url", "comment") if k in r}
    ref["properties"] = [prop("context", r["context"])]
    if r.get("accessProtocol"):
        ref["properties"].append(prop("accessProtocol", r["accessProtocol"]))
    if r.get("sha256"):
        ref["hashes"] = [{"alg": "SHA-256", "content": r["sha256"].lower()}]
    return ref


class Citations:
    """Who supplied each value the converter adds, grouped into CycloneDX 2.0 citations."""

    def __init__(self):
        self.groups = {}

    def add(self, key, pointer, party, note):
        self.groups.setdefault(key, {"pointers": [], "attributedTo": party, "note": note})["pointers"].append(pointer)

    def write(self, bom, producer_time, scanner_time):
        for g in self.groups.values():
            note = g["note"] + "."
            scan = g["attributedTo"] == SCANNER_REF
            if scan and not scanner_time:
                note += " The scanner's document has no timestamp; this is when the attribution was made."
            bom.setdefault("citations", []).append({"pointers": g["pointers"], "attributedTo": g["attributedTo"],
                                                    "timestamp": scanner_time if scan and scanner_time
                                                    else producer_time, "note": note})


def scanner_party(bom):
    """party:scanner, the system that wrote the scanner's document, labelled with the first entry of
    metadata.tools, or with no label when there is none. Nothing else is read as its name."""
    tools = (bom.get("metadata") or {}).get("tools")
    if isinstance(tools, dict):
        tools = (tools.get("components") or []) + (tools.get("services") or [])
    tool = next((t for t in tools or [] if isinstance(t, dict)), {})
    label = " ".join(x for x in (tool.get("name"), tool.get("version")) if _text(x))
    bom["inventories"][0]["subject"].setdefault("parties", []).append(
        {"bom-ref": SCANNER_REF, "roles": [{"role": "asserter"}], "system": {"label": label} if label else {}})
    return label


# The subject
def _agree(answer, found, what):
    if not same(answer, found):
        raise AnswerError("%s %r contradicts the scanner's document, which gives %r" % (what, answer, found))


def set_subject(bom, answers, cites, notes):
    inv = bom["inventories"][0]
    a = answers.get("subject") or {}
    subj = inv["subject"]
    _need("ref" not in subj, "the scanner's subject is a reference to another element; this is not supported")
    at = "/inventories/0/subject"
    said = lambda pointer: cites.add("subject", pointer, PRODUCER_REF,  # noqa: E731
                                     "Stated by the producer in the answers file, about the subject and the document")
    for key, field in (("componentType", "type"), ("name", "name"), ("version", "version")):
        if a.get(key) and subj.get(field):
            _agree(a[key], subj[field], "subject.%s" % key)
        elif a.get(key):
            subj[field] = a[key]
            said("%s/%s" % (at, field))
    _need(subj.get("type") and subj.get("name"),
          "the scanner's document names no subject (no type and name), so subject.componentType and "
          "subject.name are required (CycloneDX 2.0 requires both)")
    parties = subj.setdefault("parties", [])
    parties.append({"bom-ref": PRODUCER_REF, "roles": [{"role": "asserter"}],
                    "organization": {"name": answers["producer"]["name"]}})
    if a.get("supplier"):
        found = V.authorship(bom, subj)["supplier"]
        if found:
            _agree(a["supplier"], found, "subject.supplier")
        else:
            parties.append(cdx17_to_20.party(SUPPLIER_REF, "supplier", {"name": a["supplier"]}))
            said("%s/parties/%d" % (at, len(parties) - 1))

    if a.get("identifier"):
        scheme = identifier_scheme(a["identifier"])
        name = scheme if isinstance(scheme, str) else scheme["name"]
        have = [v for s, v in V.identities(subj) if s == name]
        if have and not any(same(a["identifier"], v) for v in have):
            raise AnswerError("subject.identifier %r contradicts the scanner's document, which gives %s"
                              % (a["identifier"], show(have)))
        if not have:
            ids = subj.setdefault("identifiers", [])
            ids.append({"party": PRODUCER_REF, "identities": [{"scheme": scheme, "value": a["identifier"]}]})
            said("%s/identifiers/%d" % (at, len(ids) - 1))
    elif not V.identities(subj):
        notes.append("subject identifier not answered (P3 will fail)")

    # Product facts the scanner's document already gives (properties, or a composition read as coverage).
    found = V.extract_product(bom)["attrs"]
    values = {}
    for key, value in (("subjectType", a.get("type")), ("coverage", answers.get("coverage"))) + \
            tuple(sorted((answers.get("properties") or {}).items())) + \
            tuple(sorted(("absent:" + k, v) for k, v in (answers.get("absent") or {}).items())):
        if value is None:
            continue
        if V.present(found.get(key)):
            _agree(value, found[key], key)
        else:
            values[key] = value
    for indexes in add_properties(subj, values).values():
        for i in indexes:
            said("%s/properties/%d/value" % (at, i))
    if not a.get("type") and not V.present(found.get("subjectType")):
        notes.append("subject type not answered (P5 will fail)")
    if not answers.get("coverage") and not V.present(found.get("coverage")):
        add_properties(subj, {"disclosure:coverage": "unknown"})
        notes.append("coverage not answered: recorded as unknown (P4 will fail)")
    carried = {V.ref_props(r).get("context") for r in (bom.get("externalReferences") or []) +
               (subj.get("externalReferences") or [])}
    for kind in answers.get("absent") or {}:
        _need(kind not in carried, "absent.%s contradicts the scanner's document, which gives a reference of that "
              "context" % kind)
    for r in answers.get("references") or []:
        refs = bom.setdefault("externalReferences", [])
        refs.append(external_reference(r))
        said("/externalReferences/%d" % (len(refs) - 1))

    md = bom.setdefault("metadata", {})
    phases = [x.get("phase") for x in md.get("lifecycles", []) or [] if isinstance(x, dict) and x.get("phase")]
    stages = list(dict.fromkeys(s for s in (V.PHASE_TO_STAGE.get(p) for p in phases) if s))
    stage = answers.get("lifecycleStage")
    if stage and phases:
        if stage not in stages:
            raise AnswerError("lifecycleStage %r contradicts the scanner's document, whose lifecycle phase %s "
                              "is read as %s" % (stage, show(phases), show(stages) or "no stage"))
    elif stage:
        md.setdefault("lifecycles", []).append({"phase": STAGE_TO_PHASE[stage]})
        said("/metadata/lifecycles/%d" % (len(md["lifecycles"]) - 1))
    elif not phases:
        notes.append("lifecycle stage not answered, and the scanner gave none (P6 will fail)")


# The interfaces
def resolve(entries, answer, taken):
    """Resolve an interface answer's selectors against the scanner's document."""
    ref = answer["bom-ref"]
    _need(ref not in taken | set(OWN_REFS), "interface %r: the scanner's document already uses or refers to this "
          "bom-ref, or the converter uses it; choose another" % ref)
    el = None
    if "scannerElement" in answer:
        el = find(entries, answer["scannerElement"], "interface %r scannerElement" % ref)
        _need(asset_type(el) == "protocol", "interface %r: scannerElement %r is not a protocol element (its assetType "
              "is %r); an interface is written over the protocol it speaks" % (ref, el.get("name"), asset_type(el)))
        _need(not any(p.get("name") == P + "interfaceType" for p in el.get("properties", []) or []),
              "interface %r: scannerElement %r already declares itself an interface" % (ref, el.get("name")))
    used = []
    for sel in answer.get("uses") or []:
        target = find(entries, sel, "interface %r uses" % ref)
        _need(asset_type(target) != "protocol", "interface %r: uses names the protocol element %r; the protocol an "
              "interface speaks is its scannerElement" % (ref, target.get("name")))
        used.append(target["bom-ref"])
    return el, used


def _stated(answer):
    stated = dict(answer.get("properties") or {})
    stated.update({k: answer[k] for k in ("protocol", "protocolVersion") if k in answer})
    stated.update({"endpointRole:" + role: who for role, who in (answer.get("endpointRoles") or {}).items()})
    return stated


def set_interface(bom, base, answer, el, used, cites, notes):
    """Write one interface as a new element; return (element, what is cited to the scan: its dependencies
    and the facts carried from the scanner element)."""
    ref = answer["bom-ref"]
    found = scanner_reading(base, el) if el is not None else {}
    stated = _stated(answer)
    # What the scanner's element declares unknown, the producer's answer fills; the marker is not carried.
    for key in sorted(stated):
        if found.get("disclosure:" + key) == "unknown":
            del found["disclosure:" + key]
            notes.append("%s: %s, which the scanner's element %r declares unknown, is the producer's answer"
                         % (ref, key, el.get("name")))
    comps = bom["inventories"][0]["components"]
    at = "/inventories/0/components/%d" % len(comps)
    new = {"type": "service", "bom-ref": ref, "name": answer["name"]}
    comps.append(new)
    producer_note = ("The interface %r as the producer answered it: its name, type and roles, the scanner elements "
                     "it is linked to, and the values it states" % ref)
    said = lambda pointer: cites.add(("producer", ref), pointer, PRODUCER_REF, producer_note)  # noqa: E731
    said(at + "/name")
    for i in add_properties(new, {"interfaceType": answer["interfaceType"]})["interfaceType"]:
        said("%s/properties/%d/value" % (at, i))

    # 1. The scanner element (the producer's choice) and the assets the scanner related to it (the scan's).
    deps = bom.setdefault("dependencies", [])
    scanned = list(dict.fromkeys(related_refs(el)))
    entry = {"ref": ref, "dependsOn": list(dict.fromkeys(([el["bom-ref"]] if el is not None else []) + scanned))}
    dat = "/dependencies/%d" % len(deps)
    deps.append(entry)
    scanner_note = ("Values of the interface %r that the converter took from the scanner's element %r and the "
                    "assets the scanner relates to it, as read from the scanner's element"
                    % (ref, (el or {}).get("bom-ref")))
    took = lambda pointer: cites.add(("scanner", ref), pointer, SCANNER_REF, scanner_note)  # noqa: E731
    if el is not None:
        said("%s/dependsOn/0" % dat)
        for target in scanned:
            took("%s/dependsOn/%d" % (dat, entry["dependsOn"].index(target)))
    from_scan = list(entry["dependsOn"])

    # 2. What the validator reads from the scanner element and not yet from the new one is written on it.
    now = reading(bom, ref)
    carried = {k: v for k, v in sorted(found.items()) if not (V.present(now.get(k)) and same(now[k], v))}
    for key, indexes in add_properties(new, carried).items():
        for i in indexes:
            took("%s/properties/%d/value" % (at, i))

    # 3. The producer's links.
    for target in used:
        if target not in entry["dependsOn"]:
            entry["dependsOn"].append(target)
            said("%s/dependsOn/%d" % (dat, len(entry["dependsOn"]) - 1))
    if not entry["dependsOn"]:
        deps.pop()

    # 4. A stated value must agree with what the validator already reads for the new element.
    linked = reading(bom, ref)
    phases = [x.get("phase") for x in (bom.get("metadata") or {}).get("lifecycles") or [] if isinstance(x, dict)]
    for key in sorted(stated):
        if V.present(found.get("disclosure:" + key)):
            raise AnswerError("interface %r: %s %s contradicts the scanner, whose element %r declares it %r"
                              % (ref, key, show(stated[key]), el.get("name"), found["disclosure:" + key]))
        if not V.present(linked.get(key)):
            continue
        if key == "lifecycleStage" and phases:
            source = "the document's lifecycle phase %s" % show(phases)
        elif key in found and same(linked[key], found[key]):
            source = "the scanner's element %r" % el.get("name")
        else:
            source = "the assets it is linked to"
        _need(same(stated[key], linked[key]), "interface %r: %s %s contradicts %s, which gives %s"
              % (ref, key, show(stated[key]), source, show(linked[key])))
        notes.append("%s: %s agrees with %s" % (ref, key, source))
        del stated[key]
    for key, indexes in add_properties(new, {k: stated[k] for k in sorted(stated)}).items():
        for i in indexes:
            said("%s/properties/%d/value" % (at, i))
    for r in answer.get("references") or []:
        new.setdefault("externalReferences", []).append(external_reference(r))
        said("%s/externalReferences/%d" % (at, len(new["externalReferences"]) - 1))

    # 5. The producer's links may add to a fact read from the scanner element, never change it.
    final = reading(bom, ref)
    for key, value in sorted(found.items()):
        if V.present(final.get(key)) and same(final[key], value):
            continue
        _need(key in LINKED and V.present(final.get(key)) and _norm(value) <= _norm(final[key]),
              "interface %r: the scanner elements in uses change %s, which the validator reads from the scanner's "
              "element %r as %s, to %s; link only what the interface uses over that element"
              % (ref, key, el.get("name"), show(value), show(final.get(key))))

    # 6. A combiner the interface is linked to that the validator does not read: it reads a combiner as key
    #    exchange when an algorithm the combiner depends on directly is one, and as nothing else.
    by_ref = {c.get("bom-ref"): c for c in flatten(base["inventories"][0]["components"])}
    parts = {d.get("ref"): d.get("dependsOn", []) or [] for d in deps}
    for target in entry["dependsOn"]:
        c = by_ref.get(target)
        if V._primitive(c) == "combiner" and not any(
                isinstance(d, str) and V._primitive(by_ref.get(d)) in V.KEX_PRIMS for d in parts.get(target, [])):
            notes.append("%s: %r is a combiner that depends directly on no key-exchange algorithm; validate_cbom.py "
                         "reads a combiner only as key exchange, from the algorithms it depends on directly, so what "
                         "it combines (for encryption or a signature, or through another combiner) is not read"
                         % (ref, c.get("name")))
    return new, (from_scan, carried)


def scan_facts(bom, ref, from_scan):
    """{fact: 'scan' or 'scan + producer'}: the facts the validator reads for an interface from what is
    cited to the scan (its scanner element, the assets the scanner relates to it, the values carried
    from it); 'scan + producer' when the producer's links add values to the fact. A fact only the
    producer gives is not one of them."""
    deps, carried = from_scan

    def read(depends, keep):
        probe = copy.deepcopy(bom)
        probe["dependencies"] = [d for d in probe.get("dependencies", []) if d.get("ref") != ref] + \
            ([{"ref": ref, "dependsOn": depends}] if depends else [])
        el = next(c for c in probe["inventories"][0]["components"] if c.get("bom-ref") == ref)
        el["properties"] = [p for p in el["properties"] if p["name"] == P + "interfaceType" or p["name"][len(P):] in keep]
        return reading(probe, ref)

    alone, scan, full = read([], ()), read(deps, carried), reading(bom, ref)
    return {k: "scan" if same(full.get(k), v) else "scan + producer"
            for k, v in sorted(scan.items()) if not (k in alone and same(alone[k], v))}


def mark_unknown(bom, profile, written, notes):
    """Record as 'unknown' each applicable MUST or SHOULD interface fact nobody supplied."""
    for iface in V.extract_interfaces(bom):
        el = iface["_element"]
        if not any(el is w for w in written):
            continue
        missing = []
        for rule in profile.get("interfaceRules", []):
            attr = rule.get("attribute")
            if rule.get("level") not in MARKED_LEVELS or attr == "interfaceType" or attr in missing:
                continue
            if V.condition_holds(rule, iface)[0] and not V.present(iface.get(attr)) and attr not in iface["_disclosure"]:
                missing.append(attr)
        for attr in missing:
            el["properties"].append(prop("disclosure:" + attr, "unknown"))
        if missing:
            notes.append("%s: recorded as unknown: %s" % (el.get("bom-ref"), ", ".join(missing)))


# The document
def new_identity(bom, scanner, digests, notes):
    """The output is a new document, named by its inputs; it points to the scanner's by BOM-Link and hash."""
    name = "urn:pkic:scanner_to_profile:%s:%s:%s" % (digests["scanner"], digests["answers"], digests["profile"])
    bom["serialNumber"] = "urn:uuid:%s" % uuid.uuid5(uuid.NAMESPACE_URL, name)
    bom["version"] = 1
    serial, version = scanner.get("serialNumber"), scanner.get("version", 1)
    if isinstance(serial, str) and re.match(r"^urn:uuid:[0-9a-f-]{36}$", serial) and \
            isinstance(version, int) and version >= 1:
        bom.setdefault("externalReferences", []).append({
            "type": "bom", "url": "urn:cdx:%s/%d" % (serial[len("urn:uuid:"):], version),
            "comment": "The scanner's CBOM this document was converted from.",
            "hashes": [{"alg": "SHA-256", "content": digests["scanner"]}]})
    else:
        notes.append("the scanner's document has no usable serialNumber and version, so the output cannot "
                     "point to it by BOM-Link; its SHA-256 is %s" % digests["scanner"])


# Where the converter may add to what the scanner wrote: lists it may append to, and keys it may add.
APPEND = {("externalReferences",), ("dependencies",), ("citations",), ("metadata", "lifecycles"),
          ("inventories", 0, "components"), ("inventories", 0, "subject", "parties"),
          ("inventories", 0, "subject", "identifiers"), ("inventories", 0, "subject", "properties")}
NEW_KEYS = {(): {"serialNumber", "version", "externalReferences", "dependencies", "citations", "metadata"},
            ("metadata",): {"lifecycles"},
            ("inventories", 0, "subject"): {"type", "name", "version", "parties", "identifiers", "properties"}}
OWN = {("serialNumber",), ("version",)}


def extends(before, after, path=()):
    """True when after is before with additions only where APPEND and NEW_KEYS allow them."""
    if path in OWN:
        return True
    if isinstance(before, dict):
        if not isinstance(after, dict) or set(after) - set(before) - NEW_KEYS.get(path, set()):
            return False
        return all(k in after and extends(before[k], after[k], path + (k,)) for k in before)
    if isinstance(before, list):
        if not isinstance(after, list):
            return False
        if path in APPEND:
            return after[:len(before)] == before
        return len(after) == len(before) and all(extends(b, a, path + (i,)) for i, (b, a) in
                                                 enumerate(zip(before, after)))
    return before == after and type(before) is type(after)


def schema_errors(bom):
    """Errors against the pinned CycloneDX 2.0 schema, or None when it cannot be checked here."""
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        return None
    if not os.path.isdir(SCHEMA_DIR):
        return None
    reg = Registry()
    for name in ("cryptography-defs.schema.json", "behavior-taxonomy.schema.json", "spdx.schema.json"):
        with open(os.path.join(SCHEMA_DIR, name), encoding="utf-8") as fh:
            reg = reg.with_resource("https://cyclonedx.org/schema/" + name, Resource.from_contents(json.load(fh)))
    with open(os.path.join(SCHEMA_DIR, "cyclonedx-2.0-bundled.schema.json"), encoding="utf-8") as fh:
        schema = json.load(fh)
    errors = sorted(Draft202012Validator(schema, registry=reg).iter_errors(bom), key=lambda e: list(e.absolute_path))
    return ["/%s: %s" % ("/".join(map(str, e.absolute_path)), e.message[:200]) for e in errors]


def convert(scanner, answers, profile, vocab, digests, state):
    """Return (document, notes, {interface: facts from the scan}). state["input"] says whether the scanner's
    document was found valid against the schema, for the message on an internal error."""
    base = as_v2(scanner)
    check_answers(answers, vocab)
    notes = cdx17_to_20.name_evidence_report(scanner)
    # The answers may supply the subject's type and name, so the scanner's document is checked without them.
    probe = copy.deepcopy(base)
    for key in ("type", "name"):
        probe["inventories"][0]["subject"].setdefault(key, "application" if key == "type" else "-")
    errors = schema_errors(probe)
    _need(not errors, "the scanner's document%s is not valid CycloneDX 2.0 (%d error(s)): %s" % (
        ", as cdx17_to_20.py converts it," if is_1x(scanner) else "", len(errors or ()), "; ".join((errors or [])[:3])))
    state["input"] = "valid" if errors is not None else "unchecked"
    check_unique_refs(scanner, base)
    taken = set(all_refs(base))
    for own in OWN_REFS:
        _need(own not in taken, "the bom-ref %r is already used in the scanner's document" % own)
    entries = flatten(base["inventories"][0]["components"])

    # Every selector is resolved against the scanner's document before anything is added.
    plans = [(answer,) + resolve(entries, answer, taken) for answer in answers.get("interfaces") or []]

    bom = copy.deepcopy(base)
    cites = Citations()
    set_subject(bom, answers, cites, notes)
    if not plans:
        notes.append("no interfaces answered (P1 will fail unless the scan declares one)")
    written = [set_interface(bom, base, answer, el, used, cites, notes) for answer, el, used in plans]
    if not any(a["interfaceType"] == "management" for a, _e, _u in plans) \
            and "management-interface" not in (answers.get("absent") or {}):
        notes.append("no management interface answered and no reason for its absence (P2 will fail)")
    mark_unknown(bom, profile, [w for w, _s in written], notes)
    from_scan = {w["bom-ref"]: scan_facts(bom, w["bom-ref"], s) for w, s in written}
    new_identity(bom, scanner, digests, notes)
    if any(g["attributedTo"] == SCANNER_REF for g in cites.groups.values()):
        label = scanner_party(bom)
        notes.append("values taken from the scan are cited to %s, %s" % (
            SCANNER_REF, "labelled %r from metadata.tools" % label if label else "a system the document does not name"))
    cites.write(bom, answers["producer"]["timestamp"], (bom.get("metadata") or {}).get("timestamp"))
    # The one thing removed from what the scanner wrote: the type marker of an element the answers type.
    expected = copy.deepcopy(base)
    for ref in dict.fromkeys(el["bom-ref"] for _a, el, _u in plans if el is not None):
        if drop_type_marker(bom, ref):
            drop_type_marker(expected, ref)
            notes.append("%s: the scanner's element does not disclose its interface type; the producer's answer "
                         "states it, and the marker is removed from the element" % ref)
    if not extends(expected, bom):
        raise RuntimeError("the converter changed what the scanner wrote")
    linked = {t for d in bom.get("dependencies", []) if d.get("ref") in from_scan for t in d.get("dependsOn") or []}
    rest = [c for c in entries if c.get("cryptoProperties") and c.get("bom-ref") not in linked]
    if rest:
        notes.append("%d scanner element(s) are not linked to any declared interface and stay as inventory" % len(rest))
    return bom, notes, from_scan


def evaluate(out_path, profile_path, as_json, notes, from_scan, checked):
    """Run the validator on the written document and print its report with the converter's findings."""
    none = bool(from_scan) and not any(from_scan.values())
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = V.main(["validate_cbom.py", out_path, profile_path] + (["--json"] if as_json else []))
    text = buf.getvalue()
    if as_json:
        try:
            rep = json.loads(text)
        except ValueError:
            sys.stdout.write(text)
            return rc
        rep["converter"] = {"factsFromScan": from_scan, "noScanFacts": none, "schemaChecked": checked, "notes": notes}
        print(json.dumps(rep, indent=2))
        return rc
    facts = "; ".join("%s: %s" % (ref, ", ".join(k if how == "scan" else "%s (%s)" % (k, how) for k, how in f.items())
                                  or "none") for ref, f in from_scan.items())
    summary = ("\n          from the scan: nothing; every interface fact is the producer's answer" if none else
               "\n          from the scan: %s" % facts if from_scan else "")
    sys.stdout.write(re.sub(r"(?m)^(VERDICT : [A-Z][A-Z ]*[A-Z])(.*)$", lambda m: m.group(1) + (
        "" if checked else " (schema not checked)") + m.group(2) + summary, text, count=1))
    return rc


def main(argv):
    args, profile_path, as_json = list(argv[1:]), DEFAULT_PROFILE, "--json" in argv
    args = [a for a in args if a != "--json"]
    if "--profile" in args[:-1]:
        profile_path = args.pop(args.index("--profile") + 1)
        args.remove("--profile")
    if len(args) != 3:
        print(__doc__)
        return 2
    scanner_path, answers_path, out_path = args
    raw, data = {}, {}
    try:
        for key, path in (("scanner", scanner_path), ("answers", answers_path), ("profile", profile_path)):
            with open(path, "rb") as fh:
                raw[key] = fh.read()
            data[key] = V.load_profile(path)[0] if key == "profile" else load_json(raw[key])
    except V.ProfileError as err:
        print("PROFILE ERROR: %s" % err, file=sys.stderr)
        return 3
    except (OSError, ValueError) as err:
        print("cannot read the %s: %s" % (key, err), file=sys.stderr)
        return 2
    digests = {k: hashlib.sha256(v).hexdigest() for k, v in raw.items()}
    state = {}
    try:
        bom, notes, from_scan = convert(data["scanner"], data["answers"], data["profile"], vocabulary(data["profile"]),
                                        digests, state)
        errors = schema_errors(bom)
    except AnswerError as err:
        print("INPUT: %s" % err, file=sys.stderr)
        return 2
    except Exception:  # noqa: BLE001 - reported for what it is, not as a finding about the inputs
        print("%s\n%s" % ("INTERNAL ERROR in scanner_to_profile.py: the scanner's document is valid CycloneDX 2.0, so "
                          "this is a defect of the converter:" if state.get("input") == "valid" else
                          "ERROR: scanner_to_profile.py could not process the inputs. The scanner's document was not "
                          "checked against the CycloneDX 2.0 schema, so it may be malformed; if it is valid, this is "
                          "a defect of the converter:", traceback.format_exc()), file=sys.stderr)
        return 2
    if errors:
        print("OUTPUT: the converted document is not valid CycloneDX 2.0, so it is not written (%d error(s)):"
              % len(errors), file=sys.stderr)
        for e in errors[:5]:
            print("  %s" % e, file=sys.stderr)
        return 2
    if errors is None:
        notes.append("neither the scanner's document nor the output was checked against the CycloneDX 2.0 schema "
                     "(that needs jsonschema 4.18 or later with referencing)")
    partial = out_path + ".partial"
    try:
        with open(partial, "w", encoding="utf-8") as fh:
            json.dump(bom, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        os.replace(partial, out_path)
    except OSError as err:
        if os.path.exists(partial):
            os.remove(partial)
        print("cannot write output: %s" % err, file=sys.stderr)
        return 2
    print("converted %s (sha256 %s...) with %s -> %s" % (os.path.basename(scanner_path), digests["scanner"][:12],
                                                       os.path.basename(answers_path), out_path), file=sys.stderr)
    for n in notes:
        print("  note: %s" % n, file=sys.stderr)
    return evaluate(out_path, profile_path, as_json, notes, from_scan, errors is not None)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
