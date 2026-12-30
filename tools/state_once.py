"""State a library's implementation facts once, on the library (decision 0022, K9).

An interface inherits these facts from the library that provides it. The builders call state_once()
on a finished CycloneDX 2.0 document, so that a fact shared by most interfaces of a library is written
on the library, and an interface keeps only a value that differs. No effective value changes:
tests/check-state-once.py checks this.
"""
import collections

P = "pkic:profile:"
# Kept in step with INHERITABLE in docs/methodology/validate_cbom.py by tests/check-state-once.py.
INHERITABLE = ("moduleValidationScheme", "moduleValidationRef", "executionEnvironment",
               "enablementMethod", "availableFromVersion", "transitionMode")


def _fact(name):
    """The inheritable fact that a property belongs to: an attribute, or one purpose of the capability group."""
    rest = name[len(P):] if name.startswith(P) else ""
    if rest in INHERITABLE:
        return rest
    parts = rest.split(":")
    return "purpose:" + parts[1] if len(parts) == 3 and parts[0] == "capabilityByPurpose" else None


def _facts(component):
    out = collections.OrderedDict()
    for p in component.get("properties", []):
        key = _fact(p["name"])
        if key:
            out.setdefault(key, []).append((p["name"], p["value"]))
    return out


def _may_move(key, value, count, users):
    """Whether a value that `count` of a library's interfaces share may be written on the library.

    A library that supports ML-KEM must not carry "key establishment: not planned" because most interfaces of the
    product do not use it. That is a statement about the product, and it stays on the interfaces. "Not applicable"
    moves only if it holds for every interface that the library provides (decision 0030)."""
    if not key.startswith("purpose:"):
        return True
    status = next((v for n, v in value if n.endswith(":capabilityStatus")), None)
    return status != "not-planned" and (status != "not-applicable" or count == users)


def state_once(doc):
    """Move each shared fact to its library. Changes the document in place and returns it."""
    components = {c["bom-ref"]: c for c in doc["inventories"][0]["components"]}
    for dep in doc.get("dependencies", []):
        lib = components.get(dep["ref"])
        users = [components[r] for r in dep.get("provides", []) if r in components]
        if lib is None or len(users) < 2:
            continue
        stated, facts = _facts(lib), [_facts(u) for u in users]
        moved = []
        for key in facts[0]:
            # A fact that one interface does not state is left alone: that interface would inherit a claim
            # that nobody made for it.
            if key in stated or any(key not in f for f in facts):
                continue
            shared = [(v, n) for v, n in collections.Counter(tuple(f[key]) for f in facts).most_common()
                      if n > 1 and _may_move(key, v, n, len(users))]
            if not shared:
                continue
            value = shared[0][0]
            moved += [{"name": n, "value": v} for n, v in value]
            names = {n for n, _ in value}
            for user, f in zip(users, facts):
                if tuple(f[key]) == value:
                    user["properties"] = [p for p in user["properties"] if p["name"] not in names]
        if moved:
            lib["properties"] = lib.get("properties", []) + moved
    return doc
