# tests/

Automated checks for the methodology's example profiles, CBOMs and validator,
and for the data files that drive the site's generated pages.

## Running them

```bash
bash tests/run-profile-tests.sh    # profiles, CBOMs, validator
python3 tests/check-site-data.py   # meetings and presentations data
```

Python 3 is the only requirement for most of the suite. The schema checks need `jsonschema`
(4.18 or later) for the CycloneDX 2.0 examples and `cyclonedx-python-lib` for the CycloneDX 1.7
legacy examples; each skips itself with a message when its dependency is absent. Set `PYTHON` to use a specific interpreter:

```bash
PYTHON=python3.12 bash tests/run-profile-tests.sh
```

Exit status is 0 when every test passes. CI runs both on any change under
`docs/methodology/`, `docs/_data/` or `tests/`, so a broken example or a broken
download link fails visibly rather than sitting on the published site.

## Site data

`check-site-data.py` covers `docs/_data/meetings.yml`,
`docs/_data/presentations.yml` and `docs/_data/tooling.yml`. Jekyll builds all of
the following without complaint, and each is visible to a visitor:

| Check | Why it matters |
|---|---|
| A presentation has exactly one of `file:` and `url:` | Neither means there is nothing to download; both means the page silently prefers one. |
| A `file:` is actually committed under `docs/assets/presentations/` | Otherwise the download button 404s. |
| A presentation's `meeting:` matches a real meeting number | Otherwise the cross-link between the two pages goes nowhere. |
| Meeting numbers and presentation ids are unique | Both are linked to from the other page. |
| `date` parsed as a date, `time` as `"HH:MM"` | Unquoted, YAML reads `15:00` as the number 900. |
| No presentation uses `size:` | `size` is a reserved Liquid property; on an entry lacking the key it renders the field count. |
| A future meeting carries no recording, a past one no join link | Cheap signs the entry was not updated after the meeting. |
| A tool's `functions`, `methods`, `licensing` and `status` each have a label in `_config.yml` | An unlabelled value renders as a blank chip or badge. |
| A tool has an `evidence` URL and a `checked` date that is not in the future | The admission rule is a maintainer's statement of CBOM support; an entry without one should not be listed. |
| Tool ids are unique slugs, tool names are unique, and `methods` appears only on a generator | The id is the page anchor; a duplicate name is usually the same tool added twice. |

It also reports, without failing: placeholder entries still marked
`example: true`, a past meeting with no recording yet, a committed deck that no
entry lists, any `filesize:` that disagrees with the file on disk, a tool not
checked for over a year, an open-source tool with no `license`, and a tool flagged
`verify: true`.

It skips itself with a message if PyYAML is not installed.

## What is covered

Two of the three conformance targets in the Conformance section are covered
here. A **CBOM document** is checked against a profile by `validate_cbom.py`,
and a **profile** is checked against the methodology by `check_profile.py`. The
third target, an evaluation tool checked against the methodology's semantics, is
what this suite is an early form of.

| Area | Checks |
|---|---|
| Artifacts | Every JSON artifact parses; both Python tools are syntactically valid. |
| Baseline profile | The conforming CBOM is accepted and its withheld `implementingLibrary` is reported as `HELD`; the non-conforming one is rejected on product rule P2. |
| Carrier version bands | 1.6 and 1.8 copies are accepted and flagged legacy and newer; a 1.5 copy is refused with exit 4, a REFUSED verdict, no rule results, and a JSON report marking it unassessed. Four bands need four inputs, which is why a 1.8 copy is generated. |
| Derived PQC profile | The conforming CBOM is accepted and the base profile resolves; the non-conforming one trips both conditional rules and the tightened inherited rule. |
| Composition | The document that fails the derived profile still conforms to the base, which is the tightening doing its work. A fixture with a relaxing override is rejected with exit code 3. |
| Withholdable MUST | A withheld marker satisfies baseline rule I9; the same document with the marker stripped does not, and is reported as undeclared rather than withheld. This is the only combination in which the disclosure model changes a verdict, and before profile v0.3 no rule exercised it. |
| Capability per cryptographic purpose | The conforming migration document states a different status for key establishment and for entity authentication on one interface, which is the position a single per-interface status could not express. The conditional blocker resolves inside a purpose entry. A missing entry is reported against the purpose it is missing for, whether that purpose is in scope or deferred, and stripping the deferred purposes from a conforming document breaks conformance — that obligation is the ratchet, so it is asserted rather than assumed. |
| Accepted lifecycle stages | The conforming migration document, with one interface moved to the `intended` stage, fails rule I8 against the migration profile and is reported as a stage the profile does not accept. The same document still conforms to the baseline, which accepts all four stages, so the narrowing belongs to the derived profile rather than to the vocabulary. |
| Profile well-formedness | All six published profiles satisfy C1 to C18, including under `--strict`. One fixture per MUST requirement confirms that each is enforced and that the right requirement is the one reported. |
| SHOULD handling | A profile failing only SHOULD requirements still passes, and `--strict` promotes those failures. |
| Constraint monotonicity | An override may raise an inherited minimum and may not lower it, may narrow a permitted-value list and may not widen it, may lengthen a required prefix and may not shorten it, and may add an obligation but not drop one. A constraint kind the comparison does not recognise is refused rather than assumed safe. The counterpart is asserted too: the raised minimum is accepted, recorded as a composition note, and then fails a document. |
| Rules that can pass and fail | A rule with an unimplemented constraint key used to report `ok` against every value; one naming a vocabulary that does not exist failed every value without saying why; one with no constraint tracebacked the validator. All three are now C17 failures and profile errors. |
| Four disclosure outcomes | One document carries all four on a single interface: a withheld library, an encryption algorithm declared unknown, an undeclared authentication algorithm, and a key exchange disclosed normally. Withheld satisfies I9, the other two absences fail their rules, and the three are reported distinctly, which is what T2 forbids collapsing. A subject with no administrative surface satisfies product rule P2 by stating the absence; stripping the statement leaves silence, which fails. |
| Entry profile | The entry profile is well-formed, and the Keycloak documents sort into groups: the scanner output conforms to neither depth; the record missing its management interfaces, the record exercising the four disclosure states, the design record and the observation with a gap are rejected by the baseline and conform to the entry profile; the product record conforms to both. A shared rule is cited against the tag of whichever profile imposed it (decision 0011). |
| The family is one ladder | `check-family.py`. A family ordered by depth claims that conformance at a depth carries conformance below it, and the two profiles are siblings rather than parent and child, so nothing structural enforces it (Q51). The check requires that the deeper profile drops no rule, that shared rules are identical, that the vocabularies and identifier schemes they resolve against are identical &mdash; `enumRef` resolves per profile, so the same rule text can permit different values at two depths &mdash; that the disclosure convention matches, that scope and carrier range do not widen, and that every committed document conforming to the baseline conforms to the entry profile. It also fails if no document sits between the two depths, since a family whose rungs nothing distinguishes has one rung. Checked against four deliberate divergences: an extra rule at the shallow depth, a widened vocabulary, a raised carrier minimum, and a changed marker prefix. |
| The change core stays in step | `check-core.py`. The change core is a sibling of pqc-migration, not its base, so no rule id moves (decision 0023). The check requires every rule the two share under one id to be identical, the vocabularies those rules resolve against to be identical, and both to pin the same base and the same override. |
| Demonstration page | The page renders `demo-reports.json`, which `tools/build_demo_reports.py` generates with `validate_cbom.py`. `check-demo.py` regenerates the reports and fails if the committed file differs, checks that the page loads the reports and holds no copy of any rules file (decision 0018). |
| Checker page | The page at `/checker/` runs `validate_cbom.py` in the browser. `check-checker.py` checks that it reports the validator's verdicts for every example, that every rule of the published profiles has guidance whose example satisfies the rule, that each quality check notices its fault, and that every file the page loads is published. See decision 0029 |
| Every example's verdicts | `check-examples.py` evaluates each Keycloak example against the profiles it is meant to show something about, with the documents it cites supplied, and requires exactly the expected failed rules. |
| The starter kit for real examples | `check-real-example-kit.py` fails if the nginx or PostgreSQL records differ from what `drafts/real-example-kit/build.py` writes from their `facts.yml`, if the filled-in template does not conform at every level, or if a common mistake is not reported. |
| The example claim | `check-claim.py` runs `validate_cbom.py --verify-claim` on `claim-example.json` and the product record, and fails if the digest no longer matches or a verdict is no longer reproduced. It also writes a fresh claim with `--claim` and fails if anything other than the issue time differs, so a rule added under an unchanged profile version shows up in the rule counts and lists (issue #123). Rebuilding the examples changes the digest, so the claim is regenerated with them. |
| 1.x to 2.0 conversion | `check-cdx17-to-20.py` converts every legacy example and every document in `fixtures/cdx17/` with `cdx17_to_20.py` alone, and requires valid CycloneDX 2.0. `fixtures/cdx17/cdxgen-ssh2-1.7.cdx.json` is trimmed from cdxgen 12.9.3 output and carries 1.x constructs the profile examples do not use: authors and publisher on a component, identity evidence keyed by `field`, and no `metadata.component` (the converter must refuse it, then convert it with a subject added). Small documents built in the check test the identifier keys, nested components and services, and identity evidence for a name one by one: it is dropped (2.0 has no scheme for a name), the element's 1.x occurrences are carried unchanged, and the command line names each element whose name evidence is dropped and says whether it has occurrences with a location. Further small documents test that a call stack and annotations are kept in the 2.0 form, and that the command line names each top-level section and each annotation signature it drops. |
| A scanner's CBOM | `check-scanner-converter.py` runs `scanner_to_profile.py` on a hand-written source-scan fixture (1.6, and a static 2.0 one with a nested element, a library that provides it, an annotation and a system party of its own), on CBOMkit's published scan of Keycloak and on cdxgen output for ssh2 (both trimmed), on the working group's network scanner example, and on a CBOM that is not a scanner's: the one a lab page's own code writes for a TLS 1.3 handshake. One section per property: the scanner's content is kept as `cdx17_to_20.py` converts it and the answers only add; each interface is a new element from which the validator reads every fact it reads from the scanner element, each value taken from the scan cited to `party:scanner` (labelled from the first `metadata.tools` entry, never from a subject party); unknown keys, values outside the vocabularies, answers that contradict the scan, a non-protocol scannerElement, duplicate bom-refs or JSON keys, and a scanner document whose structure the converter reads has the wrong JSON types are refused with exit 2, leaving an existing output file untouched; a fact the scanner declares unknown is filled by the answer; facts from the scan are reported per interface, `scan + producer` where the answers add to one; the output is deterministic and valid CycloneDX 2.0, and without jsonschema the verdict line says the schema was not checked; a fact nobody supplied is recorded as unknown; each 1.x element whose identity evidence for the name is dropped is a note. On the lab's CBOM, whose hybrid group X25519MLKEM768 is written as a combiner and whose algorithms carry identity evidence for the name by instrumentation, the interface conforms, I3 read through the combiner; each of the eight name entries is a note, with no location invented; and the document fails only R1, since the lab publishes no SBOM and no profile lets a document declare one absent. |
| CycloneDX validity | `check-cyclonedx.py` validates the CycloneDX 2.0 examples and perspectives against the pinned 2.0 schema in `schemas/cyclonedx-2.0/`, and the 1.7 legacy examples against the 1.7 schema. |
| Deployment records and joins | Citations are checked by hash; implementation facts follow `correspondsTo` through two documents; a changed cited revision fails; an unsupplied cited document leaves inherited values unresolved, not failed. |
| Context documents | `check-context.py` checks that every hashed pointer in the Keycloak product record resolves to a committed file with a matching SHA-256, that each VEX statement names an SBOM component implementing a declared interface, that each library links to its SBOM entry, that every `deployment-defined` value has guidance, and that the roadmap agrees with the record's capability statuses. |
| Reference rules | Pointers are checked for kind, carrier type, hash and access protocol; R5 fires only where a value is `deployment-defined`. |
| Policies | Each committed policy result reproduces from its policy and CBOMs at the fixed evaluation date, and names the policy version and every CBOM by digest. `check-policy-names.py` checks that an algorithm name that the classification set does not know is listed, and is never counted as one that misses the target (R2-59). |
| Rule numbering | A rule id is local to the profile that declares it and is cited as `<profileTag>#<ruleId>`. Three profiles in one chain each number from `I1`, and one report shows `interface-disclosure#I1`, `pqc-migration#I1` and `sector-settlement#I1` together. A tightened rule keeps the id of the profile that introduced it. A third-level profile may not relax a rule its *grandparent* introduced, and may not take a tag an ancestor already uses. |

## Exit codes

`validate_cbom.py`:

| Code | Meaning |
|---|---|
| 0 | Conforms |
| 1 | Does not conform |
| 2 | Usage error, or an input document or profile could not be read or parsed |
| 3 | Profile error, such as an override that relaxes an inherited rule |
| 4 | Refused: the carrier version is below the profile's minimum, so nothing was assessed |

The distinction between 1 and 3 matters to these tests: a CBOM failing a profile
is a normal result, while an invalid profile is a defect in the profile itself.
The distinction between 1 and 4 matters more, because the Conformance section
makes it a MUST and the suite previously asserted the wrong one: a refused
document was never assessed, and may be perfectly adequate.

`check_profile.py`:

| Code | Meaning |
|---|---|
| 0 | Well-formed |
| 1 | Not well-formed, or a SHOULD failed under `--strict` |
| 2 | Usage error, or the file could not be read or parsed |

## Fixtures

Every fixture is deliberately defective and none should be copied as a model for
a real profile.

`cdx17/` is the exception: it holds real CycloneDX 1.x scanner output, trimmed, as the input of
`check-cdx17-to-20.py`.

`scanner/` is the other exception. It holds the input of `check-scanner-converter.py`: a CBOM in
the shape a source-code scanner writes, in 1.6 and 2.0, the producer's answers for it and the SBOM
they point to, all written by hand; a trimmed copy of CBOMkit's published Keycloak scan
(Apache-2.0) with a tester's answers; a tester's answers for the cdxgen CBOM in `cdx17/`; an
operator's answers for the working group's network scanner example (`answers-network-scan.json`);
and a CBOM that the /tls page of a PQC testbed writes with its own code, kept as written but for a
comment, with the answers of the lab's author (`lab-tls-1.7.cdx.json`, `answers-lab-tls.json`).

| Fixture | Fails | Why it exists |
|---|---|---|
| `profile-invalid-relaxing.rules.json` | C7, and exit 3 from the validator | Extends the baseline and lowers an inherited rule from MUST to SHOULD, which monotonic extension forbids. |
| `profile-c1-no-objective.rules.json` | C1 | States no consumer and no decision, so there is no standard against which to judge whether it asks for the right things. |
| `profile-c2-no-applies-to.rules.json` | C2 | Declares no carrier acceptance range, leaving the format gate with no basis. |
| `profile-c3-names-instance.rules.json` | C3 | Requires an interface of type `nginx-https` and constrains `interfaceId`. Reproduces the defect corrected by decision 0001. |
| `profile-c4-no-withholdable.rules.json` | C4 | A rule that does not say whether withholding satisfies it, so the answer would depend on the validator's default. |
| `profile-c5-naming.rules.json` | C5 | Uses the rejected `Current` suffix, and a `Supported` attribute that is not list-valued. |
| `profile-c6-judgement.rules.json` | C6 | Requires `pqcPosture`, a derived judgement. Reproduces the attribute removed by decision 0002. |
| `profile-c7-diverging-block.rules.json` | C7 | Extends the baseline and restates `disclosure` with a different marker prefix. Nothing is relaxed and no rule changes, but the base's prefix is overridden silently and every marker would stop being recognised. |
| `profile-c7-widening-stages.rules.json` | C7, and exit 3 from the validator | Extends the migration profile and accepts the `intended` stage that its base rejects. Widening the accepted stages is a relaxation: a document reporting only intentions would conform here while failing the base. |
| `profile-c1-no-decision-options.rules.json` | C1 | States a consumer and a decision, but the decision is "to understand our cryptographic position" and no options are listed. The failure the action-choice test in Method step 1 exists to catch. |
| `profile-c11-no-scope.rules.json` | C11 | Declares no `scope`, so it says neither what kind of subject it describes nor which lifecycle stages it accepts, and a document reporting nothing but intentions would conform. |
| `profile-c12-capability-unpaired.rules.json` | C12 | Orientation `both`, requiring `keyExchangeSupported` and not `keyExchange`, so a consumer sees what an interface could negotiate and never what it does. |
| `profile-c12-inventory-capability.rules.json` | C12 | Orientation `inventory` while requiring `capabilityStatus`, so statements about a future state arrive under a label that promises present state. |
| `profile-c13-uncovered-purposes.rules.json` | C13 | A group rule covering only the purposes in scope, so a supplier conforms while saying nothing at all about the four the profile deferred. The floor a staged profile is meant not to become. |
| `profile-c13-unkeyed-group.rules.json` | C13 | A group keyed by a vocabulary the profile does not declare. It requires an entry for no keys, so every document passes it and the rule reads as satisfied — silent success rather than a loud failure. |
| `profile-relax-mincount.rules.json` | C7, and exit 3 from the validator | Lowers the inherited `endpointRoles` minimum from 2 to 1. Accepted before decision 0013, while C7 reported *no override relaxes it*. |
| `profile-relax-identifier.rules.json` | C7, and exit 3 from the validator | Replaces the inherited requirement that `implementingLibrary` be a `pkg:` Package URL with a bare presence check, so free text would satisfy the rule that exists to make records correlatable. |
| `profile-tighten-constraint.rules.json` | none — valid | Raises the same minimum from 2 to 3. The counterpart to the two above: a check that rejects relaxations is only worth having if it still admits the tightenings the mechanism exists for. |
| `profile-c17-unknown-constraint.rules.json` | C17, and exit 3 from the validator | `startswith` instead of `startsWith`. The evaluator recognised nothing and reported the rule as `ok` against every value — a rule that cannot fail, which is worse than a missing rule. |
| `profile-c17-unresolved-vocabulary.rules.json` | C17, and exit 3 from the validator | An `enumRef` naming a vocabulary the profile does not declare. The mirror defect: every value fails, and the report says only that the value was not accepted. |
| `profile-l3-settlement.rules.json` | none — valid | A third-level profile, extending the migration profile. It declares its own `P1` and its own `I1`, both of which *both* ancestors already use, which is the case the numbering scheme exists to make ordinary. |
| `profile-l3-relaxes-grandparent.rules.json` | C7, and exit 3 from the validator | A third-level profile making an attribute withholdable again that the base introduced and the parent tightened. Monotonicity holds transitively, and a qualified override resolves two levels up. |
| `profile-l3-tag-collision.rules.json` | C15, and exit 3 from the validator | A third-level profile taking its grandparent's tag. With two `interface-disclosure` tags in one family, the citation `interface-disclosure#I1` names two different rules. |
| `profile-c16-wrong-letter.rules.json` | C16 | A product rule numbered `I1` and an interface rule numbered `P1`. The letter is fixed by the section a rule sits in, because it is what tells a reader how often the rule is evaluated. |
| `profile-should-gaps.rules.json` | C8, C9, C10 only | Satisfies every MUST and no SHOULD. Also the template the others mutate. |

Every fixture fails exactly one MUST requirement, so a test can assert which
requirement was reported rather than only that something failed. Keeping that
property is the reason each fixture carries a `scope` object and a set of
`decisionOptions` it does not otherwise need: without them it would fail C11 and
C1 as well as the requirement it exists to exercise.

## Adding a test

Two helpers are available in the script. `expect_exit` takes a label, an
expected exit code, a CBOM and a profile. `expect_output` takes a label, a
string the output must contain, a CBOM and a profile. Both print a line to the
summary and set the overall exit status.
