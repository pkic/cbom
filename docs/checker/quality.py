"""The quality checks described in quality.json. Each returns (state, detail, items).

state is 'pass', 'look' (worth a look) or 'na' (the check has nothing to look at). A check reads the
document only. None of them judges the cryptography.
"""
import difflib
import re

import validate_cbom as V

P = "pkic:profile:"
REF_KEYS = ("dependsOn", "provides", "algorithmRef", "signatureAlgorithmRef", "subjectPublicKeyRef",
            "cryptoRefArray", "ref")
DEFERRED = ("peer-defined", "deployment-defined")


def count(n, one, many=None):
    return "%d %s" % (n, one if n == 1 else many or one + "s")


def verdict(bad, good, problem, checked=True):
    if not checked:
        return "na", good, []
    return ("look", problem, bad) if bad else ("pass", good, [])


def name_of(el):
    return str(el.get("name") or el.get("bom-ref") or "unnamed")


# --------------------------------------------------------------------------- #
# Names                                                                       #
# --------------------------------------------------------------------------- #
def pattern_to_regex(pattern):
    """A registry name pattern as a regular expression. [x] is optional, (a|b) is a choice and {x} a
    value that the registry does not enumerate here."""
    out, i = "", 0
    while i < len(pattern):
        ch = pattern[i]
        if ch == "{":
            i = pattern.index("}", i)
            out += r"[A-Za-z0-9_./+-]+"
        else:
            out += {"[": "(?:", "]": ")?", "(": "(?:", ")": ")", "|": "|"}.get(ch, re.escape(ch))
        i += 1
    return out


class Registry:
    def __init__(self, data):
        self.hints = data["hints"]
        joined = "|".join([pattern_to_regex(p) for p in data["patterns"]] + [re.escape(f) for f in data["families"]])
        self.exact = re.compile("(?:%s)$" % joined)
        self.loose = re.compile("(?:%s)$" % joined, re.I)

    def check(self, name, primitive=None):
        """A message when the registry writes this name differently. None when the name is in the
        registry's form, or when the registry has no entry that it could be compared with."""
        if self.exact.match(name) or primitive == "combiner":
            return None
        hint = self.hints.get(name) or self.hints.get(name.upper())
        spaced = re.sub(r"^(AES|HMAC|ARIA|SM4)_?(\d)", r"\1-\2", name.upper())
        if not hint and self.exact.match(spaced):
            hint = spaced
        if hint:
            return "%s (registry form: %s)" % (name, hint)
        return "%s (differs from the registry in upper and lower case)" % name if self.loose.match(name) else None


def closest(name, known):
    """The known property name that an unknown one seems to be meant for, or None."""
    if name in known:
        return None
    hits = difflib.get_close_matches(name.lower(), [k.lower() for k in known], 1, 0.87)
    return next((k for k in known if k.lower() == hits[0]), None) if hits else None


# --------------------------------------------------------------------------- #
# References                                                                  #
# --------------------------------------------------------------------------- #
def references(node, key=None, out=None):
    """Every (key, bom-ref) the node points to inside the document."""
    out = [] if out is None else out
    if isinstance(node, dict):
        for k, v in node.items():
            references(v, k, out)
    elif isinstance(node, list):
        for v in node:
            references(v, key, out)
    elif isinstance(node, str) and key in REF_KEYS and not node.startswith("urn:"):
        out.append((key, node))
    return out


def links(bom, entries):
    """bom-ref -> the bom-refs it leads to, from the dependency graph and the elements themselves."""
    graph = {}
    for d in bom.get("dependencies") or []:
        graph.setdefault(d.get("ref"), set()).update(d.get("dependsOn") or [])
    for e in entries:
        own = {r for _k, r in references(e.get("cryptoProperties") or {})}
        graph.setdefault(e.get("bom-ref"), set()).update(own)
    return graph


def reach(graph, start):
    seen, todo = set(), list(start)
    while todo:
        for r in graph.get(todo.pop(), ()):
            if r not in seen:
                seen.add(r)
                todo.append(r)
    return seen


def linked_refs(bom, entries, interfaces):
    """The elements that some interface leads to. Without an interface: that any element points to."""
    graph = links(bom, entries)
    if interfaces:
        return reach(graph, [i["_element"].get("bom-ref") for i in interfaces])
    subject = V.document_parts(bom)[0].get("bom-ref")
    return {r for source, targets in graph.items() if source != subject for r in targets if r != source}


# --------------------------------------------------------------------------- #
# The checks                                                                  #
# --------------------------------------------------------------------------- #
def run(bom, product, interfaces, entries, known, registry, definition):
    results = checks(bom, product, interfaces, entries, known, registry)
    out = []
    for c in definition["checks"]:
        state, detail, items = results[c["id"]]
        out.append(dict(c, state=state, detail=detail, items=items))
    counted = [c for c in out if c["state"] != "na"]
    return {"version": definition["version"], "groups": definition["groups"], "checks": out,
            "passed": sum(c["state"] == "pass" for c in counted), "of": len(counted)}


def checks(bom, product, interfaces, entries, known, registry):
    out = {}
    label = {id(i): name_of(i["_element"]) for i in interfaces}
    algorithms = [e for e in entries if V._asset_type(e) == "algorithm"]
    libraries = [e for e in entries if e.get("type") == "library"]

    out["Q1"] = ("pass", count(len(interfaces), "interface") + " declared", []) if interfaces else \
        ("look", "No interface is declared", [])

    coverage = product["attrs"].get("coverage")
    out["Q2"] = ("pass", "Coverage is stated as " + coverage, []) if coverage in ("all", "all-external") else \
        ("look", "Coverage is stated as %s" % coverage if coverage else "Coverage is not stated", [])

    bad = []
    for i in interfaces:
        facts = [k for k, v in i["_disclosure"].items() if v == "unknown"]
        facts += ["%s for %s" % (k, purpose) for group in i["_groupMarkers"].values()
                  for purpose, marks in group.items() for k, v in marks.items() if v == "unknown"]
        bad += ["%s: %s" % (label[id(i)], f) for f in facts]
    out["Q3"] = verdict(bad, "No fact is declared unknown", count(len(bad), "fact") + " declared unknown") \
        if interfaces else ("na", "There is no interface to check", [])

    bad, seen = [], 0
    for i in interfaces:
        for attr in ("keyExchange", "authentication"):
            if i.get(attr) in DEFERRED:
                seen += 1
                if not V.present(i.get(attr + "Supported")) and attr + "Supported" not in i["_disclosure"]:
                    bad.append("%s: %s is %s" % (label[id(i)], attr, i[attr]))
    out["Q4"] = verdict(bad, "Every choice comes with its options" if seen else "No choice is left to others",
                        count(len(bad), "choice") + " without a list of options", seen > 0)

    linked = linked_refs(bom, entries, interfaces)
    bad = [name_of(a) for a in algorithms if a.get("bom-ref") not in linked]
    out["Q5"] = verdict(bad, "All %d algorithms are linked" % len(algorithms) if algorithms
                        else "The CBOM has no algorithm elements. It names algorithms on its interfaces or not at all",
                        "%d of %s not linked" % (len(bad), count(len(algorithms), "algorithm")), bool(algorithms))

    ids = V._local_refs(bom)
    refs = V._unique(r for _k, r in references({k: v for k, v in bom.items() if k != "externalReferences"}))
    bad = [r for r in refs if r not in ids]
    out["Q6"] = verdict(bad, "All %d references resolve" % len(refs) if refs else "The CBOM has no internal references",
                        count(len(bad), "reference") + " to an element that is not in the file", bool(refs))

    named, twice = set(), []
    for e in [V.document_parts(bom)[0]] + entries:
        ref = e.get("bom-ref")
        if ref and ref in named and ref not in twice:
            twice.append(ref)
        named.add(ref)
    out["Q7"] = verdict(twice, "No bom-ref is used twice", count(len(twice), "bom-ref") + " used more than once",
                        bool(entries))

    bad = V._unique(registry.check(name_of(a), V._primitive(a)) for a in algorithms)
    out["Q8"] = verdict(bad, "All names are in the registry's form" if algorithms else "The CBOM has no algorithm elements",
                        count(len(bad), "name") + " in another form", bool(algorithms))

    bad = []
    for e in libraries:
        purl = V.purl_of(e)
        if not purl:
            bad.append("%s: no package URL" % name_of(e))
        elif "@" not in purl and not e.get("version"):
            bad.append("%s: no version" % name_of(e))
    out["Q9"] = verdict(bad, "All %d libraries have one" % len(libraries) if len(libraries) != 1 else "The library has one",
                        "%d of %s without one" % (len(bad), count(len(libraries), "library", "libraries")), bool(libraries)) \
        if libraries else ("na", "The CBOM lists no library", [])

    bad = []
    for e in [V.document_parts(bom)[0]] + entries:
        for p in e.get("properties") or []:
            n = str(p.get("name", ""))
            if n.startswith(P) and n.count(":") == 2:
                meant = closest(n[len(P):], known)
                if meant:
                    bad.append("%s: %s (perhaps %s)" % (name_of(e), n[len(P):], meant))
    has = any(str(p.get("name", "")).startswith(P) for e in [V.document_parts(bom)[0]] + entries
              for p in e.get("properties") or [])
    out["Q10"] = verdict(V._unique(bad), "No misspelt name found" if has else "The CBOM uses no profile properties",
                         count(len(V._unique(bad)), "name") + " may be misspelt", has)

    bad, seen = [], 0
    for i in interfaces:
        entries_by_purpose = i["_groups"].get("capabilityByPurpose", {})
        modes = {p: e["validatedModeAvailability"] for p, e in entries_by_purpose.items()
                 if "validatedModeAvailability" in e}
        if i.get("moduleValidationScheme") and modes:
            seen += 1
            if i["moduleValidationScheme"] == "none":
                bad += ["%s: %s is %s, but the module is not validated" % (label[id(i)], p, m)
                        for p, m in modes.items() if m != "no-validated-mode"]
    out["Q11"] = verdict(bad, "The answers agree" if seen else "The CBOM does not state both facts",
                         count(len(bad), "contradiction"), seen > 0)

    bad, seen = [], 0
    for i in interfaces:
        states = [e.get("capabilityStatus") for e in i["_groups"].get("capabilityByPurpose", {}).values()]
        if i.get("enablementMethod") == "already-enabled" and any(states):
            seen += 1
            if not {"available", "no-change-needed"} & set(states):
                bad.append("%s: already-enabled, but no purpose is available" % label[id(i)])
    out["Q12"] = verdict(bad, "The answers agree" if seen else "No capability is stated as already enabled",
                         count(len(bad), "contradiction"), seen > 0)

    meta = bom.get("metadata") or {}
    out["Q13"] = ("pass", "Dated " + str(meta["timestamp"])[:10], []) if meta.get("timestamp") else \
        ("look", "There is no date", [])
    who = responsible(bom, product)
    out["Q14"] = ("pass", "Stated by " + who, []) if who else ("look", "No author or supplier is named", [])
    tools = tool_names(bom)
    methods = [i for i in interfaces if V.present(i.get("observationMethod"))]
    out["Q15"] = ("pass", "Tools: " + ", ".join(tools[:4]), []) if tools else \
        ("pass", "The observation method is stated", []) if interfaces and len(methods) == len(interfaces) else \
        ("look", "No tool or method is named", [])
    out["Q16"] = ("pass", "It has a serial number", []) if bom.get("serialNumber") else \
        ("look", "It has no serial number", [])
    return out


def tool_names(bom):
    tools = (bom.get("metadata") or {}).get("tools") or []
    if isinstance(tools, dict):
        tools = [t for k in ("components", "services") for t in tools.get(k) or []]
    return [" ".join(str(t[k]) for k in ("name", "version") if t.get(k)) for t in tools if isinstance(t, dict)]


def responsible(bom, product):
    meta = bom.get("metadata") or {}
    who = product.get("authorship") or {}
    authors = [a.get("name") for a in meta.get("authors") or [] if isinstance(a, dict) and a.get("name")]
    return who.get("author") or (authors or [None])[0] or who.get("supplier") or \
        (meta.get("manufacturer") or {}).get("name")
