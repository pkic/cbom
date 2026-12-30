#!/usr/bin/env python3
"""Write the CBOMs of a real example from its facts.yml, and check them against the profiles.

    python3 drafts/real-example-kit/build.py drafts/<your-example>
    python3 drafts/real-example-kit/build.py --check drafts/<your-example>    (change nothing; fail if out of date)

You do not need to change this file to add an example. README.md explains facts.yml. Needs PyYAML.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import uuid

import yaml

KIT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(KIT))
M = os.path.join(ROOT, "docs", "methodology")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from state_once import state_once  # noqa: E402

P = "pkic:profile:"
WG = {"name": "PKI Consortium CBOM Profiles Working Group (worked example)", "url": "https://pkic.org"}
PURPOSES = ["key-establishment", "encryption", "entity-authentication", "data-integrity", "key-derivation",
            "non-repudiation", "key-protection"]
OPEN = ["committed", "planned", "under-evaluation", "not-planned"]
CHANNEL = ["key-establishment", "encryption", "entity-authentication", "data-integrity", "key-derivation"]
SYMMETRIC = ["encryption", "data-integrity", "key-derivation"]
# The two cases that need no list of purposes. A purpose that is not named does not arise at the interface.
CAPABLE = {"tls": {p: "no-change-needed" if p in SYMMETRIC else "available" for p in CHANNEL},
           "unprotected": {p: "not-planned" for p in CHANNEL}}
GROUP = {"X25519": "x25519", "X448": "x448", "prime256v1": "secp256r1", "P-256": "secp256r1", "P-384": "secp384r1",
         "P-521": "secp521r1"}
PROFILES = {"product": ["interface-enumeration", "interface-disclosure", "pqc-migration", "pqc-migration-extended",
                        "procurement"],
            "configured": ["deployment-disclosure"], "observed": ["deployment-disclosure"]}
# The keys that each part of facts.yml may have. A misspelt key is an error, not a silent omission.
KEYS = {
    "facts.yml": "written author serials product library interface-defaults interfaces references deployment evidence configurations "
                 "configured observed lists",
    "product": "id name version purl licence description supplier subject comment sbom-comment",
    "library": "id name version purl provides",
    "deployment": "id name description tag",
    "configured": "comment when source source-comment product-comment subject interfaces provides",
    "observed": "comment when source source-comment product-comment configured-comment subject interfaces"}


class Problem(Exception):
    pass


def need(where, obj, *keys):
    for k in keys:
        if obj.get(k) in (None, ""):
            raise Problem("%s needs '%s'" % (where, k))


def known(where, obj):
    for k in obj:
        if k not in KEYS[where].split():
            raise Problem("%s: unknown key '%s'. Known keys: %s" % (where, k, KEYS[where]))


def aslist(v):
    return v if isinstance(v, list) else [v]


# --------------------------------------------------------- values from evidence ---
def aead(suite):
    """The cipher of a suite with AES-GCM or ChaCha20-Poly1305. Any other suite keeps its own name."""
    if "CHACHA20" in suite:
        return "ChaCha20-Poly1305"
    m = re.search(r"AES[_-]?(128|256)[_-]GCM", suite)
    return "AES-%s-GCM" % m[1] if m else suite


def unique(values):
    return list(dict.fromkeys(values))


def seen(evidence, what):
    """What the measured connections negotiated, in order and without repeats. Refused connections do not count."""
    rows = [r for r in evidence.get("passiveCapture") or evidence.get("connections") or [] if "group" in r]
    if what == "groups":
        return unique(GROUP.get(r["group"], r["group"]) for r in rows)
    if what == "versions":
        return sorted(unique(r["version"] for r in rows))
    return unique(aead(r["cipherSuite"]) for r in rows)


def accepted_ciphers(suites):
    """TLS 1.3 ciphers, then the TLS 1.2 suites that use neither AES-GCM nor ChaCha20-Poly1305."""
    return [aead(x) for x in suites.get("1.3", [])] + [x for x in suites.get("1.2", []) if aead(x) == x]


FILTERS = {
    "groups": lambda v: [GROUP.get(g, g) for g in (v.split(":") if isinstance(v, str) else v)],
    "ciphers": accepted_ciphers,
    "seen-groups": lambda e: seen(e, "groups"),
    "seen-versions": lambda e: seen(e, "versions"),
    "seen-ciphers": lambda e: seen(e, "ciphers")}


def fill(value, names):
    """Replace ${name.path} and ${name.path | filter}. A value that is only a reference keeps its type."""
    if isinstance(value, list):
        return [x for v in value for x in aslist(fill(v, names))]
    if isinstance(value, dict):
        return {k: fill(v, names) for k, v in value.items()}
    if not isinstance(value, str):
        return value

    def look(m):
        path, _, flt = (x.strip() for x in m[1].partition("|"))
        v = names
        for step in path.split("."):
            try:
                v = v[int(step)] if isinstance(v, list) else v[step]
            except (KeyError, IndexError, ValueError, TypeError):
                raise Problem("${%s}: '%s' is not there" % (m[1], step))
        if flt.startswith("each "):
            return unique(r[flt[5:].strip()] for r in v if flt[5:].strip() in r)
        if flt:
            if flt not in FILTERS:
                raise Problem("${%s}: unknown filter. Known filters: each <field>, %s" % (m[1], ", ".join(FILTERS)))
            v = FILTERS[flt](v)
        return v
    whole = re.fullmatch(r"\$\{([^}]+)\}", value)
    return look(whole) if whole else re.sub(r"\$\{([^}]+)\}", lambda m: str(look(m)), value)


# ---------------------------------------------------------------- CycloneDX parts ---
def props(pairs):
    return [{"name": P + k, "value": str(one)} for k, v in pairs for one in aslist(v)]


def ident(value, scheme="purl"):
    return [{"party": "party:document-author", "identities": [{"scheme": scheme, "value": value}]}]


def ref(kind, url, context, comment, protocol=None, sha=None):
    r = {"type": kind, "url": url, "comment": comment,
         "properties": props([("context", context)] + ([("accessProtocol", protocol)] if protocol else []))}
    if sha:
        r["hashes"] = [{"alg": "SHA-256", "content": sha}]
    return r


def digest(data):
    return hashlib.sha256(data).hexdigest()


def capabilities(value):
    """'tls', 'unprotected', or a status for each purpose that arises at the interface."""
    if isinstance(value, str) and value in CAPABLE:
        value = CAPABLE[value]
    if not isinstance(value, dict):
        raise Problem("capable: write tls, unprotected, or a status for each purpose that arises at the interface, "
                      "for example 'encryption: no-change-needed'")
    out = []
    for p in value:
        if p not in PURPOSES:
            raise Problem("capable: '%s' is not known. The purposes are: %s" % (p, ", ".join(PURPOSES)))
    for p in PURPOSES:
        entry = value.get(p, "not-applicable")
        entry = dict(entry) if isinstance(entry, dict) else {"status": entry}
        status, pre = entry.pop("status", None), "capabilityByPurpose:%s:" % p
        if status not in ["available", "no-change-needed", "not-applicable"] + OPEN:
            raise Problem("capable: '%s' is not a status for %s" % (status, p))
        known = {"blockedBy", "roadmapRef"} if status in OPEN else set()
        if set(entry) - known:
            raise Problem("capable: %s does not take %s with the status %s" % (p, ", ".join(sorted(set(entry) - known)),
                                                                              status))
        out.append((pre + "capabilityStatus", status))
        if status == "available":
            out.append((pre + "validatedModeAvailability", "no-validated-mode"))
        if status in OPEN:
            out.append((pre + "blockedBy", entry.get("blockedBy", "product")))
            if entry.get("roadmapRef"):
                out.append((pre + "roadmapRef", entry["roadmapRef"]))
    return out


def interface(bom_ref, facts, product_serial, extra=None, defaults=None):
    need("interface " + bom_ref, facts, "name", "type")
    pairs, refs = [("interfaceType", facts["type"])], []
    for k, v in facts.items():
        if k in ("name", "type", "uses"):
            continue
        if k == "guidance":
            refs.append(ref("documentation", v["url"], "configuration-guidance", v["comment"], "web-page"))
        elif k == "capable":
            pairs += [(d, x) for d, x in (defaults or {}).items() if d not in facts] + capabilities(v)
        elif k == "correspondsTo" and v == "product":
            pairs.append((k, "urn:cdx:%s/1#%s" % (product_serial, bom_ref)))
        else:
            pairs.append((k, v))
    c = {"type": "service", "bom-ref": bom_ref, "name": facts["name"], "properties": props(pairs)}
    if refs + (extra or []):
        c["externalReferences"] = refs + (extra or [])
    return c


class Example:
    def __init__(self, folder):
        self.dir = os.path.abspath(folder)
        self.rel = os.path.relpath(self.dir, ROOT).replace(os.sep, "/")
        with open(os.path.join(self.dir, "facts.yml"), encoding="utf-8") as fh:
            text = fh.read()
        todo = [i for i, line in enumerate(text.splitlines(), 1) if "TODO" in line.split(" #")[0]]
        if todo:
            raise Problem("%d values still say TODO, on lines %s" % (len(todo), ", ".join(map(str, todo))))
        f = self.f = yaml.safe_load(text)
        known("facts.yml", f)
        need("facts.yml", f, "written", "product", "interfaces")
        for part in ("product", "library", "deployment", "configured", "observed"):
            known(part, f.get(part) or {})
        self.p = f["product"]
        need("product", self.p, "id", "name", "version", "purl", "description", "supplier", "comment")
        self.stamp = f["written"] if isinstance(f["written"], str) else f["written"].strftime("%Y-%m-%dT%H:%M:%SZ")
        self.author = {"name": (f.get("author") or WG)["name"], "url": (f.get("author") or WG)["url"]}
        self.files, self.kinds = {}, {}

    def serial(self, what):
        return (self.f.get("serials") or {}).get(what) or str(
            uuid.uuid5(uuid.NAMESPACE_URL, "https://github.com/pkic/cbom/%s/%s" % (self.rel, what)))

    def party(self):
        return {"bom-ref": "party:document-author", "roles": [{"role": "author"}], "organization": {
            "name": self.author["name"], "url": [{"name": "website", "url": self.author["url"]}]}}

    def library(self):
        lib = self.f.get("library")
        if not lib:
            return []
        need("library", lib, "id", "name", "version", "purl")
        return [{"type": "library", "bom-ref": "lib:" + lib["id"], "name": lib["name"], "version": str(lib["version"]),
                 "identifiers": ident(lib["purl"])}]

    def document(self, serial, comment, stamp, phase, subject, comps, deps, refs, aggregate="complete"):
        return {"specFormat": "CycloneDX", "specVersion": "2.0", "$comment": comment,
                "serialNumber": "urn:uuid:" + serial, "version": 1,
                "metadata": {"timestamp": stamp, "lifecycles": [{"phase": phase}],
                             "supplier": {"name": self.author["name"], "url": [self.author["url"]]}},
                "inventories": [{"bom-ref": "inventory:subject", "subject": subject, "components": comps}],
                "dependencies": deps,
                "compositions": [{"kind": "components", "aggregate": aggregate, "targets": ["inventory:subject"]}],
                "externalReferences": refs}

    def provided(self, faces, listed):
        """The interfaces that the library implements: those listed, and those whose implementingLibrary names it.
        The link carries the fact, so the property is not written as well."""
        purl, listed = (self.f.get("library") or {}).get("purl"), list(listed or [])
        also = [k for k, v in faces.items() if purl and v.get("implementingLibrary") == purl and k not in listed]
        return listed + also, {k: {a: x for a, x in v.items() if not (a == "implementingLibrary" and x == purl)}
                               for k, v in faces.items()}

    def add(self, name, kind, doc):
        self.files[name] = (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        self.kinds[name] = kind

    def cite(self, name, comment):
        serial = json.loads(self.files[name])["serialNumber"][9:]
        return ref("bom", "urn:cdx:%s/1" % serial, "cited-document", comment, sha=digest(self.files[name]))

    # ------------------------------------------------------------ the product ---
    def subject(self, pairs):
        p = self.p
        s = {"type": "application", "bom-ref": "app:" + p["id"], "name": p["name"], "version": str(p["version"])}
        if p.get("licence"):
            s["licenses"] = [{"license": {"id": p["licence"]}}]
        s.update({"description": p["description"], "properties": props(pairs), "identifiers": ident(p["purl"]),
                  "parties": [self.party(), {"bom-ref": "party:supplier", "roles": [{"role": "supplier"}],
                                             "organization": {"name": p["supplier"]["name"], "url": [
                                                 {"name": "website", "url": p["supplier"]["url"]}]}}]})
        return s

    def product(self):
        p, lib, app = self.p, self.library(), "app:" + self.p["id"]
        stem = "%s-%s" % (p["id"], p["version"])
        self.product_file, refs = "cbom-%s-product.cdx.json" % stem, []
        if lib:
            sbom = "%s-sbom.cdx.json" % stem
            self.add(sbom, "sbom", self.document(
                self.serial("sbom"), p.get("sbom-comment") or "DRAFT EXAMPLE SBOM for %s %s built with %s %s. Lists only the "
                "library that the CBOM names, so its composition is incomplete." % (
                    p["name"], p["version"], lib[0]["name"], lib[0]["version"]),
                self.stamp, "build", self.subject([]), lib,
                [{"ref": app, "dependsOn": [lib[0]["bom-ref"]]}], [], "incomplete"))
            refs.append(ref("bom", "urn:cdx:%s/1" % self.serial("sbom"), "sbom", "Companion SBOM: examples/%s." % sbom,
                            sha=digest(self.files[sbom])))
        faces, serial = self.f["interfaces"], self.serial("product")
        deps = [{"ref": app, "dependsOn": [c["bom-ref"] for c in lib] + list(faces)}]
        provides, faces = self.provided(faces, (self.f.get("library") or {}).get("provides"))
        if lib and provides:
            deps.append({"ref": lib[0]["bom-ref"], "provides": provides})
        deps += [{"ref": k, "dependsOn": v["uses"]} for k, v in faces.items() if v.get("uses")]
        for r in self.f.get("references") or []:
            refs.append(ref(r["type"], r["url"], r["context"], r["comment"], r.get("accessProtocol", "web-page")))
        self.add(self.product_file, "product", state_once(self.document(
            serial, p["comment"], self.stamp, "build",
            self.subject([("subjectType", "product")] + list((p.get("subject") or {}).items())),
            lib + [interface(k, v, serial, defaults=self.f.get("interface-defaults")) for k, v in faces.items()], deps, refs)))

    # --------------------------------------------------------- the deployments ---
    def deployments(self):
        for name, own in (self.f.get("configurations") or {}).items():
            names = dict(own or {}, name=name)
            paths = {}
            for alias, file in (self.f.get("evidence") or {}).items():
                file = fill(file, names) + ".json"
                paths[alias] = file
                try:
                    with open(os.path.join(self.dir, "evidence", file), "rb") as fh:
                        names[alias] = json.load(fh)
                except FileNotFoundError:
                    raise Problem("configuration %s: evidence/%s does not exist. Measure it first" % (name, file))
            names.update({k: fill(v, names) for k, v in (own or {}).items()})  # its own values may use the evidence
            stem = "cbom-%s-lab-%s-" % (self.p["id"], name)
            for stage in ("configured", "observed"):
                if self.f.get(stage):
                    self.deployment(name, stage, fill(self.f[stage], names), names, paths, stem)

    def deployment(self, name, stage, s, names, paths, stem):
        need(stage, s, "comment", "when", "source", "source-comment", "interfaces")
        need("facts.yml", self.f, "deployment")
        d, product = fill(self.f["deployment"], names), self.serial("product")
        need("deployment", d, "id", "name", "description", "tag")
        with open(os.path.join(self.dir, "evidence", paths[s["source"]]), "rb") as fh:
            sha = digest(fh.read())
        url = "https://github.com/pkic/cbom/blob/main/%s/evidence/%s" % (self.rel, paths[s["source"]])
        observed = stage == "observed"
        proof = [ref("evidence", url, "observation-evidence", s["source-comment"], sha=sha)] if observed else []
        lib = [] if observed else self.library()
        provides, faces = self.provided(s["interfaces"], s.get("provides")) if lib else ([], s["interfaces"])
        comps = lib + [interface(k, v, product, proof) for k, v in faces.items()]
        subject = {"type": "application", "bom-ref": "deployment:" + d["id"], "name": d["name"],
                   "description": d["description"],
                   "properties": props([("subjectType", "deployment"), ("coverage", "partial" if observed else "all")]
                                       + list((s.get("subject") or {}).items())),
                   "identifiers": ident(d["tag"], {"name": "tag-uri", "description": "A tag URI (RFC 4151)."}),
                   "parties": [self.party()]}
        deps = [{"ref": subject["bom-ref"], "dependsOn": [c["bom-ref"] for c in comps]}]
        if provides:
            deps.append({"ref": lib[0]["bom-ref"], "provides": provides})
        refs = [self.cite(self.product_file,
                          s.get("product-comment", "The product record of the release this server runs."))]
        if observed and stem + "configured.cdx.json" in self.files:
            refs.append(self.cite(stem + "configured.cdx.json",
                                  s.get("configured-comment", "The configured record of the same configuration.")))
        if not observed:
            refs.append(ref("configuration", url, "configuration-source", s["source-comment"], sha=sha))
        self.add(stem + stage + ".cdx.json", stage, state_once(self.document(
            self.serial("%s-%s" % (name, stage)), s["comment"], s["when"], "discovery" if observed else "operations",
            subject, comps, deps, refs, "incomplete" if observed else "complete")))

    def build(self):
        self.product()
        self.deployments()
        return self


def verdicts(out, kinds):
    """Run the validator on every record and print one line for each profile. True if every one conforms."""
    good = True
    print("\nResults")
    for name, kind in kinds.items():
        for prof in PROFILES.get(kind, []):
            cmd = [sys.executable, os.path.join(M, "validate_cbom.py"), os.path.join(out, name),
                   os.path.join(M, "profile-%s.rules.json" % prof)]
            for other, k in kinds.items():
                if other != name and (k == "product" or (k == "configured" and name.replace("observed", "configured") == other)):
                    cmd += ["--with", os.path.join(out, other)]
            r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
            print("  %-17s %-24s %s" % ({0: "conforms", 1: "DOES NOT CONFORM"}.get(r.returncode, "ERROR"), prof, name))
            good = good and r.returncode == 0
            if r.returncode:
                lines = [x.strip() for x in r.stdout.splitlines() if "FAIL" in x] or (r.stdout + r.stderr).splitlines()[-3:]
                print("".join("      %s\n" % x for x in lines[:12]), end="")
    return good


def main(argv):
    check = "--check" in argv
    folders = [a for a in argv if a != "--check"]
    if len(folders) != 1:
        print(__doc__.strip())
        return 2
    try:
        ex = Example(folders[0]).build()
    except (Problem, OSError, yaml.YAMLError) as e:
        print("facts.yml: %s" % e)
        return 1
    out = os.path.join(ex.dir, "examples")
    if check:
        old = []
        for name, data in ex.files.items():
            path = os.path.join(out, name)
            if not os.path.isfile(path) or open(path, "rb").read() != data:
                old.append(name)
        print("\n".join("out of date: " + n for n in old) or "%d records match facts.yml" % len(ex.files))
        return 1 if old else 0
    os.makedirs(out, exist_ok=True)
    for name, data in ex.files.items():
        with open(os.path.join(out, name), "wb") as fh:
            fh.write(data)
        print("wrote %s/examples/%s" % (ex.rel, name))
    return 0 if verdicts(out, ex.kinds) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
