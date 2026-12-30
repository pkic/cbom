#!/usr/bin/env python3
"""Integrity checks for the site data files: meetings, presentations, polls, tooling and FAQ.

Jekyll will happily build a page with a download link to a file that is not
there, a presentation attached to a meeting that does not exist, or a deck with
neither a file nor a URL. None of those fail the build; all of them are visible
to a visitor. This checks them before they ship.

    python3 tests/check-site-data.py

Exit status is 0 when every check passes and 1 otherwise. Placeholder entries
marked `example: true` are reported as a reminder but are not failures — the
site is expected to ship with them until real meetings exist.
"""

import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "docs", "_data")
DECKS = os.path.join(ROOT, "docs", "assets", "presentations")
CONFIG = os.path.join(ROOT, "docs", "_config.yml")

passed = 0
failures = []
notes = []


def ok(label):
    global passed
    passed += 1
    print("    ok   %s" % label)


def bad(label, detail):
    failures.append((label, detail))
    print("    FAIL %s\n         %s" % (label, detail))


def note(text):
    notes.append(text)


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return "%.0f %s" % (n, unit) if unit == "B" else "%.1f %s" % (n, unit)
        n /= 1024.0


def load(name):
    path = os.path.join(DATA, name)
    with open(path, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


try:
    import yaml
except ImportError:
    print("Site data checks")
    print("    skipped — PyYAML is not installed (pip install pyyaml)")
    sys.exit(0)


print("Site data: meetings, presentations, polls, tooling and FAQ")

meetings_doc = load("meetings.yml")
decks_doc = load("presentations.yml")
meetings = meetings_doc.get("meetings") or []
decks = decks_doc.get("presentations") or []

# ---------------------------------------------------------------- meetings ---

numbers = [m.get("number") for m in meetings]
if len(numbers) == len(set(numbers)) and all(isinstance(n, int) for n in numbers):
    ok("meeting numbers are unique integers")
else:
    bad("meeting numbers are unique integers", "found %r" % (numbers,))

for m in meetings:
    label = "meeting #%s" % m.get("number")
    missing = [k for k in ("number", "date", "title") if not m.get(k)]
    if missing:
        bad(label, "missing required field(s): %s" % ", ".join(missing))
        continue

    date = m["date"]
    if not isinstance(date, datetime.date):
        bad(label, "date %r is not a YYYY-MM-DD date (quote it and it becomes a string)" % date)
        continue

    upcoming = date >= datetime.date.today()

    if m.get("time") and not re.match(r"^\d{2}:\d{2}$", str(m["time"])):
        bad(label, "time %r is not HH:MM — quote it, or YAML reads 15:00 as a number" % m["time"])

    if upcoming:
        if not m.get("agenda"):
            note("%s is upcoming and has no agenda yet" % label)
        if m.get("recording"):
            bad(label, "is in the future but carries a recording link")
        if m.get("recording_members_only"):
            bad(label, "is in the future but is marked recording_members_only")
    else:
        if m.get("join"):
            note("%s is past but still carries a join link — remove it" % label)
        if not (m.get("recording") or m.get("no_recording") or m.get("recording_members_only")):
            note("%s is past with no recording; the page says 'Recording to follow'" % label)
        if m.get("recording") and m.get("no_recording"):
            bad(label, "has both a recording and no_recording: true")
        if m.get("recording_members_only") and m.get("recording"):
            bad(label, "is marked recording_members_only but carries a public recording link")
        if m.get("recording_members_only") and m.get("no_recording"):
            bad(label, "has both recording_members_only and no_recording: true")

    if m.get("example"):
        note("%s is a placeholder (example: true)" % label)

ok("%d meeting entr%s checked" % (len(meetings), "y" if len(meetings) == 1 else "ies"))

# ----------------------------------------------------------- presentations ---

ids = [p.get("id") for p in decks]
if len(ids) == len(set(ids)) and all(ids):
    ok("presentation ids are unique and present")
else:
    bad("presentation ids are unique and present", "found %r" % (ids,))

known = set(n for n in numbers if isinstance(n, int))

for p in decks:
    label = "presentation %s" % p.get("id", "(no id)")
    missing = [k for k in ("id", "title", "date", "presenter") if not p.get(k)]
    if missing:
        bad(label, "missing required field(s): %s" % ", ".join(missing))

    has_file, has_url = bool(p.get("file")), bool(p.get("url"))
    if has_file and has_url:
        bad(label, "has both file: and url: — an entry needs exactly one")
    elif not has_file and not has_url:
        bad(label, "has neither file: nor url: — nothing to download")

    if has_file:
        path = os.path.join(DECKS, p["file"])
        if not os.path.isfile(path):
            bad(label, "file: %s is not in docs/assets/presentations/" % p["file"])
        else:
            actual = human(os.path.getsize(path))
            if not p.get("filesize"):
                note("%s has no filesize:; the file is %s" % (label, actual))
            elif p["filesize"].replace(" ", "").lower() != actual.replace(" ", "").lower():
                note("%s says filesize: %s but the file is %s" % (label, p["filesize"], actual))

    if "size" in p:
        bad(label, "uses size: — rename it to filesize:, because `size` is a reserved "
                   "Liquid property and the page would render the field count instead")

    if p.get("meeting") is not None and p["meeting"] not in known:
        bad(label, "meeting: %r does not match any meeting number" % p["meeting"])

    if not isinstance(p.get("date"), datetime.date):
        bad(label, "date %r is not a YYYY-MM-DD date" % p.get("date"))

    if p.get("example"):
        note("%s is a placeholder (example: true)" % label)

ok("%d presentation entr%s checked" % (len(decks), "y" if len(decks) == 1 else "ies"))

# --------------------------------------------------------------- orphans -----

referenced = set(p.get("file") for p in decks if p.get("file"))
if os.path.isdir(DECKS):
    on_disk = set(
        f for f in os.listdir(DECKS)
        if not f.startswith(".") and os.path.isfile(os.path.join(DECKS, f))
    )
    orphans = sorted(on_disk - referenced)
    if orphans:
        note("in docs/assets/presentations/ but listed by no entry: %s" % ", ".join(orphans))
    else:
        ok("every committed deck is listed")

# ------------------------------------------------------------------- polls ---
#
# Votes are collected in Formbricks; polls.yml records what was asked and the
# result. The checks that matter most: a single-use link is never published, and
# no result appears before a poll has closed.

SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
polls_path = os.path.join(DATA, "polls.yml")
polls = (load("polls.yml") or {}).get("polls") or [] if os.path.isfile(polls_path) else []

poll_ids = [q.get("id") for q in polls]
if len(poll_ids) == len(set(poll_ids)) and all(isinstance(i, str) and SLUG.match(i) for i in poll_ids):
    ok("poll ids are unique lowercase slugs")
else:
    bad("poll ids are unique lowercase slugs", "found %r" % (poll_ids,))

for q in polls:
    label = "poll %s" % q.get("id", "(no id)")
    missing = [k for k in ("id", "title", "opens", "closes", "access", "questions") if not q.get(k)]
    if missing:
        bad(label, "missing required field(s): %s" % ", ".join(missing))
        continue

    opens, closes = q["opens"], q["closes"]
    if not (isinstance(opens, datetime.date) and isinstance(closes, datetime.date)):
        bad(label, "opens and closes must be YYYY-MM-DD dates, unquoted")
        continue
    if closes < opens:
        bad(label, "closes (%s) is before opens (%s)" % (closes, opens))

    access = q["access"]
    if access == "single-use":
        if q.get("url"):
            bad(label, "is single-use but carries a url: a personal link works once and must never be published")
    elif access == "open":
        if not q.get("url"):
            bad(label, "is open but has no url to vote at")
    else:
        bad(label, "access %r is neither single-use nor open" % access)

    if q.get("meeting") is not None and q["meeting"] not in known:
        bad(label, "names meeting %r, which is not in meetings.yml" % q["meeting"])

    question_ids = []
    for item in q["questions"]:
        qid = item.get("id")
        question_ids.append(qid)
        if not (isinstance(qid, str) and SLUG.match(qid)):
            bad(label, "question id %r is not a lowercase slug" % qid)
        if not item.get("text"):
            bad(label, "question %s has no text" % qid)
        if len(item.get("options") or []) < 2:
            bad(label, "question %s needs at least two options" % qid)
    if len(question_ids) != len(set(question_ids)):
        bad(label, "question ids repeat: %r" % (question_ids,))

    published = q.get("published", True)
    is_open = closes >= datetime.date.today()
    result = q.get("result")

    if not published:
        note("%s is prepared but not published (published: false)" % label)
    if is_open and result:
        bad(label, "carries a result but has not closed: publish results only after %s" % closes)
    if not is_open and published and not result:
        note("%s has closed with no result recorded; the page says 'Result to follow'" % label)

    if result:
        invited, responses = result.get("invited"), result.get("responses")
        if not isinstance(responses, int):
            bad(label, "result.responses must be a whole number")
        elif isinstance(invited, int) and responses > invited:
            bad(label, "result has %d responses from %d invitations" % (responses, invited))
        if not result.get("outcome"):
            bad(label, "result has no outcome")
        options_by_id = dict((i.get("id"), i.get("options") or []) for i in q["questions"])
        for qid, counts in (result.get("counts") or {}).items():
            if qid not in options_by_id:
                bad(label, "result counts question %r, which the poll does not ask" % qid)
                continue
            unknown = [o for o in counts if o not in options_by_id[qid]]
            if unknown:
                bad(label, "result for %s counts options not offered: %s" % (qid, ", ".join(map(str, unknown))))
            total = sum(v for v in counts.values() if isinstance(v, int))
            if isinstance(responses, int) and total > responses:
                bad(label, "result for %s has %d votes from %d responses" % (qid, total, responses))

    if q.get("example"):
        note("%s is a placeholder (example: true)" % label)

ok("%d poll entr%s checked" % (len(polls), "y" if len(polls) == 1 else "ies"))

# ----------------------------------------------------------------- tooling ---

with open(CONFIG, encoding="utf-8") as fh:
    labels = (yaml.safe_load(fh) or {}).get("labels") or {}
tools = (load("tooling.yml") or {}).get("tools") or []
today = datetime.date.today()

tool_ids = [t.get("id") for t in tools]
if len(tool_ids) == len(set(tool_ids)) and all(
        isinstance(i, str) and re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", i) for i in tool_ids):
    ok("tool ids are unique lowercase slugs")
else:
    bad("tool ids are unique lowercase slugs", "found %r" % (tool_ids,))

names = [str(t.get("name", "")).strip().lower() for t in tools]
dupes = sorted(set(n for n in names if n and names.count(n) > 1))
if dupes:
    bad("tool names are unique", "listed more than once: %s" % ", ".join(dupes))
else:
    ok("tool names are unique")


def in_vocab(label, t, field, vocab, many):
    known = labels.get(vocab) or {}
    values = t.get(field)
    if values is None or (many and not isinstance(values, list)):
        return                        # absence, or a non-list already reported above
    for v in (values if many else [values]):
        if v not in known:
            bad(label, "%s: %r has no label under labels.%s in docs/_config.yml" % (field, v, vocab))


for t in tools:
    label = "tool %s" % t.get("id", "(no id)")
    missing = [k for k in ("id", "name", "maintainer", "url", "licensing", "functions",
                           "status", "evidence", "checked") if not t.get(k)]
    if missing:
        bad(label, "missing required field(s): %s" % ", ".join(missing))

    for many in ("functions", "methods", "formats", "tags"):
        if many in t and not isinstance(t[many], list):
            bad(label, "%s must be a list" % many)

    in_vocab(label, t, "functions", "tool_function", True)
    in_vocab(label, t, "methods", "tool_method", True)
    in_vocab(label, t, "licensing", "tool_licensing", False)
    in_vocab(label, t, "status", "tool_status", False)

    if t.get("methods") and not {"generate", "publish"} & set(t.get("functions") or []):
        bad(label, "has methods: but its functions include neither generate nor publish")
    for field in ("dataLicense", "coverage"):
        if t.get(field) and "publish" not in (t.get("functions") or []):
            bad(label, "has %s: but its functions do not include publish" % field)
    if t.get("dataLicense") and not re.match(r"^[A-Za-z0-9.+-]+$", str(t["dataLicense"])):
        bad(label, "dataLicense %r is not an SPDX licence id" % t["dataLicense"])

    for link in ("url", "evidence"):
        if t.get(link) and not re.match(r"^https?://", str(t[link])):
            bad(label, "%s %r is not an http(s) URL" % (link, t[link]))

    checked = t.get("checked")
    if checked is not None and not isinstance(checked, datetime.date):
        bad(label, "checked %r is not a YYYY-MM-DD date" % checked)
    elif isinstance(checked, datetime.date):
        if checked > today:
            bad(label, "checked %s is in the future" % checked)
        elif (today - checked).days > 365:
            note("%s was last checked %s, over a year ago" % (label, checked))

    if t.get("licensing") == "open-source" and not t.get("license"):
        note("%s is open source but names no license" % label)
    if t.get("verify"):
        note("%s is flagged verify: true" % label)

ok("%d tool entr%s checked" % (len(tools), "y" if len(tools) == 1 else "ies"))

# -------------------------------------------------------------------- faq ----
#
# docs/_data/faq.yml feeds docs/faq.md. A question with an unknown area never
# appears on the page; a duplicate id breaks the jump links; a site link to a
# page that does not exist is a dead link a visitor will find first.

print("\n  FAQ")
DOCS = os.path.join(ROOT, "docs")
faq = load("faq.yml") or {}
faq_areas = [a.get("id") for a in faq.get("areas") or []]
faq_readers = set((faq.get("readers") or {}).keys())
faq_qs = faq.get("questions") or []

# An unquoted comma in a flow mapping ({ id: x, label: A, B }) silently
# turns the rest of the label into a stray key, so the chip shows only "A".
for ar in faq.get("areas") or []:
    if set(ar) != {"id", "label"} or not isinstance(ar.get("label"), str):
        bad("FAQ area %s" % ar.get("id"), "expected exactly id and label, got %s; quote a label that contains a comma" % sorted(ar))

faq_ids = [x.get("id") for x in faq_qs]
dupes = sorted({i for i in faq_ids if faq_ids.count(i) > 1})
if dupes or not all(isinstance(i, str) and SLUG.match(i) for i in faq_ids):
    bad("FAQ ids", "duplicate or malformed ids: %s" % (dupes or [i for i in faq_ids if not (isinstance(i, str) and SLUG.match(i))]))
else:
    ok("%d FAQ ids are unique slugs" % len(faq_ids))


def site_page_exists(url):
    path = url.split("#")[0].split("?")[0].lstrip("/")
    if path == "":
        return os.path.exists(os.path.join(DOCS, "index.md"))
    full = os.path.join(DOCS, path)
    if os.path.isfile(full):
        return True
    if path.endswith("/"):
        if os.path.exists(os.path.join(full, "index.html")) or os.path.exists(os.path.join(full, "index.md")):
            return True
    # A Markdown page served at a permalink such as /references/.
    for name in os.listdir(DOCS):
        if name.endswith(".md"):
            with open(os.path.join(DOCS, name), encoding="utf-8") as fh:
                head = fh.read(600)
            if re.search(r"^permalink:\s*/%s\s*$" % re.escape(path), head, re.M):
                return True
    return False


faq_problems = 0
for x in faq_qs:
    label = "FAQ %s" % x.get("id")
    for field in ("q", "a", "area"):
        if not x.get(field):
            bad(label, "has no %s:" % field); faq_problems += 1
    if x.get("area") not in faq_areas:
        bad(label, "area %r is not one of %s" % (x.get("area"), faq_areas)); faq_problems += 1
    for w in x.get("who") or []:
        if w not in faq_readers:
            bad(label, "reader %r is not one of %s" % (w, sorted(faq_readers))); faq_problems += 1
    for l in x.get("links") or []:
        url = str(l.get("url", ""))
        if not l.get("label"):
            bad(label, "a link has no label"); faq_problems += 1
        if url.startswith("/"):
            if not site_page_exists(url):
                bad(label, "site link %s points to no page under docs/" % url); faq_problems += 1
        elif not re.match(r"^https?://", url):
            bad(label, "link %r is neither a site path nor an http(s) URL" % url); faq_problems += 1
if not faq_problems:
    ok("%d FAQ questions have a known area, known readers and working site links" % len(faq_qs))

# ---------------------------------------------------------- real examples ----


real = load("examples.yml")
with open(os.path.join(ROOT, "docs", "methodology", "gallery", "index.json"), encoding="utf-8") as fh:
    gallery = {e["id"] for e in json.load(fh)["examples"]}
before = len(failures)
for e in real["examples"]:
    label = "real example %s" % e.get("id")
    for field in ("name", "version", "kind", "measured", "folder", "finding", "records"):
        if not e.get(field):
            bad(label, "has no %s:" % field)
    page = os.path.join(ROOT, "docs", "examples", "%s.html" % e.get("id"))
    if not os.path.isfile(page):
        bad(label, "has no page docs/examples/%s.html" % e.get("id"))
    else:
        with open(page, encoding="utf-8") as fh:
            if not re.search(r"^example:\s*%s\s*$" % re.escape(e["id"]), fh.read(), re.M):
                bad(label, "its page does not set 'example: %s'" % e["id"])
    for r in e.get("records") or []:
        if r.get("stage") not in ("product", "configured", "observed", "sbom"):
            bad(label, "%s has an unknown stage %r" % (r.get("file"), r.get("stage")))
        if not os.path.isfile(os.path.join(ROOT, e["folder"], "examples", r["file"])):
            bad(label, "record %s does not exist" % r["file"])
        gid = "%s--examples--%s" % (e["folder"].replace("/", "--"), r["file"].replace(".cdx.json", ""))
        if r.get("stage") != "sbom" and gid not in gallery:
            bad(label, "record %s is not in the examples gallery" % r["file"])
    listed = {r["file"] for r in e.get("records") or []}
    for f in sorted(set(os.listdir(os.path.join(ROOT, e["folder"], "examples"))) - listed):
        bad(label, "%s is in the folder but not listed" % f)
if len(failures) == before:
    ok("%d real examples have a page, and every record they list exists" % len(real["examples"]))

# The status table on a record's page must show what the validator evaluates. The page once kept the blocker of the
# library beside the status of the interface, and said "available, blocked by product" (decision 0030).
sys.path.insert(0, os.path.join(ROOT, "docs", "methodology"))
import validate_cbom as V  # noqa: E402

before, compared = len(failures), 0
for path in sorted(glob.glob(os.path.join(ROOT, "docs", "methodology", "examples", "*.cdx.json")) +
                   glob.glob(os.path.join(ROOT, "drafts", "*", "examples", "*.cdx.json"))):
    rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
    gid = os.path.basename(rel) if rel.startswith("docs/") else rel.replace("/", "--")
    page = os.path.join(ROOT, "docs", "methodology", "gallery", gid.replace(".cdx.json", ".json"))
    with open(path, encoding="utf-8") as fh:
        bom = json.load(fh)
    if bom.get("specVersion") != "2.0" or not os.path.exists(page):
        continue
    with open(page, encoding="utf-8") as fh:
        shown = {i["ref"]: {p: {k: v for k, v in e.items() if k != "from"} for p, e in i["purposes"].items()}
                 for i in json.load(fh)["interfaces"]}
    for i in V.extract_interfaces(bom):
        want = i["_groups"].get("capabilityByPurpose", {})
        if want:
            compared += 1
            if shown.get(i["interfaceId"]) != want:
                bad("status table of %s" % gid, "%s differs from what the validator reads" % i["interfaceId"])
if len(failures) == before and compared:
    ok("the status tables of %d interfaces show what the validator evaluates" % compared)

# ----------------------------------------------------------------- report ----

if notes:
    print("\n  Notes (not failures):")
    for n in notes:
        print("    - %s" % n)

print("\n%d passed, %d failed" % (passed, len(failures)))
sys.exit(1 if failures else 0)
