#!/usr/bin/env python3
"""The published example claim still describes the published product record.

claim-example.json binds itself to cbom-keycloak-product.cdx.json by SHA-256 digest. Rebuilding
the examples changes that digest, so the claim has to be regenerated with it. This check does two
things:

1. It runs the reference validator's --verify-claim, and fails if the claim no longer matches the
   document or no longer reproduces its verdicts.
2. It writes a fresh claim with --claim for the same document and profiles, and fails if anything
   other than the issue time differs. --verify-claim checks digests, versions and verdicts, but not
   the rule counts or the lists of withheld, unknown and undeclared rules. A rule added under an
   unchanged profile version changes those and nothing else (issue #123), so only a comparison
   with a fresh claim catches it.

To regenerate the claim, run from docs/methodology:

    python3 validate_cbom.py examples/cbom-keycloak-product.cdx.json \\
      profile-interface-disclosure.rules.json profile-pqc-migration.rules.json \\
      profile-pqc-migration-extended.rules.json --claim > claim-example.json
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
DOCUMENT = "examples/cbom-keycloak-product.cdx.json"
CLAIM = "claim-example.json"

failed = False
print("Example claim")

proc = subprocess.run(
    [sys.executable, "validate_cbom.py", DOCUMENT, CLAIM, "--verify-claim"],
    cwd=M, capture_output=True, text=True)
if proc.returncode != 0:
    print(proc.stdout[-1500:])
    print("  FAIL  claim-example.json does not verify against the product record (exit %d)."
          " Regenerate it with validate_cbom.py ... --claim." % proc.returncode)
    sys.exit(1)
print("  ok    claim-example.json verifies against cbom-keycloak-product.cdx.json")

with open(os.path.join(M, CLAIM), encoding="utf-8") as fh:
    published = json.load(fh)

# The profiles the published claim covers, in its order, are the ones to re-evaluate.
rules_files = []
for p in published.get("profiles", []):
    tag = p.get("profileTag") or ""
    path = "profile-%s.rules.json" % tag
    if not tag or not os.path.exists(os.path.join(M, path)):
        print("  FAIL  cannot find the rules file for profile %r named in the claim" % tag)
        sys.exit(1)
    rules_files.append(path)

fresh_proc = subprocess.run(
    [sys.executable, "validate_cbom.py", DOCUMENT] + rules_files + ["--claim"],
    cwd=M, capture_output=True, text=True)
try:
    fresh = json.loads(fresh_proc.stdout)
except ValueError:
    print(fresh_proc.stdout[-1500:] + fresh_proc.stderr[-1500:])
    print("  FAIL  validate_cbom.py --claim did not write a claim (exit %d)" % fresh_proc.returncode)
    sys.exit(1)


def differences(new, old, path=""):
    """Paths at which two claims differ, ignoring the issue time."""
    if path == ".issued":
        return []
    if isinstance(new, dict) and isinstance(old, dict):
        out = []
        for key in sorted(set(new) | set(old)):
            out += differences(new.get(key), old.get(key), "%s.%s" % (path, key))
        return out
    if (isinstance(new, list) and isinstance(old, list) and len(new) == len(old)
            and all(isinstance(x, dict) for x in new + old)):
        out = []
        for i, (a, b) in enumerate(zip(new, old)):
            out += differences(a, b, "%s[%d]" % (path, i))
        return out
    return [path] if new != old else []


diff = differences(fresh, published)
if diff:
    failed = True
    print("  FAIL  claim-example.json differs from a fresh --claim run at: %s" % ", ".join(diff))
    print("        Regenerate it; the command is in the docstring of tests/check-claim.py.")
else:
    print("  ok    claim-example.json matches a fresh --claim run, apart from its issue time")

sys.exit(1 if failed else 0)
