#!/usr/bin/env python3
"""Check how the example policies treat algorithm names that the classification set does not know (R2-59).

1. The OpenSSH, nginx and PostgreSQL lab records get the expected readiness-gap classes.
2. A name that is not in the set is listed, and the class is 'unknown' only where the name decides it.
3. The same for the edge-posture method, whose class is then 'limit-unknown'.

Usage:  python3 tests/check-policy-names.py
"""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
sys.path.insert(0, M)
import evaluate_policy as E  # noqa: E402

GAP = os.path.join(M, "policies", "policy-readiness-gap.policy.json")
EDGE = os.path.join(M, "policies", "policy-edge-posture.policy.json")
KE, EA = "key-establishment", "entity-authentication"
ENN, CNE = "enabled-not-negotiated", "capable-not-enabled"
failures = 0


def report(label, got, want):
    global failures
    failures += got != want
    print("    %s %s%s" % ("ok  " if got == want else "FAIL", label, "" if got == want else ": %r, expected %r" % (got, want)))


def lab(product, stem, folder, case):
    ex = os.path.join(ROOT, "drafts", folder, "examples")
    return [os.path.join(ex, n) for n in ("cbom-%s-product.cdx.json" % product, "cbom-%s-lab-%s-configured.cdx.json" % (stem, case),
                                          "cbom-%s-lab-%s-observed.cdx.json" % (stem, case))]


def gap(paths, interface, purpose):
    r = E.evaluate(GAP, paths, "2026-12-28")
    return next(f for f in r["findings"] if f["interface"]["implemented"] == interface and f["purpose"] == purpose)


SSH = {"default": (ENN, ENN), "classical-first": (ENN, ENN), "classical-only": (CNE, ENN), "old-host-keys": (ENN, CNE)}
for case, want in SSH.items():
    p = lab("openssh-10.7p1", "openssh", "openssh-lifecycle", case)
    report("OpenSSH %s" % case, tuple(gap(p, "svc-ssh", x)["class"] for x in (KE, EA)), want)
for case, want in {"default": ENN, "hybrid-off": CNE, "hybrid-not-preferred": ENN}.items():
    report("nginx %s" % case, gap(lab("nginx-1.30.6", "nginx", "nginx-lifecycle", case), "svc-tls", KE)["class"], want)
pg = lab("postgresql-18.7", "postgresql", "postgres-lifecycle", "tls-hybrid")
f = gap(pg, "svc-login", EA)
report("PostgreSQL password login: the record states that no change is needed, and the unknown name is still listed",
       (f["class"], "SCRAM-SHA-256" in f["unclassified"]), ("target-met", True))
report("PostgreSQL server key: key establishment does not arise at a file store", gap(pg, "sto-serverkey", KE)["class"],
       "not-applicable")


def restated(paths, interface, purpose, status, work, **attributes):
    """Copies of the records in which the product record gives one purpose another status."""
    pre, out = "pkic:profile:", []
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            bom = json.load(fh)
        if p.endswith("-product.cdx.json"):
            c = next(c for c in bom["inventories"][0]["components"] if c["bom-ref"] == interface)
            entry = pre + "capabilityByPurpose:%s:" % purpose
            c["properties"] = [x for x in c["properties"] if not x["name"].startswith(entry)
                               and x["name"][len(pre):] not in attributes]
            c["properties"] += [{"name": entry + "capabilityStatus", "value": status}]
            c["properties"] += [{"name": pre + k, "value": v} for k, v in attributes.items()]
        q = os.path.join(work, os.path.basename(p))
        with open(q, "w", encoding="utf-8") as fh:
            json.dump(bom, fh)
        out.append(q)
    return out


with tempfile.TemporaryDirectory() as work:
    f = gap(restated(pg, "svc-login", EA, "no-change-needed", work, authenticationSupported="RSA-2048"), "svc-login", EA)
    report("no-change-needed does not stand against a quantum-vulnerable name",
           (f["class"] != "target-met", "RSA-2048" in f.get("note", "")), (True, True))
with tempfile.TemporaryDirectory() as work:
    f = gap(restated(pg, "svc-login", EA, "not-planned", work), "svc-login", EA)
    report("without that statement, a name that the set does not know gives unknown", f["class"], "unknown")


def renamed(paths, old, new, work):
    """Copies of the records in which one algorithm name is replaced."""
    out = []
    for p in paths:
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        assert "HYBRID-X" not in text
        q = os.path.join(work, os.path.basename(p))
        with open(q, "w", encoding="utf-8") as fh:
            fh.write(text.replace('"%s"' % old, '"%s"' % new))
        out.append(q)
    return out


with tempfile.TemporaryDirectory() as work:
    p = renamed(lab("openssh-10.7p1", "openssh", "openssh-lifecycle", "default"), "mlkem768x25519-sha256", "HYBRID-X", work)
    f = gap(p, "svc-ssh", KE)
    report("an unknown name that decides the class", (f["class"], f["unclassified"][0], f.get("possibleClasses")),
           ("unknown", "HYBRID-X", [CNE, ENN]))
    p = renamed(lab("openssh-10.7p1", "openssh", "openssh-lifecycle", "default"), "ecdh-sha2-nistp521", "CLASSICAL-X", work)
    f = gap(p, "svc-ssh", KE)
    report("an unknown name that does not decide it is listed only", (f["class"], "CLASSICAL-X" in f["unclassified"], "possibleClasses" in f),
           (ENN, True, False))
    ex = os.path.join(M, "examples")
    names = ["cbom-keycloak-product", "cbom-keycloak-deployment-configured", "cbom-keycloak-deployment-observed",
             "cbom-postgres-deployment-configured"]
    p = [os.path.join(ex, n + ".cdx.json") for n in names]

    def edge(paths):
        return next(f for f in E.evaluate(EDGE, paths, "2026-12-28")["findings"] if f.get("purpose") == KE)

    report("edge posture, every name known", (edge(p)["class"], "unclassified" in edge(p)), ("limited-by-end", False))
    q = p[:3] + renamed(p[3:], "X25519MLKEM768", "HYBRID-X", work)
    f = edge(q)
    report("edge posture, an unknown name at the database", (f["class"], f.get("unclassified"), f.get("possibleClasses")),
           ("limit-unknown", ["HYBRID-X"], ["limited-by-end", "neither-end-permits"]))

print("    %s" % ("all policy name checks passed" if not failures else "%d policy name checks failed" % failures))
sys.exit(1 if failures else 0)
