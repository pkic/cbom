"""Turn a validate_cbom.py report into feedback a producer can act on.

The browser page and the tests both call analyse(). It evaluates nothing itself: every verdict and
every rule result comes from validate_cbom.validate(). This module only groups the results by what
has to be fixed, adds the text of guidance.json, and says which rules could not be evaluated yet.
"""
import difflib
import json
import os

import validate_cbom as V

P = "pkic:profile:"
LEVELS = ("MUST", "SHOULD", "MAY")
# Worst first. A grid cell that stands for several results shows the worst of them.
SEVERITY = ("invalid", "missing", "withheld-refused", "unknown", "waiting", "open", "withheld",
            "grace", "stated", "na")


class InputProblem(Exception):
    """The file cannot be evaluated. The message is shown to the visitor."""


# --------------------------------------------------------------------------- #
# Reading the file                                                            #
# --------------------------------------------------------------------------- #
def read(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.lstrip()[:1] == b"<":
        raise InputProblem("This file is XML. The validator reads CycloneDX in JSON. Export the "
                           "CBOM as CycloneDX JSON and try again.")
    try:
        doc = json.loads(raw)
    except UnicodeDecodeError:
        raise InputProblem("This file is not UTF-8 text, so it cannot be read as JSON.")
    except ValueError as err:
        raise InputProblem("This file is not valid JSON: %s." % err)
    if not isinstance(doc, dict):
        raise InputProblem("This file is JSON, but it is not a single JSON object, so it is not a CBOM.")
    if "spdxVersion" in doc or "@graph" in doc:
        raise InputProblem("This looks like an SPDX document. The validator reads CycloneDX only.")
    if not (doc.get("bomFormat") or doc.get("specFormat")):
        raise InputProblem("This is a JSON file, but it does not say that it is CycloneDX "
                           "(there is no bomFormat or specFormat field).")
    for holder, name in [(doc, n) for n in ("components", "services", "inventories", "dependencies",
                                            "externalReferences", "compositions")] + \
                        [(i, "components") for i in _objects(doc.get("inventories"))]:
        if not isinstance(holder.get(name, []), list):
            raise InputProblem("In this file '%s' is not a list, as CycloneDX requires, so the file could "
                               "not be evaluated. Check it against the CycloneDX schema first." % name)
    return doc


def _objects(value):
    return [x for x in value if isinstance(x, dict)] if isinstance(value, list) else []


# --------------------------------------------------------------------------- #
# Rules                                                                       #
# --------------------------------------------------------------------------- #
def rule_index(profile):
    """Qualified id -> (kind, rule), with group members listed beside their group."""
    out = {}
    for section, kind in (("productRules", "product"), ("interfaceRules", "interface"),
                          ("referenceRules", "reference")):
        for r in profile.get(section, []):
            out[r["_qid"]] = (kind, r)
    for g in profile.get("groupRules", []):
        out[g["_qid"]] = ("group", g)
        for m in g.get("members", []):
            out[m["_qid"]] = ("member", m)
    return out


def rule_name(kind, rule):
    if kind == "reference":
        return rule["context"]
    if kind == "group":
        return rule["group"]
    return rule.get("attribute") or (rule.get("constraint") or {}).get("productAttribute") or ""


def allowed_values(rule, profile):
    """The controlled values a rule accepts, read from the profile and never copied."""
    c = rule.get("constraint") or {}
    if "subjectDeclared" in c:
        return list(V.subject_types(profile))
    if "enumRef" in c:
        return list(profile.get(c["enumRef"], []))
    if "enum" in c:
        return list(c["enum"])
    if "absenceEnumRef" in c:
        return list(profile.get(c["absenceEnumRef"], []))
    return []


def literals(rule):
    c = rule.get("constraint") or {}
    return list(c.get("literals") or (c.get("refersToLocal") or {}).get("literals") or [])


def condition_text(rule):
    c = rule.get("requiredWhen") or {}
    if c.get("subjectType"):
        return "only for a %s" % c["subjectType"]
    if c.get("documentStage"):
        return "only at the stage '%s'" % c["documentStage"]
    if c.get("anyAttributeEquals"):
        s = c["anyAttributeEquals"]
        return "only where %s is '%s'" % (" or ".join(s["attributes"]), s["value"])
    if c.get("attribute"):
        a = c["attribute"]
        if "equals" in c:
            return "only where %s is '%s'" % (a, c["equals"])
        if "notEquals" in c:
            return "except where %s is '%s'" % (a, c["notEquals"])
        if "in" in c:
            return "only where %s is %s" % (a, " or ".join("'%s'" % v for v in c["in"]))
    return ""


# --------------------------------------------------------------------------- #
# Results                                                                     #
# --------------------------------------------------------------------------- #
def split_id(row_id):
    base, _, key = str(row_id).partition("[")
    return base, key.rstrip("]")


def cell_state(row, waiting):
    state = row.get("state")
    if state == "n/a":
        return "waiting" if waiting else "na"
    if state == "unresolved":
        return "open"
    if state == "grace":
        return "grace"
    if row["ok"]:
        return "withheld" if state == "withheld" else "stated"
    if state == "withheld":
        return "withheld-refused"
    if state == "unknown":
        return "unknown"
    if state == "undeclared":
        return "missing"
    return "invalid"


def is_waiting(row, rows, rules):
    """True when a conditional rule did not apply only because the answer its condition depends on
    is itself missing. The validator reports it as not applicable; it will apply, or not, once the
    first answer is given, so the producer should hear about it now."""
    base, key = split_id(row["id"])
    cond = (rules[base][1].get("requiredWhen") or {}) if base in rules else {}
    attr = cond.get("attribute")
    if row.get("state") != "n/a" or not attr:
        return False
    for other in rows:
        if other["attribute"] == attr and split_id(other["id"])[1] == key:
            return not other["ok"] and other["state"] in ("undeclared", "unknown", "withheld")
    return False


def product_state(row):
    if row["ok"]:
        return "stated"
    detail = row["detail"]
    if detail.startswith("declared unknown") or "is declared unknown" in detail:
        return "unknown"
    return "invalid" if detail.startswith("= ") or "which is not" in detail else "missing"


# --------------------------------------------------------------------------- #
# What the file contains                                                      #
# --------------------------------------------------------------------------- #
def contents(bom):
    """Counts of what the file lists, so that a scan that fails every rule is not called empty."""
    _subject, entries, _n = V.document_parts(bom)
    counts, protocols, algorithms = {}, [], []
    for e in entries:
        kind = V._asset_type(e) or e.get("type") or "other"
        counts[kind] = counts.get(kind, 0) + 1
        if kind == "protocol":
            protocols.append(str(e.get("name") or e.get("bom-ref")))
        if kind == "algorithm":
            algorithms.append(str(e.get("name") or e.get("bom-ref")))
    return {"counts": counts, "protocols": V._unique(protocols), "algorithms": V._unique(algorithms)}


def near_misses(element, attribute, known):
    """Property names on this element that look like a misspelling of the missing attribute."""
    out = []
    for p in element.get("properties", []) or []:
        name = str(p.get("name", ""))
        bare = name[len(P):] if name.startswith(P) else name.split(":")[-1]
        if name == P + attribute or bare.startswith(("disclosure:", "absent:")):
            continue
        if name.startswith(P) and bare in known:
            continue
        if bare == attribute or difflib.SequenceMatcher(None, bare.lower(), attribute.lower()).ratio() >= 0.87:
            out.append(name)
    return V._unique(out)


# --------------------------------------------------------------------------- #
# Guidance                                                                    #
# --------------------------------------------------------------------------- #
PLACES = {
    "subject": ("inventories[0].subject", "metadata.component"),
    "subject-properties": ("inventories[0].subject.properties", "metadata.component.properties"),
    "interface-properties": ("properties of the interface element", "properties of the interface element"),
    "components": ("inventories[0].components", "components"),
    "interfaces": ("inventories[0].components", "services"),
    "metadata": ("metadata", "metadata"),
    "document-references": ("externalReferences of the document", "externalReferences of the document"),
    "interface-references": ("externalReferences of the interface element",
                             "externalReferences of the interface element"),
}


def to_properties(values):
    rows = []
    for name, value in values.items():
        for v in value if isinstance(value, list) else [value]:
            rows.append({"name": P + name, "value": v})
    return rows


def entry_for(guidance, qid):
    """The guidance of a rule. 'same' leads to the entry of another rule that asks for the same fact."""
    g = guidance["rules"].get(qid)
    while g and "same" in g:
        g = guidance["rules"][g["same"]]
    return g


STAGE_PHASE = {"intended": "design", "implemented": "build", "configured": "operations", "observed": "discovery"}


def context_of(profile, subject=None, stage=None):
    """The subject type and stage an example is written for: the document's own where the profile
    accepts them, otherwise the first the profile accepts."""
    subjects, stages = list(V.subject_types(profile)), profile["scope"]["lifecycleStages"]
    first = "implemented" if "implemented" in stages else stages[0]
    return {"subject": subject if subject in subjects else subjects[0], "stage": stage if stage in stages else first}


def example(guide, v2, key="", allowed=(), context=None):
    """The example of one guidance entry: where it goes and the JSON to put there.

    'allowed' holds the values the profile accepts. An example value outside them is replaced, because
    a derived profile may accept fewer values than the rule the text was written for."""
    place, context = guide["place"], context or {"subject": "product", "stage": "implemented"}
    if "properties" in guide:
        values = guide["properties"]
        if context["stage"] != "implemented":
            values = guide.get("propertiesDeployed", values)
        values = {k.replace("{purpose}", key or "key-establishment"): v for k, v in values.items()}
        if allowed and len(values) == 1:
            name, value = next(iter(values.items()))
            if isinstance(value, list):
                value = [v for v in value if v in allowed] or [allowed[0]]
            elif value not in allowed:
                value = context["subject"] if context["subject"] in allowed else allowed[0]
            if name == "subjectType" and context["subject"] in allowed:
                value = context["subject"]
            values = {name: value}
        body = to_properties(values)
    else:
        body = json.loads(json.dumps(guide["json"] if v2 or "json1x" not in guide else guide["json1x"]))
        if "lifecycles" in body:
            body["lifecycles"][0]["phase"] = STAGE_PHASE[context["stage"]]
        if place == "subject" and context["subject"] != "product":
            tag = "tag:example.org,2026:%s/example" % context["subject"]
            if "identifiers" in body:
                body["identifiers"][0]["identities"] = [{"scheme": {"name": "tag-uri"}, "value": tag}]
            else:
                body = {"properties": to_properties({"subjectIdentifier": tag})}
    return {"place": place, "where": PLACES[place][0 if v2 else 1], "json": body}


def explain(qid, kind, rule, profile, guidance, v2, key="", context=None):
    g = entry_for(guidance, qid)
    name = rule_name(kind, rule)
    out = {"id": qid, "name": name, "kind": kind, "level": rule["level"],
           "title": g["title"] if g else rule.get("description") or name,
           "note": "" if g else str(rule.get("note") or ""), "why": g["why"] if g else "", "how": g["how"] if g else "",
           "allowed": allowed_values(rule, profile), "literals": literals(rule),
           "condition": condition_text(rule), "withholdable": bool(rule.get("withholdable")),
           "example": example(g, v2, key, allowed_values(rule, profile), context) if g else None, "absence": None}
    absent = rule.get("orDeclaredAbsent")
    if kind == "reference" and absent:
        out["absence"] = {"where": PLACES["subject-properties"][0 if v2 else 1],
                          "allowed": profile.get(absent, []),
                          "json": to_properties({"absent:" + rule["context"]: profile.get(absent, [""])[0]})}
    return out


# --------------------------------------------------------------------------- #
# The analysis                                                                #
# --------------------------------------------------------------------------- #
def analyse(bom_path, profile_path, guidance_path):
    bom = read(bom_path)
    with open(guidance_path, encoding="utf-8") as fh:
        guidance = json.load(fh)
    profile = V.load_profile(profile_path)[0]
    registry = V.Registry()
    registry.add(bom_path)
    try:
        verdict, report = V.validate(bom, profile, registry)
        found = contents(bom) if verdict != "refused" else {"counts": {}, "protocols": [], "algorithms": []}
        interfaces = V.extract_interfaces(bom, registry) if verdict != "refused" else []
        product = V.extract_product(bom, registry) if verdict != "refused" else {}
    except V.ProfileError:
        raise
    except Exception as err:  # the validator assumes the carrier's structure and stops where it is broken
        raise InputProblem("This file says it is CycloneDX, but part of it does not have the structure "
                           "CycloneDX defines, so it could not be evaluated (%s: %s). Check it against the "
                           "CycloneDX schema first." % (type(err).__name__, err))

    v2 = V.is_v2(bom)
    context = context_of(profile, product.get("subjectType"), product.get("docStage"))
    rules = rule_index(profile)
    known = {rule_name(k, r) for k, r in rules.values()}
    result = {"verdict": verdict, "format": report["format"], "specVersion": bom.get("specVersion"),
              "profile": {"title": profile["title"], "version": profile["version"],
                          "tag": V.profile_tag(profile), "chain": profile.get("_chain", [])},
              "subject": product.get("identifier") or product.get("identifierFallback"),
              "contents": found, "notAsserted": V.NOT_ASSERTED, "counts": {}, "findings": [],
              "upcoming": [], "interfaces": [], "grid": [], "document": []}
    if verdict == "refused":
        return result

    counts = {lv: {} for lv in LEVELS}
    cells, groups = {}, {}

    def count(level, state):
        counts[level][state] = counts[level].get(state, 0) + 1

    def finding(qid, state, level, interface=None, key="", detail="", near=()):
        f = groups.setdefault((qid, state), {"qid": qid, "state": state, "level": level, "keys": [],
                                             "interfaces": [], "details": [], "near": []})
        for field, value in (("interfaces", interface), ("keys", key), ("details", detail)):
            if value and value not in f[field]:
                f[field].append(value)
        f["near"] = V._unique(f["near"] + list(near))

    for r in report["product"]:
        state = product_state(r)
        count(r["level"], state)
        result["document"].append({"id": r["id"], "level": r["level"], "state": state,
                                   "name": r["description"], "detail": r["detail"]})
        if not r["ok"]:
            finding(r["id"], state, r["level"], detail=r["detail"])
    undeclared_subject = not product.get("subjectType")
    for r in report["references"]:
        waits = r["state"] == "n/a" and undeclared_subject and \
            "subjectType" in (rules[r["id"]][1].get("requiredWhen") or {})
        state = cell_state(r, waits)
        count(r["level"], state)
        result["document"].append({"id": r["id"], "level": r["level"], "state": state,
                                   "name": "Pointer to " + r["attribute"], "detail": r["detail"]})
        if not r["ok"]:
            finding(r["id"], state, r["level"], detail=r["detail"])

    applicable = {}
    for i, rep in enumerate(report["interfaces"]):
        element = interfaces[i]["_element"]
        label = rep["interfaceId"]
        result["interfaces"].append({"id": label, "name": element.get("name") or label,
                                     "type": rep["interfaceType"], "conforms": rep["conforms"]})
        for r in rep["rows"]:
            base, key = split_id(r["id"])
            kind, _rule = rules[base]
            if kind == "group":
                key = split_id(r["attribute"])[1]
            state = cell_state(r, is_waiting(r, rep["rows"], rules))
            count(r["level"], state)
            if state != "na":
                applicable.setdefault(base, set()).add(i)
            cell = cells.setdefault(base, {}).setdefault(i, {"state": "na", "details": []})
            if SEVERITY.index(state) < SEVERITY.index(cell["state"]):
                cell["state"] = state
            cell["details"].append((key + ": " if key else "") + r["detail"])
            if not r["ok"]:
                finding(base, state, r["level"], label, key, r["detail"],
                        near_misses(element, r["attribute"], known) if kind == "interface" else ())

    # Findings: what stops the verdict first, then what the rest depends on, then the widest gaps.
    order = guidance.get("order", [])
    n_if = len(report["interfaces"])
    for f in groups.values():
        kind, rule = rules[f["qid"]]
        entry = explain(f["qid"], kind, rule, profile, guidance, v2, f["keys"][0] if f["keys"] else "", context)
        entry.update({k: f[k] for k in ("state", "keys", "interfaces", "details", "near")})
        entry["level"] = f["level"]
        entry["of"] = n_if if kind in ("group", "member") else len(applicable.get(f["qid"], ()))
        if f["state"] == "missing":
            entry["details"] = [] if kind in ("interface", "group", "member") else f["details"]
        result["findings"].append(entry)
    kinds = ("product", "reference", "interface", "group", "member")
    result["findings"].sort(key=lambda e: (
        LEVELS.index(e["level"]), order.index(e["id"]) if e["id"] in order else len(order),
        kinds.index(e["kind"]), -len(e["interfaces"]), V.rule_sort_key(e, profile.get("_chain", []))))

    # Rules that will apply later. Without an interface the validator has nothing to apply the
    # interface rules to, so its report does not mention them at all.
    for qid, (kind, rule) in rules.items():
        if rule["level"] == "MAY":
            continue
        per_interface = kind in ("interface", "group", "member") or \
            kind == "reference" and rule.get("at") == "interface"
        waits = [i for i, c in cells.get(qid, {}).items() if c["state"] == "waiting"]
        if per_interface and not n_if:
            reason = "no-interfaces"
        elif waits:
            reason = "waiting"
        elif kind == "reference" and undeclared_subject and "subjectType" in (rule.get("requiredWhen") or {}):
            reason = "subject-type"
        else:
            continue
        entry = explain(qid, kind, rule, profile, guidance, v2, context=context)
        entry.update({"reason": reason, "interfaces": [result["interfaces"][i]["id"] for i in waits]})
        result["upcoming"].append(entry)

    for qid, (kind, rule) in rules.items():
        if qid in cells:
            result["grid"].append({"id": qid, "name": rule_name(kind, rule), "level": rule["level"],
                                   "cells": [cells[qid].get(i, {"state": "na", "details": []})
                                             for i in range(n_if)]})
    result["grid"].sort(key=lambda r: V.rule_sort_key(r, profile.get("_chain", [])))
    result["counts"] = counts
    return result


def analyse_json(bom_path, profile_path, guidance_path):
    """analyse() for the page: always returns JSON, with an 'error' where there is no result."""
    return as_json(analyse, bom_path, profile_path, guidance_path)


def as_json(function, *args):
    try:
        return json.dumps(function(*args))
    except InputProblem as err:
        return json.dumps({"error": str(err)})
    except V.ProfileError as err:
        return json.dumps({"error": "The profile could not be loaded: %s" % err})
    except RecursionError:
        return json.dumps({"error": "This file is nested too deeply to be read."})


if __name__ == "__main__":  # python checker_core.py <cbom> <profile>, for a look without the page
    import sys
    print(json.dumps(analyse(sys.argv[1], sys.argv[2],
                             os.path.join(os.path.dirname(os.path.abspath(__file__)), "guidance.json")), indent=1))
