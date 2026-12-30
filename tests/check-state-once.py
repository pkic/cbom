#!/usr/bin/env python3
"""Check tools/state_once.py, which writes a library's facts once (decision 0022, K9).

1. It moves the same attributes that validate_cbom.py lets an interface inherit.
2. On every example, it changes no effective attribute value.
3. It leaves a fact alone if one of the library's interfaces does not state it.

Usage:  python3 tests/check-state-once.py
"""
import copy
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "docs", "methodology"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import state_once as S  # noqa: E402
import validate_cbom as V  # noqa: E402

failures = 0


def report(ok, label):
    global failures
    print("    %s %s" % ("ok  " if ok else "FAIL", label))
    failures += not ok


def effective(doc):
    return [{k: v for k, v in i.items() if k not in ("_element", "_sources")} for i in V.extract_interfaces(doc)]


print("  Library facts stated once")
report(S.INHERITABLE == V.INHERITABLE, "the attributes are the ones the validator lets an interface inherit")

records, changed = 0, []
for path in sorted(glob.glob(os.path.join(ROOT, "docs/methodology/examples/*.cdx.json")) +
                   glob.glob(os.path.join(ROOT, "drafts/*/examples/*.cdx.json"))):
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    if doc.get("specVersion") != "2.0":
        continue
    records += 1
    if effective(S.state_once(copy.deepcopy(doc))) != effective(doc):
        changed.append(os.path.basename(path))
report(records > 50 and not changed, "no effective value changes in %d records %s" % (records, changed or ""))


def prop(name, value):
    return {"name": S.P + name, "value": value}


doc = {"specVersion": "2.0", "inventories": [{"subject": {}, "components": [
    {"type": "library", "bom-ref": "lib"},
    {"type": "service", "bom-ref": "a", "properties": [prop("interfaceType", "service"), prop("transitionMode", "unknown"),
                                                       prop("executionEnvironment", "software")]},
    {"type": "service", "bom-ref": "b", "properties": [prop("interfaceType", "service"),
                                                       prop("executionEnvironment", "software")]}]}],
       "dependencies": [{"ref": "lib", "provides": ["a", "b"]}]}
before = effective(copy.deepcopy(doc))
lib = S.state_once(doc)["inventories"][0]["components"][0]
report([p["name"] for p in lib["properties"]] == [S.P + "executionEnvironment"] and effective(doc) == before,
       "a shared fact moves, and a fact that one interface does not state stays where it is")


def purpose(name, status):
    return prop("capabilityByPurpose:%s:capabilityStatus" % name, status)


def shared(*statuses):
    """The status that the library ends up with when its interfaces state these."""
    refs = [chr(97 + i) for i in range(len(statuses))]
    d = {"specVersion": "2.0", "inventories": [{"subject": {}, "components": [{"type": "library", "bom-ref": "lib"}] + [
        {"type": "service", "bom-ref": r, "properties": [prop("interfaceType", "service"), purpose("encryption", s)]}
        for r, s in zip(refs, statuses)]}], "dependencies": [{"ref": "lib", "provides": refs}]}
    was = effective(copy.deepcopy(d))
    lib_ = S.state_once(d)["inventories"][0]["components"][0]
    return [p["value"] for p in lib_.get("properties", [])] if effective(d) == was else "changed"


report(shared("not-planned", "not-planned", "not-planned") == [], "a library never carries not-planned")
report(shared("not-planned", "not-planned", "not-planned", "available", "available") == ["available"],
       "the most common value that may move is the one that moves")
report(shared("not-applicable", "not-applicable", "available") == [] and
       shared("not-applicable", "not-applicable") == ["not-applicable"],
       "not-applicable moves only if it holds for every interface of the library")
sys.exit(1 if failures else 0)
