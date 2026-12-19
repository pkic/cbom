"""Everything the page shows that does not depend on one chosen profile.

inspect() returns the facts about the document, the depth it reaches, the profiles that fit it with
their verdicts, the quality checks, and the data for the Map and Contents tabs. Verdicts come from
validate_cbom.py, as in checker_core.py.
"""
import json
import os

import checker_core as C
import quality as Q
import validate_cbom as V

P = "pkic:profile:"
IN_USE = (("keyExchange", "key exchange"), ("encryption", "encryption"), ("authentication", "authentication"),
          ("keyWrapping", "key wrapping"), ("integrityProtection", "integrity"))
SUPPORTED = (("keyExchangeSupported", "key exchange"), ("authenticationSupported", "authentication"),
             ("keyWrappingSupported", "key wrapping"))
STANDS_FOR = {"none": "No algorithm", "peer-defined": "Chosen by the other side",
              "deployment-defined": "Chosen by the operator",
              "authenticated-encryption": "Part of the encryption"}


def unmet(report, level="MUST"):
    """The number of different rules of a level that are not met."""
    rows = report["product"] + report["references"] + [r for i in report["interfaces"] for r in i["rows"]]
    return len({C.split_id(r["id"])[0] for r in rows if r["level"] == level and not r["ok"]})


def fit(profile, product):
    """(state, reason): whether the profile is meant for a document like this one."""
    subject, stage = product.get("subjectType"), product.get("docStage")
    subjects, stages = list(V.subject_types(profile)), profile["scope"]["lifecycleStages"]
    if subject and subject not in subjects:
        return "no", "It is for a %s. This CBOM describes a %s." % (" or ".join(subjects), subject)
    if stage and stage not in stages:
        return "no", "It is for the stage %s. This CBOM is at the stage %s." % (" or ".join(stages), stage)
    if not subject or not stage:
        missing = [w for w, v in (("the type of subject", subject), ("the stage", stage)) if not v]
        return "unsure", "The CBOM does not state %s, so the checker cannot tell whether this profile fits." \
            % " or ".join(missing)
    return "yes", ""


def inspect(bom_path, root, here):
    bom = C.read(bom_path)
    load = lambda name: json.load(open(os.path.join(here, name), encoding="utf-8"))
    catalogue = [p for p in load("profiles.json")["profiles"]]
    loaded = [(p, V.load_profile(os.path.join(root, p["file"]))[0]) for p in catalogue]
    entry_profile, baseline = loaded[0][1], loaded[1][1]
    registry = V.Registry()
    registry.add(bom_path)
    gate = V.check_format(bom, entry_profile)
    facts = {"specVersion": bom.get("specVersion"), "format": gate}
    if not gate["ok"]:
        return {"refused": gate["detail"], "facts": facts}
    try:
        product = V.extract_product(bom, registry)
        interfaces = V.extract_interfaces(bom, registry)
        subject, entries, _n = V.document_parts(bom)
        runs = [V.validate(bom, profile, registry) for _p, profile in loaded]
        known = {C.rule_name(k, r) for _p, profile in loaded for k, r in C.rule_index(profile).values()}
        known |= {"subjectType", "subjectIdentifier", "interfaceId"}
        quality = Q.run(bom, product, interfaces, entries, known, Q.Registry(load("registry-names.json")),
                        load("quality.json"))
        facts.update(document_facts(bom, product, subject, interfaces))
        linked = Q.linked_refs(bom, entries, interfaces)
        result = {"facts": facts, "quality": quality,
                  "map": build_map(bom, entries, interfaces, linked, runs, product, baseline),
                  "contents": build_contents(bom, entries, interfaces, linked)}
    except Exception as err:
        raise C.InputProblem("This file says it is CycloneDX, but part of it does not have the structure "
                             "CycloneDX defines, so it could not be evaluated (%s: %s). Check it against the "
                             "CycloneDX schema first." % (type(err).__name__, err))

    result["profiles"] = []
    for (p, profile), (verdict, report) in zip(loaded, runs):
        state, reason = fit(profile, product)
        result["profiles"].append(dict(
            p, title=profile["title"], version=profile["version"], verdict=verdict, unmet=unmet(report),
            advice=unmet(report, "SHOULD"), fits=state, reason=reason,
            basedOn=[q["name"] for q, other in loaded
                     if V.profile_tag(other) in profile.get("_chain", [])[:-1]]))
    result["depth"] = depth(result["profiles"], interfaces, entries)
    result["next"] = suggestion(result["profiles"])
    return result


# --------------------------------------------------------------------------- #
# Overview                                                                    #
# --------------------------------------------------------------------------- #
def document_facts(bom, product, subject, interfaces):
    meta, who = bom.get("metadata") or {}, product.get("authorship") or {}
    return {"name": subject.get("name"), "version": subject.get("version"), "description": subject.get("description"),
            "identifier": product.get("identifier") or ", ".join(n for n, _m in product.get("partNumbers") or []),
            "subjectType": product.get("subjectType"), "stage": product.get("docStage"),
            "coverage": product["attrs"].get("coverage"), "timestamp": meta.get("timestamp"),
            "author": Q.responsible(bom, product), "supplier": who.get("supplier"), "tools": Q.tool_names(bom),
            "serial": bom.get("serialNumber"), "revision": bom.get("version"),
            "cited": len(product.get("cited") or []),
            "unresolved": len({v for i in interfaces for v in i["_unresolved"].values()})}


def depth(profiles, interfaces, entries):
    """How much the document discloses, as steps that each contain the one before (decision 0019)."""
    lists_assets = bool(interfaces) or any(V._asset_type(e) for e in entries)
    steps = [{"name": "Asset list", "reached": lists_assets,
              "detail": "It lists cryptographic assets" if lists_assets else "It lists no cryptographic asset"}]
    for p in profiles[:2]:
        reached = p["verdict"] == "conforms" and steps[-1]["reached"]
        steps.append({"name": p["name"], "reached": reached, "file": p["file"],
                      "detail": "It meets the %s profile" % p["name"].lower() if reached else
                      p["reason"] if p["fits"] == "no" else "%s to go" % Q.count(p["unmet"], "required item")})
    done = [s for s in steps if s["reached"]]
    return {"steps": steps, "reached": done[-1]["name"] if done else "None"}


def suggestion(profiles):
    """The profile to work on next: the first step or use that fits and is not met yet."""
    for kind in ("depth", "use"):
        for p in profiles:
            if p["kind"] == kind and p.get("suggest", True) and p["fits"] != "no" and p["verdict"] != "conforms":
                return p["file"]
    return next((p["file"] for p in profiles[:2][::-1] if p["fits"] != "no"), profiles[0]["file"])


# --------------------------------------------------------------------------- #
# Map                                                                         #
# --------------------------------------------------------------------------- #
def names(value):
    return [str(v) for v in V._as_list(value) if V.present(v)]


def build_map(bom, entries, interfaces, linked, runs, product, baseline):
    """Three columns: where cryptography is used, what is used, and what implements it."""
    by_ref = {e.get("bom-ref"): e for e in entries}
    purls = {V.purl_of(e): Q.name_of(e) for e in entries if V.purl_of(e)}
    use_baseline = fit(baseline, product)[0] != "no"
    report = runs[1 if use_baseline else 0][1]
    graph = Q.links(bom, entries)
    left, middle, right, edges = [], {}, {}, []

    def algorithm(name):
        key = "a:" + name
        middle.setdefault(key, {"id": key, "label": STANDS_FOR.get(name, name), "literal": name in STANDS_FOR,
                                "linked": False})
        return middle[key]

    def edge(a, b, how, job=""):
        for e in edges:
            if e["from"] == a and e["to"] == b:
                if how == "in use":
                    e["how"] = how
                if job and job not in e["jobs"]:
                    e["jobs"].append(job)
                return
        edges.append({"from": a, "to": b, "how": how, "jobs": [job] if job else []})

    algorithm_refs = {e.get("bom-ref"): Q.name_of(e) for e in entries if V._asset_type(e) == "algorithm"}
    for n, i in enumerate(interfaces):
        el, key = i["_element"], "i:%d" % n
        gaps = [r["attribute"] for r in report["interfaces"][n]["rows"] if r["level"] == "MUST" and not r["ok"]]
        left.append({"id": key, "label": Q.name_of(el), "ref": el.get("bom-ref"), "linked": True,
                     "type": i.get("interfaceType") or "type not stated", "declared": True, "gaps": V._unique(gaps),
                     "protocol": " ".join(names(i.get("protocol")) + names(i.get("protocolVersion")))})
        stated = set()
        for how, table in (("in use", IN_USE), ("supported", SUPPORTED)):
            for attr, job in table:
                for name in names(i.get(attr)):
                    if how == "supported" and name == "none":
                        continue
                    algorithm(name)["linked"] = True
                    edge(key, "a:" + name, how, job)
                    stated.add(name)
        # Algorithms the interface leads to through a protocol, key or certificate. Other interfaces
        # are not followed: what they use is drawn at their own place.
        own = {x["_element"].get("bom-ref") for x in interfaces}
        local = {r: t for r, t in graph.items() if r not in own or r == el.get("bom-ref")}
        for r in Q.reach(local, [el.get("bom-ref")]) & set(algorithm_refs):
            if algorithm_refs[r] not in stated:
                algorithm(algorithm_refs[r])["linked"] = True
                edge(key, "a:" + algorithm_refs[r], "in use", "through a key, certificate or protocol")
        for purl in names(i.get("implementingLibrary")):
            lib = "l:" + purl
            right.setdefault(lib, {"id": lib, "label": purls.get(purl) or purl.split("?")[0].split("/")[-1], "purl": purl,
                                   "linked": True})
            edge(key, lib, "in use", "implements it")

    if not interfaces:  # a scan: show the protocols it found as places that may be interfaces
        for n, e in enumerate(x for x in entries if V._asset_type(x) == "protocol"):
            key = "i:%d" % n
            left.append({"id": key, "label": Q.name_of(e), "ref": e.get("bom-ref"), "linked": True, "declared": False,
                         "type": "protocol, not declared as an interface", "gaps": [], "protocol": ""})
            for r in Q.reach(graph, [e.get("bom-ref")]) & set(algorithm_refs):
                algorithm(algorithm_refs[r])["linked"] = True
                edge(key, "a:" + algorithm_refs[r], "in use", "linked in the file")

    for r, name in algorithm_refs.items():
        node = algorithm(name)
        node["linked"] = node["linked"] or r in linked
    for e in entries:
        if e.get("type") == "library":
            purl = V.purl_of(e)
            if "l:" + str(purl) not in right:
                right["l:" + str(purl or e.get("bom-ref"))] = {"id": "l:" + str(purl or e.get("bom-ref")), "label": Q.name_of(e),
                                                              "purl": purl, "linked": False}
    return {"interfaces": left, "algorithms": list(middle.values()), "libraries": list(right.values()), "edges": edges,
            "gapsFrom": "Baseline" if use_baseline else "Entry"}


# --------------------------------------------------------------------------- #
# Contents                                                                    #
# --------------------------------------------------------------------------- #
def build_contents(bom, entries, interfaces, linked):
    def text(i, attr):
        if V.present(i.get(attr)):
            return ", ".join(STANDS_FOR.get(v, v) if v != "authenticated-encryption" else v for v in names(i[attr]))
        mark = i["_disclosure"].get(attr)
        return "(%s)" % mark if mark else ""

    tables, declared = [], {id(i["_element"]) for i in interfaces}

    def table(title, columns, rows):
        if rows:
            tables.append({"title": title, "columns": columns, "rows": rows})

    table("Interfaces", ["Name", "Type", "Protocol", "Key exchange", "Encryption", "Authentication", "Library"],
          [[Q.name_of(i["_element"]), text(i, "interfaceType"), (text(i, "protocol") + " " + text(i, "protocolVersion")).strip(),
            text(i, "keyExchange"), text(i, "encryption"), text(i, "authentication"),
            text(i, "implementingLibrary") or ("(in a cited document)" if "implementingLibrary" in i["_unresolved"] else "")]
           for i in interfaces])
    kinds = {}
    for e in entries:
        if id(e) not in declared:
            kinds.setdefault(V._asset_type(e) or e.get("type") or "other", []).append(e)

    yes = lambda e: "yes" if e.get("bom-ref") in linked else "no"
    table("Algorithms", ["Name", "Primitive", "Parameters", "Linked"], [
        [Q.name_of(e), V._primitive(e) or "",
         str(e["cryptoProperties"].get("algorithmProperties", {}).get("parameterSetIdentifier") or
             e["cryptoProperties"].get("algorithmProperties", {}).get("ellipticCurve") or
             e["cryptoProperties"].get("algorithmProperties", {}).get("curve") or ""), yes(e)]
        for e in kinds.pop("algorithm", [])])
    table("Protocols and configurations", ["Name", "Protocol", "Version", "Linked"], [
        [Q.name_of(e), str(e["cryptoProperties"].get("protocolProperties", {}).get("type") or ""),
         str(e["cryptoProperties"].get("protocolProperties", {}).get("version") or ""), yes(e)]
        for e in kinds.pop("protocol", [])])
    table("Keys and other material", ["Name", "Type", "Size", "Linked"], [
        [Q.name_of(e), str(e["cryptoProperties"].get("relatedCryptoMaterialProperties", {}).get("type") or ""),
         str(e["cryptoProperties"].get("relatedCryptoMaterialProperties", {}).get("size") or ""), yes(e)]
        for e in kinds.pop("related-crypto-material", [])])
    table("Certificates", ["Name", "Subject", "Valid until", "Linked"], [
        [Q.name_of(e), str(e["cryptoProperties"].get("certificateProperties", {}).get("subjectName") or ""),
         str(e["cryptoProperties"].get("certificateProperties", {}).get("notValidAfter") or ""), yes(e)]
        for e in kinds.pop("certificate", [])])
    table("Libraries", ["Name", "Version", "Package URL"], [
        [Q.name_of(e), str(e.get("version") or ""), V.purl_of(e) or ""] for e in kinds.pop("library", [])])
    table("Other elements", ["Name", "Type", "bom-ref"], [
        [Q.name_of(e), kind, str(e.get("bom-ref") or "")] for kind, es in kinds.items() for e in es])
    refs = [("the document", r) for r in V.refs_of(bom)] + \
           [(Q.name_of(i["_element"]), r) for i in interfaces for r in V.refs_of(i["_element"])]
    table("References", ["From", "Purpose", "Type", "Address"], [
        [where, V.ref_props(r).get("context") or "", str(r.get("type") or ""), str(r.get("url") or "")] for where, r in refs])
    return tables


def inspect_json(bom_path, root, here):
    return C.as_json(inspect, bom_path, root, here)
