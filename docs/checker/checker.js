/* The page around cbom_inspect.py and checker_core.py. It loads the published validator and profiles,
   runs them in Pyodide, and draws the result. It contains no rule and no evaluation logic (decision 0029). */
(() => {
"use strict";
const PYODIDE = "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/";
const PYODIDE_HASH = "sha384-0Tw0jFeRF+UzB1HbzjzDi5ZNMyMclQPHmYkEquv9V+lAj/rZBHxu1c35Uq28kDPo";
const HERE = "docs/checker/";
/* Paths from the root of the repository. The same layout is used inside the Python runtime. Every path is
   under docs/, which is the root of the site; tests/check-checker.py checks this. */
const FILES = ["docs/methodology/validate_cbom.py", ...["checker_core.py", "cbom_inspect.py", "quality.py", "quality.json",
  "guidance.json", "profiles.json", "registry-names.json"].map(f => HERE + f)];
const EXAMPLES = [
  ["A network scan", "docs/methodology/examples/legacy/cbom-keycloak-scanner-output.cdx.json"],
  ["One fact missing", "docs/methodology/examples/cbom-openssh-10.0p2-product-fail-pqc-I2.cdx.json"],
  ["A withheld and an unknown fact", "docs/methodology/examples/cbom-keycloak-product-disclosure-states.cdx.json"],
  ["A complete product", "docs/methodology/examples/cbom-keycloak-product.cdx.json"],
  ["A deployment", "docs/methodology/examples/cbom-keycloak-deployment-configured.cdx.json"],
];
const LIMIT = 50 * 1024 * 1024;

const $ = id => document.getElementById(id);
/* Builds elements from text, never from markup, because the text can come from the visitor's file. */
function el(tag, attrs, ...children) { return fill(document.createElement(tag), attrs, children); }
function svg(tag, attrs, ...children) { return fill(document.createElementNS("http://www.w3.org/2000/svg", tag), attrs, children); }
function fill(n, attrs, children) {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else if (v !== false && v != null) n.setAttribute(k, v === true ? "" : v);
  }
  n.append(...children.flat().filter(c => c != null && c !== false));
  return n;
}
const plural = (n, one, many) => n + " " + (n === 1 ? one : many || one + "s");
const list = (items, max = 6) => items.slice(0, max).join(", ") +
  (items.length > max ? " and " + (items.length - max) + " more" : "");
const short = (s, n) => s.length > n ? s.slice(0, n - 1) + "…" : s;

/* The single-file build puts the files in window.CHECKER_FILES; otherwise they are fetched. */
async function text(path) {
  const held = window.CHECKER_FILES && window.CHECKER_FILES[path];
  if (held != null) return held;
  const r = await fetch(path.replace(/^docs\//, "../"));
  if (!r.ok) throw new Error(path + " could not be loaded (" + r.status + ")");
  return r.text();
}

let engine, current = null, info = null, selected = null, run = 0;

function status(message, error) {
  $("status").textContent = message || "";
  $("status").className = error ? "error" : "";
}

/* ---- the Python runtime ---- */
function loadScript() {
  return new Promise((ok, fail) => {
    document.head.append(el("script", {src: PYODIDE + "pyodide.js", integrity: PYODIDE_HASH, crossorigin: "anonymous",
      onload: ok, onerror: () => fail(new Error("The Python runtime could not be downloaded from cdn.jsdelivr.net. " +
        "Your network may block that address. The validator can also be run on your own computer with " +
        "validate_cbom.py."))}));
  });
}

async function start() {
  if (!window.loadPyodide) await loadScript();
  const py = await window.loadPyodide({indexURL: PYODIDE});
  const done = new Set();
  const put = async path => {
    if (done.has(path)) return null;
    done.add(path);
    const body = await text(path);
    py.FS.mkdirTree("/repo/" + path.split("/").slice(0, -1).join("/"));
    py.FS.writeFile("/repo/" + path, body);
    return body;
  };
  const profile = async path => {  // a profile and every profile it extends
    const body = await put(path);
    const parent = body && (JSON.parse(body).extends || {}).file;
    if (parent) await profile(new URL(parent, "file:///" + path).pathname.slice(1));
  };
  await Promise.all(FILES.map(put));
  const catalogue = JSON.parse(await text(HERE + "profiles.json")).profiles;
  await Promise.all(catalogue.map(p => profile(p.file)));
  py.runPython("import sys; sys.path[:0] = ['/repo/docs/methodology', '/repo/" + HERE.slice(0, -1) + "']; import cbom_inspect, checker_core");
  return {py};
}

const call = (py, module, name, ...args) => JSON.parse(py.globals.get(module)[name](...args));

async function open(keepTab) {
  const mine = ++run;
  $("panels").replaceChildren();
  if (!keepTab) { $("loaded").hidden = true; $("start").hidden = false; }
  status(engine ? "Checking…" : "Loading the checker. The first time, this downloads about 6 MB.");
  try {
    engine = engine || start();
    const e = await engine;
    if (mine !== run) return;
    e.py.FS.writeFile("/repo/document.json", current.bytes);
    const result = call(e.py, "cbom_inspect", "inspect_json", "/repo/document.json", "/repo", "/repo/" + HERE);
    if (result.error) return stop(result.error);
    info = result;
    if (info.refused) return stop("This file was not evaluated, because it uses " + (info.facts.specVersion ? "CycloneDX " + info.facts.specVersion : "an unknown version of CycloneDX") + ". The checker reads CycloneDX 1.6 or later. This says nothing about the content of the file.");
    if (!selected || !keepTab || !info.profiles.some(p => p.file === selected)) selected = info.next;
    status("");
    frame(keepTab);
  } catch (err) {
    if (mine !== run) return;
    engine = null;
    stop(err && err.message ? err.message : String(err));
  }
}
function stop(message) { $("loaded").hidden = true; $("start").hidden = false; $("panels").replaceChildren(); status(message, true); }

async function choose(file) {
  if (!file) return;
  if (file.size > LIMIT) return run++, stop("This file is larger than 50 MB, which is too large for a browser tab. " +
                                            "Run validate_cbom.py on your own computer instead.");
  try { current = {name: file.name, bytes: new Uint8Array(await file.arrayBuffer())}; }
  catch (err) { return run++, stop("The file could not be read: " + err.message); }
  open();
}

/* ---- drawing ---- */
const WHAT = {missing: "Not stated", unknown: "Declared unknown", "withheld-refused": "Withheld, which this rule does not allow,",
              invalid: "The value is not accepted"};
const MARK = {stated: "✓", missing: "missing", unknown: "unknown", withheld: "withheld", "withheld-refused": "withheld",
              invalid: "wrong", na: "–", waiting: "later", open: "cited", grace: "grace"};
const MEANING = {stated: "stated", missing: "not stated", unknown: "declared unknown", withheld: "withheld, which is allowed",
                 "withheld-refused": "withheld, which is not allowed", invalid: "value not accepted", na: "does not apply",
                 waiting: "depends on another answer that is missing", open: "taken from a cited document that was not supplied",
                 grace: "counts after a grace period"};

function codeBlock(label, where, json) {
  let body = JSON.stringify(json, null, 2);
  // Members of a list are shown without the brackets, ready to add to the list that is there.
  if (Array.isArray(json)) body = json.map(j => JSON.stringify(j, null, 2)).join(",\n");
  else if (!json.type && !json["bom-ref"]) body = body.split("\n").slice(1, -1).map(l => l.slice(2)).join("\n");
  const copy = el("button", {class: "btn", type: "button", onclick: async () => {
    try { await navigator.clipboard.writeText(body); copy.textContent = "Copied"; }
    catch { copy.textContent = "Select the text to copy it"; }
    setTimeout(() => copy.textContent = "Copy", 2000);
  }}, "Copy");
  return [el("div", {class: "exhead"}, el("span", {}, label + " Add it to ", where.includes(" ") ? "the " + where : el("code", {}, where), "."), copy),
          el("pre", {tabindex: "0"}, body)];
}

function scopeText(f) {
  if (["product", "reference"].includes(f.kind) && !f.interfaces.length) return WHAT[f.state] + " for the document";
  const where = f.interfaces.length === f.of && f.of > 1 ? "on all " + f.of + " interfaces it applies to"
    : "on " + f.interfaces.length + " of " + plural(f.of, "interface") + (f.interfaces.length ? ": " + list(f.interfaces, 4) : "");
  return WHAT[f.state] + " " + where;
}

function finding(f, open) {
  const body = el("div", {class: "body"},
    f.note && el("p", {}, el("b", {}, "From the profile. "), f.note + " (No explanation has been written for this draft rule yet.)"),
    f.why && el("p", {}, el("b", {}, "Why it matters. "), f.why),
    f.how && el("p", {}, el("b", {}, "What to do. "), f.how),
    f.near.length > 0 && el("p", {class: "hint"}, "Your file has a property named ", el("code", {}, list(f.near)),
      ". If you meant ", el("code", {}, "pkic:profile:" + f.name), ", correct the name. The validator does not read other names."),
    f.keys.length > 0 && el("p", {}, el("b", {}, "Purposes: "), f.keys.join(", ") + "."),
    f.allowed.length > 0 && el("p", {}, el("b", {}, "Accepted values: "), f.allowed.join(", ") + "."),
    f.literals.length > 0 && el("p", {}, el("b", {}, "Also accepted in place of a name: "), f.literals.join(", ") + "."),
    f.details.length > 0 && el("p", {}, el("b", {}, "The validator reports: "), list(f.details, 4) + "."));
  if (f.example) body.append(...codeBlock("Example. Replace the values with the facts of your own product.", f.example.where, f.example.json));
  if (f.absence) body.append(...codeBlock("If you have nothing to point to, say so instead (" + f.absence.allowed.join(" or ") + ").",
    f.absence.where, f.absence.json));
  if (["interface", "member"].includes(f.kind)) body.append(el("p", {}, f.withholdable
    ? "You may withhold this fact. Say so with the property pkic:profile:disclosure:" + f.name + " and the value withheld."
    : "This fact cannot be withheld under this profile. If you do not know it, say unknown with the property pkic:profile:disclosure:" +
      (f.kind === "member" ? "capabilityByPurpose:<purpose>:" : "") + f.name +
      ". The rule is still not met, but the reader can see that you looked."));
  body.append(el("p", {class: "fileline"}, "Rule ", el("code", {}, f.id), f.condition && " applies " + f.condition + "."));
  return el("details", {class: "finding", open}, el("summary", {}, el("span", {class: "lvl " + f.level}, f.level),
    el("b", {}, f.title), el("span", {class: "scope"}, scopeText(f))), body);
}

function tally(r) {
  const sum = (...s) => ["MUST", "SHOULD"].reduce((n, l) => n + s.reduce((m, x) => m + (r.counts[l][x] || 0), 0), 0);
  const rows = [["stated", sum("stated", "grace")], ["not stated", sum("missing")], ["declared unknown", sum("unknown")],
    ["withheld", sum("withheld", "withheld-refused")], ["not accepted", sum("invalid")], ["waiting for another answer", sum("waiting")],
    ["in a cited document that was not supplied", sum("open")]];
  return el("ul", {class: "tally", "aria-label": "Required and recommended facts, counted once for each interface"},
    rows.filter(([, n], i) => n || i < 2).map(([name, n]) => el("li", {}, el("b", {}, String(n)), " " + name)));
}

function contentsNote(r) {
  if (r.interfaces.length) return null;
  const names = {algorithm: ["algorithm"], protocol: ["protocol"], certificate: ["certificate"], library: ["library", "libraries"],
                 "related-crypto-material": ["key or other material", "keys or other material"]};
  const parts = Object.entries(r.contents.counts).filter(([k]) => names[k]).map(([k, n]) => plural(n, ...names[k]));
  if (!parts.length) return null;
  return el("p", {class: "hint"}, "Your file is not empty. It lists " + parts.join(", ") +
    ". It does not say where the product uses them, and the profile asks about each place of use. " +
    (r.contents.protocols.length ? "The protocol " + list(r.contents.protocols.map(p => "“" + p + "”")) + " is a good first interface to declare." : ""));
}

function upcoming(r) {
  if (!r.upcoming.length) return null;
  const item = (u, note) => el("li", {}, u.title, note && el("small", {}, note));
  const groups = [
    ["no-interfaces", "The validator could not apply these rules, because the CBOM declares no interface. Each interface you add will need these facts:",
      u => [u.level === "SHOULD" && "recommended", u.condition].filter(Boolean).join(", ")],
    ["subject-type", "These rules depend on the type of subject, which the CBOM does not state:", u => u.condition],
    ["waiting", "These rules depend on another answer that is missing:", u => u.condition + " (" + list(u.interfaces, 3) + ")"]];
  return [el("h2", {}, "What will be asked next"),
    ...groups.flatMap(([reason, intro, note]) => {
      const items = r.upcoming.filter(u => u.reason === reason);
      return items.length ? [el("p", {}, intro), el("ul", {class: "upcoming"}, items.map(u => item(u, note(u))))] : [];
    })];
}

function grid(r) {
  if (!r.interfaces.length) return null;
  const detail = el("div", {id: "detail", "aria-live": "polite"}, "Select a cell to see what the validator found.");
  let on = null;
  const cell = (row, c, i) => {
    const soft = row.level !== "MUST" && ["missing", "unknown", "invalid"].includes(c.state);
    const name = r.interfaces[i].id;
    const b = el("button", {type: "button", class: "cell " + (soft ? "soft" : c.state),
      "aria-label": row.name + " on " + name + ": " + MEANING[c.state],
      onclick: () => {
        if (on) on.classList.remove("on");
        (on = b).classList.add("on");
        detail.replaceChildren(el("b", {}, row.name + " on " + name + ": "), MEANING[c.state] + ".",
          el("ul", {}, c.details.map(d => el("li", {}, d))));
      }}, MARK[c.state]);
    return el("td", {}, b);
  };
  const used = new Set(r.grid.flatMap(g => g.cells.map(c => c.state)));
  return [el("h2", {}, "Every interface"),
    el("p", {}, "Each row is a fact the profile asks for, and each column is an interface. " +
      [...used].filter(s => s !== "stated").map(s => MARK[s] + ": " + MEANING[s]).filter((x, i, a) => a.indexOf(x) === i).join("; ") + "."),
    el("div", {class: "gridwrap", tabindex: "0", role: "region", "aria-label": "Facts by interface"}, el("table", {class: "grid"},
      el("thead", {}, el("tr", {}, el("th", {scope: "col"}, "Fact"),
        r.interfaces.map(i => el("th", {scope: "col", title: i.name}, i.id.split(/(?<=[:/-])/).flatMap(part => [part, el("wbr")]), el("small", {}, i.type || "type not stated"))))),
      el("tbody", {}, r.grid.map(row => el("tr", {}, el("th", {scope: "row", title: row.id}, row.name, el("small", {}, row.level)),
        row.cells.map((c, i) => cell(row, c, i))))))), detail];
}

function fixes(r) {
  const of = level => r.findings.filter(f => f.level === level);
  const must = of("MUST"), should = of("SHOULD"), may = of("MAY"), out = [];
  const ok = r.verdict === "conforms";
  out.push(el("section", {class: "verdict " + (ok ? "yes" : "no")}, el("h2", {}, ok ? "Conforms" : "Does not conform"),
    el("p", {}, ok ? "Every required fact is stated" + (r.findings.length ? ". You can still improve the CBOM with the suggestions below." : ".")
      : plural(must.length, "required item") + (must.length === 1 ? " is" : " are") + " not met."),
    el("p", {class: "fileline"}, "Checked against " + r.profile.title + " v" + r.profile.version + ".")));
  out.push(tally(r), contentsNote(r));
  if (must.length) out.push(el("h2", {}, "Fix these first"),
    el("p", {}, "The CBOM conforms when all of these are met. They are in the order that works best, because later answers depend on earlier ones."),
    ...must.map((f, i) => finding(f, i === 0)));
  out.push(upcoming(r));
  if (should.length) out.push(el("h2", {}, "Recommended"), el("p", {}, "These do not change the verdict. They make the CBOM more useful to the reader."),
    ...should.map(f => finding(f, false)));
  if (may.length) out.push(el("details", {class: "more"}, el("summary", {}, plural(may.length, "optional fact") + " you could add"),
    el("div", {style: "margin-top:10px;color:var(--body)"}, may.map(f => finding(f, false)))));
  out.push(grid(r));
  out.push(el("details", {class: "more"}, el("summary", {}, "Results for the document as a whole"),
    el("ul", {}, r.document.map(d => el("li", {}, el("code", {}, d.id), " " + d.name + ": " + d.detail)))));
  return out;
}

/* ---- tabs ---- */
const TABS = [["overview", "Overview", overview], ["map", "Map", map], ["profiles", "Profiles", profiles],
              ["fix", "What to fix", fix], ["contents", "Contents", contents]];
let tab = "overview";

function frame(keepTab) {
  const f = info.facts;
  $("docname").textContent = [f.name || current.name, f.version].filter(Boolean).join(" ");
  $("docline").textContent = [current.name, "CycloneDX " + f.specVersion, f.subjectType, f.stage].filter(Boolean).join(", ");
  $("start").hidden = true;
  $("loaded").hidden = false;
  $("tabs").replaceChildren(...TABS.map(([id, label]) => el("button", {type: "button", role: "tab", id: "tab-" + id,
    "aria-controls": "panel-" + id, onclick: () => show(id), onkeydown: move}, label)));
  show(keepTab ? tab : "overview");
  if (!keepTab) { $("docname").focus({preventScroll: true}); window.scrollTo({top: 0}); }
}
function move(e) {
  const n = {ArrowRight: 1, ArrowLeft: -1}[e.key];
  if (!n) return;
  const ids = TABS.map(t => t[0]), next = ids[(ids.indexOf(tab) + n + ids.length) % ids.length];
  show(next);
  $("tab-" + next).focus();
}
function show(id) {
  tab = id;
  for (const [t] of TABS) {
    $("tab-" + t).setAttribute("aria-selected", t === id);
    $("tab-" + t).tabIndex = t === id ? 0 : -1;
  }
  const panel = el("div", {class: "panel", role: "tabpanel", id: "panel-" + id, "aria-labelledby": "tab-" + id});
  $("panels").replaceChildren(panel);
  TABS.find(t => t[0] === id)[2](panel);
}
const add = (panel, ...nodes) => panel.append(...nodes.flat(2).filter(Boolean));
const toFix = p => { selected = p.file; show("fix"); window.scrollTo({top: 0}); };

/* ---- overview ---- */
function overview(panel) {
  const {facts: f, depth, quality: q} = info;
  const uses = info.profiles.filter(p => p.kind === "use" && p.fits === "yes");
  const next = info.profiles.find(p => p.file === info.next);
  const mark = (state, label) => el("span", {class: "mark " + (state ? "" : "no"), role: "img", "aria-label": label}, state ? "✓" : "✕");
  add(panel, el("div", {class: "cards"},
    el("section", {class: "card"}, el("h3", {}, "How much it discloses"),
      el("p", {class: "big"}, depth.reached === "None" ? "No cryptographic asset" : depth.reached + (depth.reached === "Asset list" ? " only" : " depth")),
      el("ol", {class: "steps"}, depth.steps.map(s => el("li", {}, mark(s.reached, s.reached ? "reached" : "not reached"),
        el("span", {}, s.name, el("small", {}, s.detail)))))),
    el("section", {class: "card"}, el("h3", {}, "What it can be used for"),
      uses.length ? el("ul", {class: "uses"}, uses.map(p => el("li", {}, mark(p.verdict === "conforms", p.verdict === "conforms" ? "ready" : "not ready"),
        el("span", {}, p.name, el("small", {}, p.verdict === "conforms" ? "Ready" : plural(p.unmet, "required item") + " to go")))))
        : el("p", {}, info.profiles.some(p => p.fits === "unsure")
          ? "The CBOM does not state what kind of subject it describes, or at which stage. State both, and this list can be filled in."
          : "No use fits a CBOM for a " + f.subjectType + " at the stage " + f.stage + ".")),
    el("section", {class: "card"}, el("h3", {}, "Quality checks"), el("p", {class: "big"}, q.passed + " of " + q.of + " passed"),
      el("ul", {class: "uses"}, q.groups.map(g => {
        const c = q.checks.filter(x => x.group === g && x.state !== "na"), bad = c.filter(x => x.state === "look").length;
        return el("li", {}, el("span", {class: "mark " + (c.length ? bad ? "warn" : "" : "off"), "aria-hidden": "true"}, c.length ? bad ? "!" : "✓" : "–"),
          el("span", {}, g, el("small", {}, c.length ? bad ? bad + " to look at" : "Nothing to look at" : "Not applicable")));
      })))));
  add(panel, el("p", {}, el("button", {class: "btn main", type: "button", onclick: () => toFix(next)},
    next.verdict === "conforms" ? "See the results for " + next.name : "Next step: " + next.name + ", " + plural(next.unmet, "item") + " to fix")));

  const row = (k, v, none) => v || none ? [el("dt", {}, k), el("dd", {}, v || none)] : [];
  add(panel, el("h2", {}, "About this CBOM"), el("dl", {class: "facts"},
    row("Describes", f.description), row("Identifier", f.identifier, "Not stated"), row("Type of subject", f.subjectType, "Not stated"),
    row("Stage", f.stage, "Not stated"), row("Interfaces listed", f.coverage, "Not stated"),
    row("Date", f.timestamp && f.timestamp.slice(0, 10), "Not stated"), row("Stated by", f.author, "Not stated"),
    row("Supplier", f.supplier !== f.author && f.supplier), row("Tools", f.tools.join(", "), "None named"),
    row("Serial number", f.serial && f.serial + (f.revision ? ", version " + f.revision : ""), "Not stated"),
    row("Contains", info.contents.map(t => t.title + ": " + t.rows.length).join(", "), "Nothing the checker reads"),
    row("Other documents", f.cited && plural(f.cited, "CBOM") + " cited. This page cannot load them yet, so it leaves open what depends on them.")));

  add(panel, el("h2", {}, "Quality checks"), el("p", {}, "These look at the CBOM as a document. They do not rate the strength of the cryptography."),
    q.groups.map(g => [el("h3", {class: "qgroup"}, g), el("div", {class: "qlist"}, q.checks.filter(c => c.group === g).map(check))]),
    el("p", {class: "fileline"}, "Checks version " + q.version + ", a first draft."),
    el("details", {class: "more"}, el("summary", {}, "What these results do not say"),
      el("ul", {}, ["that the cryptography is strong or the product is secure", "that the statements in the CBOM are true",
        "that nothing was left out, beyond what the CBOM itself declares"].map(t => el("li", {}, t)))));
}
function check(c) {
  const [cls, label] = {pass: ["pass", "Pass"], look: ["look", "Look"], na: ["", "n/a"]}[c.state];
  const inner = [el("span", {class: "tag " + cls}, label), el("span", {}, c.title, el("small", {}, c.detail + "."))];
  if (c.state !== "look") return el("div", {class: "qrow"}, inner);
  return el("details", {class: "q"}, el("summary", {class: "qrow"}, inner), el("div", {class: "body"},
    el("p", {}, el("b", {}, "Why it matters. "), c.why), el("p", {}, el("b", {}, "What to do. "), c.how),
    c.items.length > 0 && el("ul", {}, c.items.slice(0, 12).map(i => el("li", {}, i)),
      c.items.length > 12 && el("li", {}, "and " + (c.items.length - 12) + " more"))));
}

/* ---- profiles ---- */
function profiles(panel) {
  const row = p => el("div", {class: "prow"}, el("div", {}, el("b", {}, p.name), el("small", {}, p.question + " " + p.for)),
    el("span", {class: "tag " + (p.verdict === "conforms" ? "pass" : "no")}, p.verdict === "conforms" ? "Conforms" : p.unmet + " to fix"),
    el("button", {class: "btn", type: "button", "aria-label": "Details for " + p.name, onclick: () => toFix(p)}, "Details"));
  const fit = kind => info.profiles.filter(p => p.kind === kind && p.fits !== "no");
  const part = (title, intro, ps) => ps.length ? [el("h2", {}, title), el("p", {}, intro), ps.map(row)] : [];
  const unsure = info.profiles.find(p => p.fits === "unsure");
  add(panel, unsure && el("p", {class: "hint"}, "The CBOM does not state what kind of subject it describes, or at which stage. The checker cannot tell which profiles fit, so it shows all of them."),
    part("Steps", "Each step asks for more than the one before. Most CBOMs start with the first.", fit("depth")),
    part("Uses", "Each of these supports a different decision. Choose the ones your readers need. None is higher than another.", fit("use")),
    part("Sectors", "These make sense only for the products they name. The checker cannot tell whether yours is one, so a verdict here means nothing for other products.", fit("sector")));
  const others = info.profiles.filter(p => p.fits === "no");
  if (others.length) add(panel, el("h2", {}, "Not for this CBOM"), el("ul", {class: "upcoming"},
    others.map(p => el("li", {}, p.name, el("small", {}, p.reason)))));
}

/* ---- what to fix ---- */
async function fix(panel) {
  const box = el("select", {id: "which", onchange: e => { selected = e.target.value; show("fix"); $("which").focus(); }});
  const name = {yes: "Fits this CBOM", unsure: "May fit this CBOM", no: "Not for this CBOM"};
  for (const fits of ["yes", "unsure", "no"]) {
    const ps = info.profiles.filter(p => p.fits === fits);
    if (ps.length) box.append(el("optgroup", {label: name[fits]}, ps.map(p => el("option", {value: p.file, selected: p.file === selected},
      p.name + (p.verdict === "conforms" ? ": conforms" : ": " + p.unmet + " to fix")))));
  }
  const p = info.profiles.find(x => x.file === selected);
  add(panel, el("div", {class: "tools"}, el("label", {for: "which"}, "Profile"), box), el("p", {}, p.question),
    p.fits === "no" && el("p", {class: "hint"}, p.reason + " The results below are therefore of little use."));
  const {py} = await engine;
  const r = call(py, "checker_core", "analyse_json", "/repo/document.json", "/repo/" + p.file, "/repo/" + HERE + "guidance.json");
  if (!panel.isConnected) return;
  if (r.error) return status(r.error, true);
  add(panel, fixes(r));
}

/* ---- contents ---- */
function contents(panel) {
  const box = el("div", {}), MAX = 200;
  const draw = () => {
    const q = $("find") ? $("find").value.trim().toLowerCase() : "";
    const shown = info.contents.map(t => [t, t.rows.filter(r => !q || r.some(c => c.toLowerCase().includes(q)))]).filter(([, rows]) => rows.length);
    box.replaceChildren(...(shown.length ? shown.flatMap(([t, rows]) => [el("h2", {}, t.title + " (" + rows.length + ")"),
      el("div", {class: "tablewrap"}, el("table", {class: "list"}, el("thead", {}, el("tr", {}, t.columns.map(c => el("th", {scope: "col"}, c)))),
        el("tbody", {}, rows.slice(0, MAX).map(r => el("tr", {}, r.map(c => el("td", {}, c))))))),
      rows.length > MAX && el("p", {class: "fileline"}, "The first " + MAX + " are shown. Search to find the others.")].filter(Boolean))
      : [el("p", {}, q ? "Nothing in this CBOM contains “" + q + "”." : "The CBOM lists nothing that the checker reads.")]));
  };
  add(panel, el("div", {class: "tools"}, el("label", {for: "find"}, "Search"), el("input", {type: "search", id: "find", placeholder: "AES-256-GCM", oninput: draw})), box);
  draw();
}

/* ---- map ---- */
function map(panel) {
  const m = info.map, MAX = 40;
  const types = [...new Set(m.interfaces.map(i => i.type))];
  const on = new Set(types);
  let can = m.interfaces.length > 0 && !m.edges.some(e => e.how === "in use" && m.algorithms.some(a => a.id === e.to && !a.literal));
  let picked = null;
  const canvas = el("div", {class: "mapwrap", tabindex: "0", role: "region", "aria-label": "Map of the CBOM"});
  const detail = el("div", {class: "mapdetail", "aria-live": "polite"});
  const hasSupported = m.edges.some(e => e.how === "supported");
  if (!m.interfaces.length && !m.algorithms.length && !m.libraries.length) return add(panel, el("p", {}, "The CBOM lists nothing that can be drawn."));
  add(panel, el("p", {}, m.interfaces.some(i => i.declared) ? "The map shows where the product uses cryptography, which algorithms each place uses, and which library implements them. Select a box to follow its links."
      : "This CBOM declares no interface, so the map can only show what it lists. It cannot show where each algorithm is used."),
    el("div", {class: "tools"},
      m.interfaces.length > 8 && el("input", {type: "search", id: "mapfind", "aria-label": "Find an interface", placeholder: "Find an interface", oninput: () => draw()}),
      types.length > 1 && types.map(t => el("label", {}, el("input", {type: "checkbox", checked: true,
        onchange: e => { e.target.checked ? on.add(t) : on.delete(t); draw(); }}), t)),
      hasSupported && el("label", {}, el("input", {type: "checkbox", checked: can, onchange: e => { can = e.target.checked; draw(); }}), "Also show algorithms that are supported but not in use")),
    canvas, detail);

  function draw() {
    picked = null;
    const q = $("mapfind") ? $("mapfind").value.trim().toLowerCase() : "";
    const all = m.interfaces.filter(i => on.has(i.type) && (!q || (i.label + " " + i.ref).toLowerCase().includes(q)));
    const left = types.flatMap(t => all.filter(i => i.type === t)).slice(0, MAX), seen = new Set(left.map(i => i.id));
    const edges = m.edges.filter(e => seen.has(e.from) && (can || e.how === "in use"));
    const used = new Set(edges.map(e => e.to)), filtered = left.length < m.interfaces.length;
    // Elements that no interface leads to are shown as well, unless the visitor is looking at a selection.
    const keep = n => used.has(n.id) || !filtered && !m.edges.some(e => e.to === n.id);
    const y = {}, place = [];
    const ROW = 40, H = 30, X = [336, 716, 14], W = [280, 230, 232];
    let at = 34, type = null;
    for (const i of left) {
      if (i.type !== type && types.length > 0) { place.push(svg("text", {class: "typehead", x: X[0], y: at + 12}, type = i.type)); at += 20; }
      y[i.id] = at; at += ROW;
    }
    const centre = n => { const ys = edges.filter(e => e.to === n.id).map(e => y[e.from]); return ys.length ? ys.reduce((a, b) => a + b, 0) / ys.length : 1e9; };
    const order = ns => ns.filter(keep).map(n => [centre(n), n]).sort((a, b) => !!a[1].literal - !!b[1].literal || a[0] - b[0]).map(p => p[1]);
    const mid = order(m.algorithms), right = order(m.libraries);
    const stack = ns => { let t = 54; for (const n of ns.slice(0, MAX)) { y[n.id] = t; t += ROW; } return t; };
    const height = Math.max(at, stack(mid), stack(right)) + 10;
    const nodes = {};
    const box = (n, col, cls) => {
      const gap = n.gaps && n.gaps.length ? n.gaps.length + " missing" : "";
      const g = svg("g", {class: "node " + cls + (n.linked ? "" : " loose") + (n.literal ? " says" : ""), tabindex: "0", role: "button",
        "aria-label": n.label + (gap ? ", " + gap : "") + (n.linked ? "" : ", not linked"), transform: "translate(" + X[col] + "," + y[n.id] + ")",
        onclick: () => pick(n), onkeydown: e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); pick(n); } }},
        svg("title", {}, n.label), svg("rect", {width: W[col], height: H, rx: 6}),
        svg("text", {x: 11, y: 20}, short(n.label, Math.floor((W[col] - (gap ? 88 : 20)) / 6.9))),
        gap && svg("text", {class: "sub", x: W[col] - 9, y: 20, "text-anchor": "end"}, gap));
      nodes[n.id] = g;
      return g;
    };
    const line = e => {
      const lib = e.to.startsWith("l:"), ya = y[e.from] + H / 2, yb = y[e.to] + H / 2;
      const a = lib ? X[0] : X[0] + W[0], b = lib ? X[2] + W[2] : X[1], bend = (b - a) / 2;
      return svg("path", {class: "edge" + (e.how === "supported" ? " can" : ""), "data-a": e.from, "data-b": e.to,
        d: "M" + a + " " + ya + "C" + (a + bend) + " " + ya + " " + (b - bend) + " " + yb + " " + b + " " + yb});
    };
    const visible = edges.filter(e => y[e.to] != null);
    const drawing = svg("svg", {viewBox: "0 0 960 " + height, role: "group", "aria-label": "Libraries, interfaces and algorithms"},
      svg("text", {class: "colhead", x: X[0], y: 20}, m.interfaces.some(i => i.declared) || !m.interfaces.length ? "Where it is used" : "Protocols found"),
      svg("text", {class: "colhead", x: X[1], y: 20}, "Algorithms"), svg("text", {class: "colhead", x: X[2], y: 20}, "Libraries"),
      place, visible.map(line), left.map(i => box(i, 0, "use")), mid.slice(0, MAX).map(a => box(a, 1, "alg")), right.slice(0, MAX).map(l => box(l, 2, "lib")));
    canvas.replaceChildren(drawing);
    const hidden = [[all.length - left.length, "interface"], [mid.length - MAX, "algorithm"], [right.length - MAX, "library"]].filter(h => h[0] > 0);
    const legend = [m.interfaces.some(i => i.gaps.length) && "“Missing” counts the facts that the " + info.map.gapsFrom.toLowerCase() + " profile requires and the interface does not state.",
      can && hasSupported && "A dashed line means supported, but not stated as in use.",
      [...mid, ...right].some(n => !n.linked) && "A box with a dashed border is not linked to " + (m.interfaces.some(i => i.declared) ? "any interface." : "anything that uses it."),
      hidden.length && "Not shown: " + hidden.map(([n, w]) => plural(n, w, w === "library" ? "libraries" : w + "s")).join(", ") + "."].filter(Boolean);
    const rest = () => detail.replaceChildren(el("p", {class: "fileline"}, legend.join(" ")));
    rest();

    function pick(n) {
      const again = picked === n.id;
      picked = again ? null : n.id;
      drawing.classList.toggle("picked", !again);
      for (const g of Object.values(nodes)) g.classList.remove("on", "near");
      drawing.querySelectorAll(".edge").forEach(p => p.classList.remove("on"));
      if (again) return rest();
      nodes[n.id].classList.add("on");
      const links = visible.filter(e => e.from === n.id || e.to === n.id);
      for (const e of links) nodes[e.from === n.id ? e.to : e.from].classList.add("near");
      drawing.querySelectorAll(".edge").forEach(p => { if (p.dataset.a === n.id || p.dataset.b === n.id) p.classList.add("on"); });
      const label = id => [...m.interfaces, ...m.algorithms, ...m.libraries].find(x => x.id === id).label;
      detail.replaceChildren(el("b", {}, n.label), n.protocol ? ", " + n.protocol : "", n.purl ? ", " + n.purl : "",
        n.gaps && n.gaps.length ? el("p", {}, "Not stated or not accepted: " + n.gaps.join(", ") + ".") : "",
        links.length ? el("ul", {}, links.map(e => el("li", {}, label(e.from === n.id ? e.to : e.from) +
          ": " + e.jobs.join(", ") + (e.how === "supported" ? " (supported)" : "")))) : el("p", {}, "Not linked to anything."));
    }
  }
  draw();
}

/* ---- wiring ---- */
EXAMPLES.forEach(([label, path]) => $("examples").append(el("button", {class: "btn", type: "button", onclick: async () => {
  try { current = {name: path.split("/").pop(), bytes: new TextEncoder().encode(await text(path))}; }
  catch (err) { return run++, stop(err.message + ". Open this page through a web server, or use the single-file version."); }
  open();
}}, label)));
$("pick").addEventListener("click", () => $("file").click());
$("file").addEventListener("change", e => { choose(e.target.files[0]); e.target.value = ""; });
$("again").addEventListener("click", () => { run++; stop(""); $("pick").focus(); });
window.addEventListener("dragover", e => { e.preventDefault(); $("drop").classList.add("over"); });
window.addEventListener("dragleave", e => { if (!e.relatedTarget) $("drop").classList.remove("over"); });
window.addEventListener("drop", e => { e.preventDefault(); $("drop").classList.remove("over"); choose(e.dataTransfer.files[0]); });
})();
