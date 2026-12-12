# Review of the application-domain documents: summary

Summary · 12 December 2026 · Mike

All ten application-domain documents were reviewed twice, as planned in [`review-panel.md`](review-panel.md): once by a technical reviewer with the sector's skills, and once by an English clarity editor. The twenty reports are in this folder. Each finding has a Decision column for the author.

## Counts

| Document | Technical: errors | Technical: major | Technical: minor | English: major | English: minor |
|---|---|---|---|---|---|
| Operational technology | 5 | 11 | 16 | 16 | 67 |
| Telecommunications | 6 | 12 | 22 | 18 | 61 |
| SaaS and cloud services | 6 | 19 | 16 | 10 | 64 |
| Financial services | 5 | 10 | 17 | 6 | 59 |
| HSMs and key management | 4 | 12 | 13 | 10 | 35 |
| Healthcare | 4 | 11 | 18 | 6 | 30 |
| Automotive | 5 | 17 | 12 | 6 | 42 |
| Identity | 5 | 11 | 14 | 9 | 36 |
| Defence and national security | 5 | 9 | 15 | 9 | 46 |
| PKI and trust services | 4 | 13 | 16 | 8 | 42 |
| **Total** | **49** | **125** | **159** | **98** | **482** |

The English review uses only two severities, because errors of fact belong to the technical review.

## What the reviews agree on

**1. The older drafts have not caught up with Release 1.** Most documents were drafted before the attribute renames (decision 0028) and before R2-30 to R2-34 were resolved. Every technical review found the same kinds of drift:

- register items (R2-xx) cited where Publication 2 now has a position (for example R2-30 is position 46, R2-32 is position 48, R2-33 and R2-34 are positions 49 and 50);
- attributes used in a sense Annex C does not give them, or proposed as new when they already exist (`productCertificationScheme` in the HSM and financial services drafts; `keyCustody` in the SaaS draft; `credentialLifetime` in the identity and PKI drafts);
- profiles applied at stages or to subject types they do not accept (the PKI CA profile, the automotive design and procurement records, the defence national security profile's base);
- protocol names that join an application protocol to its TLS layer, against Publication 2, 5.2.

**2. Terms are used before they are explained.** All ten English reviews name this as the most common pattern. Working-group terms ("Release 1", "change core", "depth", "context pointer", "disclosure states", the R2 numbers, rule identifiers) and sector abbreviations are used without explanation. Every document also omits what "joined, not merged" means.

**3. Status words disagree with themselves.** Positions are "proposed" in one chapter and "decided" in another; profiles are described in the present tense and listed as not yet written; purposes say "would cover" when the chapters are drafted.

**4. Compressed sentences and hidden actors.** Fragments such as "at MAY" or "blocked by a standard", profiles written as if they act, and a tool that "checks" where the convention says it evaluates.

## Findings that change the methodology

These go beyond one document and need a decision, then a change to Release 1 or a register item.

| Finding | Raised by | Proposed handling |
|---|---|---|
| An observed `protocolVersion` of `unknown` makes every passively observed Modbus, DNP3 or IEC 104 record fail the entry profile. The sentence added for issue #101 causes this | OT | A literal such as `not-on-wire`, as `none` was added to `terminatedBy` for #98 |
| `productCertificationScheme` has no value for PCI PTS HSM, and a derived profile cannot add one | HSM, financial services | A Release 1 vocabulary change, or a new attribute |
| `credentialLifetime` holds one value per interface, so it cannot state different lifetimes per token or credential type, or two validity periods for a CA | Identity, PKI | A register item |
| The symmetric migration in payments needs attributes Release 1 lacks: a MAC algorithm and a PIN block format | Financial services | A register item |
| A classified interface "with its facts withheld" cannot conform, because only I9 is withholdable | Defence | A register item on withholding in restricted variants |
| CNSA 2.0 IKEv2 runs ECDH and then ML-KEM in sequence (RFC 9370), which Release 1 cannot express | Defence | A register item |
| IEC 62443 assigns security levels per zone and conduit, not per system | OT | Change the draft `ot-system` profile |
| Publication 2 (5.2, 10.4) still calls the JOSE specification for ML-DSA an Internet-Draft; it is RFC 9964 | Identity | An erratum, with the Keycloak roadmap update |

## Facts to confirm before applying

Reviewers disagreed with sources the drafts used. These must be checked against the primary source before any change:

- **DoW PQC Strategy dates (defence).** The draft follows the Department's press release: high-impact systems by 2030 and the whole force by 2031. The reviewer reads the strategy as support by 31 December 2030 and use by 31 December 2031. The PDF refuses automated access and has to be read in a browser.
- **CNSA 2.0 FAQ version (defence).** The reviewer could not find version 2.2 (October 2026). The regulation catalogue records it as checked against the primary source (#97). Probably the reviewer is wrong; confirm on the NSA page.
- **UN R156 dates (automotive).** The reviewer's dates come from the UK Vehicle Certification Agency; confirm in the EU text.
- **Root lifetimes in root programs (PKI).** The reviewer says Chrome and Mozilla now limit TLS trust in a root to 15 years from key generation; confirm in the root program policies.
- **`keysStoredIn` value `none` (OT).** The reviewer says Annex C does not define it; Publication 2 says PQC Migration Extended does. Check Annex C.

## Proposed order of work

1. **Methodology decisions** in the table above, so that the documents are corrected against a settled Release 1.
2. **Errors** in each document (49), after the facts above are confirmed.
3. **A shared fix for terms:** a short standard section in every domain document, "Terms this document uses", explaining Release 1, the record types, the disclosure states, joining, and the profiles it names, with a pointer to Publication 1, 3.10 for abbreviations. This removes a large share of the English findings at once.
4. **Major findings** per document, technical then English.
5. **Minor findings** in one editing pass per document, using the English reports' proposed rewrites.

The documents that need the most rework are identity (its reasoning on curves, composite signatures and the forgery window), SaaS (its contradictions with Service Disclosure) and telecom (its TLS profile and internal contradictions). The PKI and defence drafts are new and their errors are mostly in proposed profiles, which are easier to fix before anyone builds on them.
