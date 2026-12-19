# A page that checks a CBOM

A visitor chooses a CycloneDX file. The page shows what the CBOM contains, how much it discloses, which
profiles it meets, how good it is as a document, and what to add. It is a prototype and is not part of
Release 1. It is published at <https://pkic.github.io/cbom/checker/>, and decision
[0029](../../decisions/0029-the-checker-runs-the-reference-tool.md) records why it works as it does.

## Open it on your own computer

- **From the repository.** In the `docs` folder, run `python -m http.server 8000` and open
  <http://localhost:8000/checker/>.
- **Single file.** In the repository root, run `python tools/build_checker_standalone.py`, then
  double-click `docs/checker/cbom-checker-standalone.html`.

Both need an internet connection, because the browser downloads Python (Pyodide 314.0.8, about 6 MB)
from cdn.jsdelivr.net. The CBOM is not uploaded. The page's security policy allows its scripts to connect
only to its own site and to that address.

The site publishes only the `docs` folder, so every file that the page loads has to be there. For that
reason the page does not offer the draft profiles in `drafts/`. A profile can be added to `profiles.json`,
with its text in `guidance.json`, when it is published in `docs/methodology`.

## The tabs

| Tab | What it shows |
| --- | --- |
| Overview | The depth, the uses, the quality checks and the facts about the document |
| Map | Libraries, interfaces and algorithms, and the links between them |
| Profiles | Every profile with its verdict, and the reason where one does not fit |
| What to fix | For one profile: what is missing, why it matters, and an example to copy |
| Contents | Searchable lists of everything the checker reads |

## Depth, uses and quality

- **Depth** is how much the CBOM discloses: an asset list, then the entry profile, then the baseline. It
  follows decision 0019 and is not called a maturity level, because the working group keeps that term for
  judgements about a product.
- **Uses** are the other profiles. They support different decisions, so they are not higher steps.
- **Quality checks** look at the CBOM as a document. The page shows how many pass, and which do not. There
  is no weighted score and no judgement about the strength of the cryptography (decision 0002). The result
  is never written into the CBOM.

A percentage of stated facts was tried and dropped. The Keycloak example that leaves out its management
interfaces reaches 99% of the baseline and does not conform.

## Files

| File | Purpose |
| --- | --- |
| `index.html`, `checker.js` | The page. They contain no rule and no evaluation logic. |
| `cbom_inspect.py` | The overview, map, contents and the verdicts for all profiles. |
| `checker_core.py` | For one profile: groups the validator's results by what has to be fixed. |
| `quality.py`, `quality.json` | The quality checks and their text. Raise `version` when a check changes. |
| `guidance.json` | The explanation and example for each rule, keyed by rule id. |
| `profiles.json` | The profiles the page offers. |
| `registry-names.json` | Name patterns of the CycloneDX Cryptography Registry, with their date. |
| `tools/build_checker_standalone.py` | Puts everything into one HTML file, which is not committed. |
| `tests/check-checker.py` | The tests. They are part of `tests/run-profile-tests.sh`. |

All verdicts come from `docs/methodology/validate_cbom.py`. Levels, accepted values and conditions are read
from the profiles, so the guidance cannot disagree with them about these.

## Limits

- Only one document is read. A deployment or system CBOM cites others. The page leaves open what depends on
  them, and the rule that a system lists every interface of its products is not checked.
- The file is not checked against the CycloneDX schema.
- The checker cannot tell which sector a product belongs to. A product can meet a sector profile that was
  not meant for it.

## For the working group

1. Review the text in `guidance.json` and the checks in `quality.json`. Both are first drafts.
2. Decide whether the site should serve Pyodide itself, so that it does not depend on a third party.
