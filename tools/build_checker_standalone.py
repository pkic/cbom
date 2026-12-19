#!/usr/bin/env python3
"""Write docs/checker/cbom-checker-standalone.html: the page with its files inside, to open with a double click.

A browser does not let a page opened from disk fetch the files next to it. This build puts the
validator, the profiles, the guidance, the checks and the examples into the page. Run it again after
any of them changes. The output is not committed. The Python runtime is still downloaded from cdn.jsdelivr.net.
"""
import json
import os
import posixpath
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MINE = "docs/checker/"


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return fh.read()


page, script = read(MINE + "index.html"), read(MINE + "checker.js")
files = {p: read(p) for p in ["docs/methodology/validate_cbom.py"] + [MINE + f for f in (
    "checker_core.py", "cbom_inspect.py", "quality.py", "quality.json", "guidance.json", "profiles.json",
    "registry-names.json")]}
queue = [p["file"] for p in json.loads(files[MINE + "profiles.json"])["profiles"]]
while queue:
    path = queue.pop()
    if path in files:
        continue
    files[path] = read(path)
    parent = (json.loads(files[path]).get("extends") or {}).get("file")
    if parent:
        queue.append(posixpath.normpath(posixpath.join(posixpath.dirname(path), parent)))
for path in re.findall(r'"([^"]+\.cdx\.json)"', script):
    files[path] = read(path)

css = re.sub(r"@import url\([^)]*\);", "", read("docs/methodology/styles.css"))
page = page.replace('<link rel="stylesheet" href="../methodology/styles.css">', "<style>\n%s</style>" % css)
# A file on disk has no site around it, so the links to the site are written in full.
page = page.replace('href="../', 'href="https://pkic.github.io/cbom/')
data = json.dumps(files).replace("</", "<\\/").replace("<!--", "<\\u0021--")
page = page.replace('<script src="checker.js"></script>',
                    "<script>window.CHECKER_FILES = %s;</script>\n<script>\n%s</script>" % (data, script))
out = os.path.join(ROOT, MINE, "cbom-checker-standalone.html")
with open(out, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(page)
print("%s: %d files inside, %d kB" % (os.path.basename(out), len(files), os.path.getsize(out) // 1024))
