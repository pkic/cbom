#!/usr/bin/env python3
"""cdx17_to_20.py on real 1.x input: the result must be valid CycloneDX 2.0.

Converts every legacy example (docs/methodology/examples/legacy/) and every 1.x
document in tests/fixtures/cdx17/ with cdx17_to_20.py alone, then validates the
output against the pinned 2.0 schema with tests/check-cyclonedx.py. The fixtures
carry 1.x constructs the profile examples do not use, as a scanner writes them:

  legacy/cbom-keycloak-scanner-output   protocolProperties.type 'other', which
                                        2.0 does not list (the type is optional)
  cdx17/cdxgen-ssh2-1.7                 authors and publisher on a component, and
                                        evidence.identity keyed by 'field'

Skips, as check-cyclonedx.py does, when jsonschema 4.18 or later is not installed.

Usage:  python3 tests/check-cdx17-to-20.py
Exit:   0 every output valid (or skipped), 1 otherwise
"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "docs", "methodology")
DIRS = [os.path.join(M, "examples", "legacy"), os.path.join(ROOT, "tests", "fixtures", "cdx17")]

inputs = sorted(os.path.join(d, f) for d in DIRS for f in os.listdir(d) if f.endswith(".json"))
bad = 0
with tempfile.TemporaryDirectory() as tmp:
    outs = []
    for path in inputs:
        out = os.path.join(tmp, os.path.basename(path))
        r = subprocess.run([sys.executable, os.path.join(M, "cdx17_to_20.py"), path, out],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("  FAIL  %s does not convert: %s" % (os.path.relpath(path, ROOT), r.stderr.strip()[-300:]))
            bad += 1
        else:
            outs.append(out)
    if outs:
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tests", "check-cyclonedx.py")] + outs,
                           capture_output=True, text=True)
        print(r.stdout.rstrip())
        bad += r.returncode != 0
print("%d check(s) failed" % bad if bad else "all checks passed")
sys.exit(1 if bad else 0)
