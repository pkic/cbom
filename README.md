# CBOM Profiles Working Group

A **CBOM profile** says what a Cryptography Bill of Materials must contain for one purpose, such as planning a post-quantum migration or evaluating a tender response, and how to check that a CBOM does. The **PKI Consortium CBOM Profiles Working Group** writes the methodology for defining such profiles, applies it to real sectors, and publishes the profiles, example CBOMs and tools that show it working.

The methodology is vendor-neutral and does not depend on one format. The example profiles are evaluated against CycloneDX 2.0, and a mapping shows how the same rules apply in SPDX.

**Website:** [pkic.github.io/cbom](https://pkic.github.io/cbom/) · **Charter:** [pkic.org/wg/cbom](https://pkic.org/wg/cbom/charter/) · **Status:** Release 1, Working Draft 0.1, open for comment

---

## What the working group produces

| Output | What it is | Where to find it |
|---|---|---|
| **Release 1 publications** | Three documents. *Foundations* sets out the problem and the terms. *Profiles and conformance* defines the model, how a profile is written, the attribute catalogue and what conformance means. *Applying the methodology* explains how to build a profile for a use case and govern it over time. | [Website](https://pkic.github.io/cbom/) (Word); [`publications/src`](publications/src) (Markdown source) |
| **Application-domain documents** | The methodology applied to one sector each: operational technology, telecommunications, SaaS and cloud services, financial services, HSMs and key management, healthcare, automotive, identity, defence and national security, and PKI and trust services. Drafts. | [Website](https://pkic.github.io/cbom/); [`publications/src`](publications/src) |
| **Example profiles** | Twelve published profiles, written as machine-readable rules files: a disclosure baseline, PQC migration at two depths, procurement, deployment, system and service disclosure, and change planning for IoT and OT. Eight more are drafted for the application domains. | [`docs/methodology`](docs/methodology) (`profile-*.rules.json`); [`drafts`](drafts) |
| **Example CBOMs** | 129 example records: 79 records of products, deployments, services and systems, and 50 failure variants that each break one rule. All but two are written in CycloneDX 2.0. | [Examples gallery](https://pkic.github.io/cbom/methodology/examples.html); [`docs/methodology/examples`](docs/methodology/examples) |
| **Real examples** | CBOMs of open-source software that the working group ran and measured, together with the evidence and the scripts. strongSwan, OpenBao, OpenSSH, nginx and PostgreSQL so far. Drafts. | [Website](https://pkic.github.io/cbom/examples/); [`drafts/strongswan-lifecycle`](drafts/strongswan-lifecycle), [`drafts/openbao-lifecycle`](drafts/openbao-lifecycle), [`drafts/openssh-lifecycle`](drafts/openssh-lifecycle), [`drafts/nginx-lifecycle`](drafts/nginx-lifecycle), [`drafts/postgres-lifecycle`](drafts/postgres-lifecycle) |
| **Reference tools** | A validator that checks a CBOM against a profile, a checker that checks a profile is well-formed, a policy evaluator, a stage comparison and a CycloneDX 1.7 to 2.0 converter. Python 3, no dependencies beyond the standard library. | [`docs/methodology`](docs/methodology) (`*.py`) |
| **Tooling registry** | Software that generates, consumes, validates or analyses CBOMs, and public collections of CBOMs, each listed on its maintainer's own statement. A listing is not an endorsement. | [Website](https://pkic.github.io/cbom/tooling/); [`docs/_data/tooling.yml`](docs/_data/tooling.yml) |
| **Example policies** | Policies that turn the facts in a CBOM into findings, such as the readiness gap between what a product can do and what a deployment uses, with the results they produce. | [`docs/methodology/policies`](docs/methodology/policies) |
| **Regulatory sufficiency catalogue** | For fourteen regulations and policies, including NIS2, the Cyber Resilience Act, DORA, NIST IR 8547 and Japan's CRYPTREC Ciphers List, whether a conforming CBOM gives a reader the facts needed to show the instrument is met. | [Website](https://pkic.github.io/cbom/methodology/regulation.html); [`regulation`](regulation) |
| **Training** | Sixteen interactive modules of 10 to 15 minutes each, following the methodology. | [Website](https://pkic.github.io/cbom/training/) |
| **Decision records** | The decisions taken so far and the reasons for them. | [`decisions`](decisions) |

---

## Where to start

You can read the publications in order, or start from the path that matches what you need.

- **You buy, operate or regulate products** and want to know what to ask suppliers for. Read *Foundations*, then the application-domain document for your sector, then browse the conforming records in the [examples gallery](https://pkic.github.io/cbom/methodology/examples.html).
- **You supply products or build CBOM tools** and want to produce or check conforming CBOMs. Open an example record close to your product in the gallery, read the profile it conforms to, and run the validator on your own CBOM. The failure variants are test cases: each one should fail exactly the rule its name gives.
- **You want to write a profile** for a new use case or sector. Read *Profiles and conformance* and *Applying the methodology*, then start from the example profile closest to your use case.
- **You want to take part in the working group.** Read [`CONTRIBUTING.md`](CONTRIBUTING.md). You do not need to install anything or use a command line.

---

## Check a CBOM in one command

The validator needs Python 3 and nothing else.

```bash
python3 docs/methodology/validate_cbom.py \
    docs/methodology/examples/cbom-openssh-10.0p2-product.cdx.json \
    docs/methodology/profile-pqc-migration.rules.json
```

The report lists every rule the profile applies, interface by interface, and ends with a verdict. Add `--with <file>` for each record the CBOM cites, so that citations and inherited facts can be checked.

---

## How the working group works

The working group keeps three things separate, so that a decision cannot get lost in a long comment thread.

| | Where it lives | What it is |
|---|---|---|
| **Deliberation** | a GitHub Discussion or Issue | the open argument: options, trade-offs and questions |
| **Decision** | a record in [`decisions`](decisions) | the agreed outcome, with its reasoning |
| **Artifact** | the publications, profiles and examples, changed by pull request | what the working group publishes |

Decisions are taken by lazy consensus: a proposal stands unless someone objects within the notice period. [`CONTRIBUTING.md`](CONTRIBUTING.md) explains the process in plain language.

The publications draw a line under the work carried out so far (decision 0027). Once they are issued, they are governed on the PKI Consortium platform, and the repository is kept consistent with them.

---

## Repository layout

```
.
├── publications/        # Release 1 and application-domain documents: Markdown sources, Word build
├── docs/                # the website (GitHub Pages)
│   ├── methodology/     # methodology pages, profiles, tools, policies and the examples gallery
│   │   └── examples/    # example CBOMs, with the SBOMs and guidance they cite under context/
│   ├── use-cases/       # the use cases the profiles serve
│   └── training/        # the training modules
├── drafts/              # application-domain profiles and examples still in draft
├── regulation/          # the regulatory sufficiency catalogue
├── decisions/           # decision records
├── tools/               # builders that generate the examples, reports and site data
└── tests/               # the test suite that checks every example and profile
```

---

## For maintainers

Every example CBOM, report and generated page is built by a script in [`tools`](tools). The test suite checks that each example still gets the verdicts the documentation gives it, and that every generated file is up to date:

```bash
bash tests/run-profile-tests.sh     # profiles, examples, tools and generated data
bash publications/build.sh          # rebuild the Word files from the Markdown (needs pandoc)
python3 tools/preview.py            # preview the methodology pages without Jekyll
```

CI runs the same checks on every pull request. [`tests/README.md`](tests/README.md) describes each check. [`CONTRIBUTING-tooling.md`](CONTRIBUTING-tooling.md) explains how the tooling list on the website is maintained, and [`labels`](labels) holds the one-time script that creates the repository's labels.

If anything here is unclear, open a Discussion in the **General** category and ask.
