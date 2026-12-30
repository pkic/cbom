#!/usr/bin/env python3
"""Evaluate CBOMs against an example policy and write a policy result.

A CBOM records facts. A judgement about those facts, such as whether an
interface meets a post-quantum target or whether an algorithm is past its
transition date, is computed here at evaluation time from a versioned policy
(decision 0002). The result names the policy and its version, the date the
policy was applied, and every CBOM it read, each by SHA-256 digest. The result
points to the CBOMs; a CBOM never points to a result.

Three evaluation methods are implemented, selected by the policy's 'method':

  algorithm-transition  classify each disclosed algorithm against a dated
                        schedule (example: NIST IR 8547, final)
  readiness-gap         join a product record, a configured record and an
                        observation along correspondsTo, and place each
                        interface and purpose in one gap class
  edge-posture          join the two ends of a connection along connectsTo
                        (decision 0026), and say for each purpose whether the
                        connection meets the target and, if not, which end
                        limits it

Usage:
    python3 evaluate_policy.py <policy.json> <cbom.json> [<cbom.json> ...]
                               [--date YYYY-MM-DD] [--out result.json]
Exit: 0 evaluated, 2 usage error
"""
import datetime
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_cbom as V  # noqa: E402

RESULT_FORMAT = "pkic.cbom.policy-result"
RESULT_FORMAT_VERSION = "0.1"
LITERALS = {"none": "not-applicable", "deployment-defined": "not-fixed-by-product",
            "peer-defined": "decided-by-peer"}
NOT_ASSERTED = [
    "that the disclosed values are true; the policy was applied to what the CBOMs state",
    "anything about interfaces or algorithms the CBOMs do not disclose",
    "that the policy is right; it is an example, and its source should be checked",
    "anything after the evaluation date; the same facts give a different result under a later date or policy version",
]


def norm(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def load_classification(policy, policy_path):
    """Return the policy's classification entries and a record of where they came from.

    A policy may name a shared classification set under classificationSource.
    The set is read from the policy's own folder and must match the pinned
    digest, so a changed set cannot silently change a result. Inline entries
    are applied after the set's, so the policy's own entry wins for a name
    that both carry.
    """
    entries, source = [], None
    ref = policy.get("classificationSource")
    if ref:
        path = os.path.join(os.path.dirname(os.path.abspath(policy_path)), ref["file"])
        data = open(path, "rb").read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != ref["digest"]["value"]:
            raise SystemExit("classification set %s does not match the digest the policy pins" % ref["file"])
        cset = json.loads(data.decode("utf-8"))
        if cset.get("setId") != ref["setId"] or cset.get("version") != ref["version"]:
            raise SystemExit("classification set %s is %s %s, but the policy names %s %s" % (
                ref["file"], cset.get("setId"), cset.get("version"), ref["setId"], ref["version"]))
        entries += cset.get("entries", [])
        source = {"setId": ref["setId"], "version": ref["version"], "file": ref["file"],
                  "digest": {"alg": "SHA-256", "value": digest}}
    entries += policy.get("classification", [])
    return entries, source


def classifier(policy):
    table = {}
    for entry in policy.get("_entries", policy.get("classification", [])):
        for n in entry.get("names", []):
            table[norm(n)] = entry
    return lambda name: table.get(norm(name))


def as_list(v):
    if v is None:
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def doc_record(path, bom):
    data = open(path, "rb").read()
    product = V.extract_product(bom)
    return {"file": os.path.basename(path), "serialNumber": bom.get("serialNumber"),
            "version": bom.get("version"), "subject": product.get("identifier"),
            "subjectType": product.get("subjectType"), "stage": product.get("docStage"),
            "digest": {"alg": "SHA-256", "value": hashlib.sha256(data).hexdigest()}}


# --------------------------------------------------------------------------- #
# algorithm-transition                                                        #
# --------------------------------------------------------------------------- #
def schedule_for(policy, cls):
    for rule in policy.get("schedule", []):
        w = rule.get("when", {})
        if "quantumVulnerable" in w and w["quantumVulnerable"] != cls.get("quantumVulnerable"):
            continue
        s = cls.get("securityStrength")
        if "securityStrength" in w and s != w["securityStrength"]:
            continue
        if "securityStrengthBelow" in w and not (s is not None and s < w["securityStrengthBelow"]):
            continue
        if "securityStrengthAtLeast" in w and not (s is not None and s >= w["securityStrengthAtLeast"]):
            continue
        return rule
    return None


STRENGTH_KEYS = {"securityStrength", "securityStrengthBelow", "securityStrengthAtLeast"}


def strength_candidates(policy, cls):
    """The schedule rows that could apply to a classification that gives no
    strength: every row that matches on everything except strength and depends
    on strength. Empty when the classification gives a strength."""
    if cls.get("securityStrength") is not None:
        return []
    rows = []
    for rule in policy.get("schedule", []):
        w = rule.get("when", {})
        if "quantumVulnerable" in w and w["quantumVulnerable"] != cls.get("quantumVulnerable"):
            continue
        if STRENGTH_KEYS & set(w):
            rows.append(rule)
    return rows


def status_on(rule, date):
    if rule.get("status"):
        return rule["status"], None
    nxt = None
    status = "acceptable"
    for key, label in (("deprecatedAfter", "deprecated"), ("disallowedAfter", "disallowed")):
        after = rule.get(key)
        if not after:
            continue
        if date > after:
            status = label
        elif nxt is None:
            nxt = {"status": label, "after": after}
    return status, nxt


def algorithm_transition(policy, docs, date, registry):
    classify = classifier(policy)
    findings = []
    for path, bom in docs:
        for iface in V.extract_interfaces(bom, registry):
            for attr in policy["inputs"]["attributes"]:
                for value in as_list(iface.get(attr)):
                    finding = {"document": os.path.basename(path), "interface": iface["interfaceId"],
                               "attribute": attr, "value": value}
                    if value in LITERALS:
                        finding["status"] = LITERALS[value]
                    else:
                        cls = classify(value)
                        if not cls:
                            finding["status"] = "unclassified"
                        else:
                            rule = schedule_for(policy, cls)
                            finding.update({"family": cls.get("family"),
                                            "securityStrength": cls.get("securityStrength"),
                                            "quantumVulnerable": cls.get("quantumVulnerable")})
                            candidates = strength_candidates(policy, cls) if rule is None else []
                            if candidates:
                                # The name does not bind the key size or curve, and the
                                # schedule depends on strength. No row is chosen by an
                                # assumed strength (R2-32). Where every row that could
                                # apply gives the same status on the date, that status
                                # is reported; otherwise the finding is indeterminate.
                                possible = sorted({status_on(r, date)[0] for r in candidates})
                                finding["reason"] = ("the algorithm name does not bind the key size "
                                                     "or curve that its strength depends on")
                                if len(possible) == 1:
                                    finding["status"] = possible[0]
                                else:
                                    finding["status"] = "indeterminate-strength"
                                    finding["possibleStatuses"] = possible
                            else:
                                status, nxt = status_on(rule or {}, date)
                                finding["status"] = status
                                if nxt:
                                    finding["nextTransition"] = nxt
                    findings.append(finding)
    summary = {}
    for f in findings:
        summary[f["status"]] = summary.get(f["status"], 0) + 1
    return findings, summary


# --------------------------------------------------------------------------- #
# readiness-gap                                                               #
# --------------------------------------------------------------------------- #
def meets(policy_target, name, classify):
    cls = classify(name)
    if not cls:
        return False
    if "quantumVulnerable" in policy_target and cls.get("quantumVulnerable") != policy_target["quantumVulnerable"]:
        return False
    fams = policy_target.get("familyIn")
    return not fams or cls.get("family") in fams


def quantum_vulnerable(name, classify):
    return bool((classify(name) or {}).get("quantumVulnerable"))


def unclassified(values, classify):
    """The algorithm names among the values that the classification set does not know."""
    out = []
    for v in values:
        if v not in LITERALS and v != "unknown" and v not in out and not classify(v):
            out.append(v)
    return out


def decide_with_unknowns(decide, target, classify, names):
    """Place a finding when some of its names may be missing from the classification set.

    An unknown name is not evidence that the target is missed. The finding is placed as if no unknown name met the
    target, as if every one did, and as if one of them did or did not. If the class is always the same, the unknown
    names do not matter. If it differs, the class cannot be stated, and the finding says which are possible (R2-59)."""
    def given(met):
        return decide(lambda v: v in met or meets(target, v, classify))
    first = given([])
    cases = [[], names] + [[n] for n in names] + [[m for m in names if m != n] for n in names]
    possible = sorted({given(met)[0] for met in cases})
    return first, possible if len(possible) > 1 else None


def readiness_gap(policy, docs, date, registry):
    classify = classifier(policy)
    by_stage = {}
    for path, bom in docs:
        stage = V.extract_product(bom).get("docStage")
        by_stage[stage] = (path, bom, {i["interfaceId"]: i for i in V.extract_interfaces(bom, registry)})

    def target_of(iface):
        _doc, ref = V.split_bomlink(iface.get("correspondsTo"))
        return ref

    prod = by_stage.get("implemented", (None, None, {}))[2]
    conf = by_stage.get("configured", (None, None, {}))[2]
    obs = by_stage.get("observed", (None, None, {}))[2]
    rows, seen_conf, seen_prod = [], set(), set()
    for oid, o in obs.items():
        c = conf.get(target_of(o)) if target_of(o) in conf else None
        p = prod.get(target_of(c)) if c is not None and target_of(c) in prod else \
            (prod.get(target_of(o)) if target_of(o) in prod else None)
        rows.append((p, c, o))
        if c is not None:
            seen_conf.add(c["interfaceId"])
        if p is not None:
            seen_prod.add(p["interfaceId"])
    for cid, c in conf.items():
        if cid in seen_conf:
            continue
        p = prod.get(target_of(c)) if target_of(c) in prod else None
        rows.append((p, c, None))
        if p is not None:
            seen_prod.add(p["interfaceId"])
    for pid, p in prod.items():
        if pid not in seen_prod:
            rows.append((p, None, None))

    findings = []
    for p, c, o in rows:
        name = (p or c or o)["interfaceId"]
        for purpose, spec in policy["purposes"].items():
            attr, cap_attr, target = spec["attribute"], spec["capabilityAttribute"], spec["target"]
            vp = as_list(p.get(attr)) if p else []
            vc = as_list(c.get(attr)) if c else []
            vo = as_list(o.get(attr)) if o else []
            capability = as_list(p.get(cap_attr)) + vp if p else []
            entry = ((p or {}).get("_groups") or {}).get("capabilityByPurpose", {}).get(purpose, {})
            finding = {"interface": {"implemented": p["interfaceId"] if p else None,
                                     "configured": c["interfaceId"] if c else None,
                                     "observed": o["interfaceId"] if o else None},
                       "purpose": purpose,
                       "evidence": {"implemented": vp or None, "capability": capability or None,
                                    "configured": vc or None, "observed": vo or None}}
            latest = vo if o else vc
            latest_iface = o or c
            stages_present = [v for v in (vp, vc, vo) if v]

            status = entry.get("capabilityStatus")
            # The producer's statement that nothing has to change does not stand against a quantum-vulnerable name.
            exposed = sorted({v for v in capability + vc + vo if quantum_vulnerable(v, classify)})

            def decide(met):
                """The class and an optional note, for one way of judging whether a name meets the target."""
                if (conf or obs) and not (c or o):
                    return "not-deployed", None
                if latest_iface is not None and all(as_list(latest_iface.get(a)) == ["none"]
                                                    for a in ("keyExchange", "encryption", "authentication")):
                    return "unprotected", None
                if stages_present and all(v == ["none"] for v in stages_present):
                    return "not-applicable", None
                if status == "not-applicable" and not (latest and latest != ["none"]):
                    return "not-applicable", None
                if latest and latest != ["none"] and all(met(v) for v in latest):
                    return "target-met", None if o else "configured, not observed"
                if status == "no-change-needed" and not exposed:
                    return "target-met", "the product record states that this purpose needs no change"
                if c and any(met(v) for v in vc) and o and not all(met(v) for v in vo):
                    return "enabled-not-negotiated", None
                if any(met(v) for v in capability) or status == "available":
                    return ("capable-not-enabled" if (c or o) else "capable"), None
                if p is None:
                    return "unknown", "no product record to say what the product can do"
                return "not-capable", None

            names = unclassified(capability + vc + vo, classify)
            (cls, note), possible = decide_with_unknowns(decide, target, classify, names)
            if names:
                finding["unclassified"] = names
            if possible:
                cls, note = "unknown", "the classification set does not know every name that decides the class"
                finding["possibleClasses"] = possible
            if status == "no-change-needed" and exposed:
                note = "the product record states that no change is needed, but %s is quantum-vulnerable" % exposed[0]
            if note:
                finding["note"] = note
            if cls in ("not-capable", "capable", "capable-not-enabled") and entry:
                finding["productCapability"] = {k: entry[k] for k in
                                                ("capabilityStatus", "blockedBy", "roadmapRef") if k in entry}
            finding["class"] = cls
            findings.append(finding)
    summary = {}
    for f in findings:
        summary[f["class"]] = summary.get(f["class"], 0) + 1
    return findings, summary


UNDECIDED = ("peer-defined", "deployment-defined", "unknown")


def edge_posture(policy, docs, date, registry):
    """Join the two ends of each connection and find which end limits it.

    A connection has no record of its own. Each end is described by its own
    operator's records, and a connectsTo pointer (deployment-disclosure I4)
    on either end joins them. An end is a subject and an interface id; its
    configured record says what it permits and its observed record, if
    supplied, says what was negotiated. The finding is computed here and dated
    with the evaluation. No CBOM stores it (decisions 0002 and 0026)."""
    classify = classifier(policy)
    index, products = {}, {}
    for path, bom in docs:
        prod = V.extract_product(bom)
        ifaces = {i["interfaceId"]: i for i in V.extract_interfaces(bom, registry)}
        index[(prod.get("identifier"), prod.get("docStage"))] = ifaces

    def product_entry(rec):
        doc, ref = V.split_bomlink((rec or {}).get("correspondsTo"))
        entry = registry.get(doc) if doc else None
        if not entry or V.extract_product(entry["bom"]).get("docStage") != "implemented":
            return None
        for i in V.extract_interfaces(entry["bom"], registry):
            if i["interfaceId"] == ref:
                return i
        return None

    edges, unresolved = {}, []
    for path, bom in docs:
        subject = V.extract_product(bom).get("identifier")
        for i in V.extract_interfaces(bom, registry):
            for v in as_list(i.get("connectsTo")):
                if v == "peer-not-recorded":
                    continue
                doc, ref = V.split_bomlink(v)
                entry = registry.get(doc) if doc else None
                if not entry:
                    unresolved.append({"statedIn": os.path.basename(path), "interface": i["interfaceId"],
                                       "connectsTo": v})
                    continue
                if ref not in [x["interfaceId"] for x in V.extract_interfaces(entry["bom"], registry)]:
                    unresolved.append({"statedIn": os.path.basename(path), "interface": i["interfaceId"],
                                       "connectsTo": v, "missing": True})
                    continue
                peer_subject = V.extract_product(entry["bom"]).get("identifier")
                key = tuple(sorted([(subject, i["interfaceId"]), (peer_subject, ref)]))
                edges.setdefault(key, set()).add(os.path.basename(path))

    findings = []
    for key, stated_in in sorted(edges.items()):
        ends = []
        for subject, iid in key:
            conf = index.get((subject, "configured"), {}).get(iid)
            obs = index.get((subject, "observed"), {}).get(iid)
            ends.append({"subject": subject, "interface": iid, "configured": conf, "observed": obs,
                         "product": product_entry(conf) or product_entry(obs)})
        for purpose, spec in policy["purposes"].items():
            attr, target = spec["attribute"], spec["target"]
            rows, negotiated = [], []
            for e in ends:
                permits = as_list(e["configured"].get(attr)) if e["configured"] else None
                if permits and any(p in UNDECIDED for p in permits):
                    permits = None
                seen = as_list(e["observed"].get(attr)) if e["observed"] else []
                negotiated += [s for s in seen if s not in negotiated]
                rows.append({"end": "%s#%s" % (e["subject"], e["interface"]),
                             "records": [s for s in ("configured", "observed") if e[s]],
                             "permits": permits, "observed": seen or None})
            finding = {"edge": {"ends": [r["end"] for r in rows], "statedIn": sorted(stated_in)},
                       "purpose": purpose, "ends": rows, "negotiated": negotiated or None}
            latest = [e["observed"] or e["configured"] for e in ends]

            def decide(met):
                """The class and, for each end, whether it permits the target."""
                known = [None if r["permits"] is None else any(met(p) for p in r["permits"]) for r in rows]
                if any(l is not None and all(as_list(l.get(a)) == ["none"]
                                             for a in ("keyExchange", "encryption", "authentication"))
                       for l in latest):
                    cls = "unprotected"
                elif all(r["permits"] == ["none"] for r in rows):
                    cls = "not-applicable"
                elif negotiated and all(met(v) for v in negotiated):
                    cls = "target-met"
                elif all(k is True for k in known):
                    if negotiated:
                        cls = "fallback-or-intermediary"
                    else:
                        common = [p for p in rows[0]["permits"] if met(p) and
                                  norm(p) in {norm(q) for q in rows[1]["permits"]}]
                        cls = "target-met" if common else "no-common-target"
                elif known.count(True) == 1 and known.count(False) == 1:
                    cls = "limited-by-end"
                elif all(k is False for k in known):
                    cls = "neither-end-permits"
                else:
                    cls = "limit-unknown"
                return cls, known

            names = unclassified([v for r in rows for v in r["permits"] or []] + negotiated, classify)
            (cls, known), possible = decide_with_unknowns(decide, target, classify, names)
            for r, k in zip(rows, known):
                r["permitsTarget"] = None if k is False and any(v in names for v in r["permits"]) else k
            if names:
                finding["unclassified"] = names
            if possible:
                cls = "limit-unknown"
                finding["possibleClasses"] = possible
                finding["note"] = "the classification set does not know every name that decides the class"
            elif cls == "target-met" and not negotiated:
                finding["note"] = "configured at both ends, not observed"
            elif cls == "limited-by-end":
                lim = ends[known.index(False)]
                finding["limitedBy"] = "%s#%s" % (lim["subject"], lim["interface"])
                entry = ((lim["product"] or {}).get("_groups") or {}).get("capabilityByPurpose", {}).get(purpose, {})
                if entry:
                    finding["productCapability"] = {k: entry[k] for k in
                                                    ("capabilityStatus", "blockedBy", "roadmapRef") if k in entry}
            elif cls == "limit-unknown":
                finding["note"] = "no configured record states what %s permits" % " and ".join(
                    r["end"] for r in rows if r["permits"] is None)
            finding["class"] = cls
            findings.append(finding)
    for u in unresolved:
        if u.get("missing"):
            findings.append({"edge": {"ends": None, "statedIn": [u["statedIn"]]}, "class": "peer-not-found",
                             "note": "%s names %s, which is not an interface in that document"
                                     % (u["interface"], u["connectsTo"])})
        else:
            findings.append({"edge": {"ends": None, "statedIn": [u["statedIn"]]}, "class": "peer-not-supplied",
                             "note": "%s names %s, and that document was not supplied"
                                     % (u["interface"], u["connectsTo"])})
    summary = {}
    for f in findings:
        summary[f["class"]] = summary.get(f["class"], 0) + 1
    return findings, summary


METHODS = {"algorithm-transition": algorithm_transition, "readiness-gap": readiness_gap,
           "edge-posture": edge_posture}


def evaluate(policy_path, cbom_paths, date):
    policy = json.load(open(policy_path, encoding="utf-8"))
    policy["_entries"], class_source = load_classification(policy, policy_path)
    method = METHODS.get(policy.get("method"))
    if not method:
        raise SystemExit("unknown policy method %r" % policy.get("method"))
    registry = V.Registry()
    docs = []
    for p in cbom_paths:
        docs.append((p, registry.add(p)))
    findings, summary = method(policy, docs, date, registry)
    pdata = open(policy_path, "rb").read()
    return {
        "resultFormat": RESULT_FORMAT, "resultFormatVersion": RESULT_FORMAT_VERSION,
        "policy": {"policyId": policy.get("policyId"), "version": policy.get("version"),
                   "file": os.path.basename(policy_path),
                   "digest": {"alg": "SHA-256", "value": hashlib.sha256(pdata).hexdigest()},
                   **({"classificationSource": class_source} if class_source else {})},
        "evaluationDate": date,
        "documents": [doc_record(p, b) for p, b in docs],
        "summary": summary,
        "findings": findings,
        "notAsserted": NOT_ASSERTED,
    }


def main(argv):
    args, date, out, i = [], datetime.date.today().isoformat(), None, 1
    while i < len(argv):
        if argv[i] == "--date":
            date, i = argv[i + 1], i + 2
            continue
        if argv[i] == "--out":
            out, i = argv[i + 1], i + 2
            continue
        args.append(argv[i])
        i += 1
    if len(args) < 2:
        print(__doc__)
        return 2
    result = evaluate(args[0], args[1:], date)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if out:
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
