# 0029. The checker page runs the reference validator in the browser

- **Status:** Proposed
- **Date:** 2026-12-19
- **Aspect:** 3.13 — Examples and tooling (with consequences for 3.5)
- **Topic / issue:** follows decision 0018
- **Deciders:** chair's call, for review by the working group
- **Decision rule applied:** owner call, provisional

## Context

Decision 0018 was taken because a static site could not run the reference tool, which is written in
Python. The Demo page was therefore a second implementation, and the decision asked for a test that
compares the two. The Demo page now shows reports that the validator produced in advance.

Neither form lets a producer check its own CBOM. Until now that has required Python and a command line.
Python can now run inside a browser (Pyodide), so a static page can run `validate_cbom.py` itself.

## Options considered

- **Option A — Keep the command line only.** Nothing new has to be maintained. (trade-off: producers who
  do not use Python cannot check their CBOM.)
- **Option B — Run the validator on a server.** The page would be small and quick. (trade-off: a CBOM can
  be confidential, and it would have to be uploaded. Somebody would have to operate the server.)
- **Option C — Write the evaluation again in JavaScript.** The page would need no Python. (trade-off: this
  is the second implementation that diverged once already, as decision 0018 describes.)
- **Option D — Run the reference validator in the browser.** There is one implementation, and the CBOM
  stays on the visitor's computer. (trade-off: the first visit downloads about 6 MB, from a third party.)

## Decision

Option D. The page is published at `/checker/`, as a prototype, with these conditions:

1. Every verdict comes from `validate_cbom.py`. The page holds no rule and no evaluation logic. It reads
   levels, accepted values and conditions from the profiles.
2. The CBOM is not uploaded, and the page says so. Its security policy lets its scripts connect only to
   the site itself and to the host that serves Python.
3. The page offers published profiles only. Draft profiles are left out until they are published.
4. The page shows how much a CBOM discloses and which quality checks it passes. It gives no score, and it
   does not rate the strength of the cryptography (decisions 0002 and 0019).
5. A result on the page is not a conformance claim.

Decision 0018 still applies to the Demo page. Its statement that a static page cannot run the reference
tool is no longer true.

## Rationale

A single implementation cannot disagree with itself. This is the argument of decision 0018 for loading the
rules instead of copying them, and it can now be applied to the evaluation as well. Keeping the file in the
browser matters because a CBOM can show where a product is weak.

## Consequences

- `tests/check-checker.py` is part of the profile tests. It fails when a profile rule has no guidance, when
  an example in the guidance does not satisfy its rule, or when the page would show another verdict than
  the validator. Whoever changes a published profile also updates `docs/checker/guidance.json`.
- The page depends on cdn.jsdelivr.net. The page pins the version and checks the digest of the script that
  it loads first. A network that blocks this host cannot use the page. Serving Python from the site would
  remove the dependency and is left open.
- The guidance and the quality checks are first drafts and need a review by the working group.
- Reversing this decision means removing `docs/checker/`, its test, and the links to it. No profile, example
  or tool depends on the page.

## Links

- Implemented in `docs/checker/`, `tests/check-checker.py` and `tools/build_checker_standalone.py`.
- Related: [0002](./0002-facts-in-cbom-judgements-in-policy.md),
  [0018](./0018-the-demonstration-is-checked-against-the-tool.md), [0019](./0019-a-family-ordered-by-depth.md).
