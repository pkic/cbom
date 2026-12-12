# Fix log: SaaS and cloud services

Document: `publications/src/domain-saas-and-cloud-services.md`, Working Draft 0.1 (16 November 2026).
Technical report: `reviews/saas-and-cloud-services-technical.md` (41 findings).
Corrected document: `fixed/domain-saas-and-cloud-services.md`.
Fixing pass: 12 December 2026, following `reviews/fixer-brief.md`.

## Counts

| Decision | Count |
|---|---|
| Applied | 22 |
| Applied with change | 13 |
| Not confirmed | 0 |
| Deferred: methodology decision | 0 |
| Gap: next draft | 6 |
| Rejected | 0 |

## Decisions

| # | Decision | Reason |
|---|---|---|
| 1 | Applied with change | Chapter 5 now says the public variant must still declare its stores of customer data with key custody (`service-disclosure#P2`, `#I1`, `#I3`); 8.3 says the same. The report's question, whether backups and replicas count as stores under P2, is left for the author to check against the rules file. |
| 2 | Applied with change | P2 row, Annex B intro and the Annex B `absent:storage-interface` row now say that Publication 2, Annex C does not list `stores-no-customer-data`. Added to 12.3 as an open question. Release 1 not changed; the request to the Publication 2 editors is the author's to make. |
| 3 | Applied with change | The conflict with the C.1 definition of `keyCustody` is now stated in 8.6 and Annex B, and listed in 12.3. No resolution chosen (amend C.1 or add a new attribute): that is for the working group. |
| 4 | Applied | The `all-external` row moved from 12.1 to 12.2 as a proposal (narrow `coverage` to `all` or `all-external`, as Procurement P2). 8.3 says that Release 1 does not enforce it. The restricted half of the row stays in 12.1, consistent with Publication 2, 8.2 and position 38. |
| 5 | Applied with change | Settled fact in the brief: `keysStoredIn` accepts `none`, `out-of-band` and `product-managed` (`pqc-migration-extended#I8`), and Annex C is being corrected. The citation of question-register items R2-22 and R2-27 was replaced with the rule identifier and that note. |
| 6 | Applied | Chapter 9 now says only algorithm transition applies without change, and why readiness gap (Publication 2, 10.4) and edge posture (`connectsTo`) do not. Extension added to 12.4. |
| 7 | Applied | Chapter 3 paragraph rewritten: AES-256 at rest is not the weak point; the exposure is asymmetric key wrapping or transport, and links with classical key exchange (key import, external key service link, replication, backup export). |
| 8 | Applied with change | No new row added (that would add coverage). The existing "Key service interface" row now says that, under external custody, the customer runs one end of the link and can observe its TLS parameters. What crosses the link (plaintext key, wrapped key or ciphertext) is left for the next draft. |
| 9 | Gap: next draft | Asks for new attributes or values (client-side encryption, `keyOrigin`, SSE-C) and an Annex A rework. New scope for Release 2. |
| 10 | Applied | Chapter 3 sentence corrected to "store by store" within a tenant; 8.6 now says a tenant storage interface stands for a class of stores that share one custody model. |
| 11 | Applied | Correction to a proposed profile, per the brief. `service-key-custody` now extends Service Disclosure, with a restricted pair `service-key-custody-restricted`. Author must update the draft rules file in `drafts/saas-services/`. |
| 12 | Applied | Correction to a proposed profile. The tenant record now uses `keysStoredIn` (Publication 2, C.1 and position 43); `keysHeldBy` removed from 8.6 and Annex B. The HSM and key management document still uses `keysHeldBy` (chapter 1 and its positions table): it must be changed to match. Noted in 12.3. |
| 13 | Gap: next draft | P3 is a Release 1 rule (`service-disclosure#P3`). Adding a stated absence such as `no-provider-document` would change Release 1, which the brief forbids. For the author to propose for Release 2. |
| 14 | Applied with change | One sentence added in chapter 1: managed security services take their record structure from this document and their domain profiles from the HSM, PKI and identity documents. |
| 15 | Applied with change | 8.6 now states plainly that Release 1 does not define the join from a tenant interface to a service-record interface (C.1 `correspondsTo`), and that Deployment Disclosure's `terminatedBy` MUST and `configuration-source` pointer (`deployment-disclosure#R1`) may be out of reach for a customer author. No fix chosen. Join listed in 12.3. |
| 16 | Applied with change | 10.2 now says that the change core does not include `correspondsTo` and Publication 2, 5.6 lets only implementation facts follow a join, so the "Conforms" verdict depends on the Publication 2 editors' answer. Listed in 12.3. The verdict table was not changed, because the reviewer could not re-run it. |
| 17 | Applied with change | The misleading statement in 10.1 was corrected: realm keys are token-signing and token-encryption keys, and user credentials sit in the database tables. The remodelling the report proposes (database as the store, realm keys as `intrinsicData`) would change the Release 1 example records and Publication 3, Annex D, so it was not applied; for the author. |
| 18 | Applied | Correction to a proposed profile. I3 now places `moduleValidationScheme` on the key service's interface named by I1, in line with the C.1 definition and Publication 2, 6.8. |
| 19 | Gap: next draft | A design improvement to a draft profile (declare each backup and replica as its own store), not a factual error. It would also change the 10.2 verdict table. For the author. |
| 20 | Applied with change | The Exit row now describes a final tenant record and a context pointer to deletion or key-destruction evidence (crypto-shredding). Adding the EU Data Act to chapter 11 would be new coverage, so it was not added (gap). |
| 21 | Applied | Confirmed. NIS2 row split into provider and customer rows; provider row cites Implementing Regulation (EU) 2024/2690, Annex section 9 (cryptography). |
| 22 | Applied | Confirmed. DORA row rewritten: register templates in Implementing Regulation (EU) 2024/2956; cryptography in Delegated Regulation (EU) 2024/1774, Articles 6 and 7, with Article 6(4). |
| 23 | Gap: next draft | Asks for register entries and a worked evidence question (Publication 3, 16.4). New content. |
| 24 | Applied with change | Chapter 9 now says that the financial services document proposes the same policy and the two should be written once (confirmed in `domain-financial-services.md`, 10.3). No owner named: for the author. |
| 25 | Applied | Chapter 5 now says that the algorithm facts may not be withheld, while the implementing library may be withheld in the public variant (baseline I9, Publication 2, 6.6). |
| 26 | Applied | Row now cites `service-disclosure-restricted#P1` (Publication 3, Annex D: "the restricted variant's P1"). Author should confirm the tag in the rules file. |
| 27 | Applied | Tenancy row moved to 12.1, citing Publication 3, 13.2 and position 21; the R2-25 citation removed. |
| 28 | Applied | "Ratified" changed to "puts forward for ratification" in the Purpose, and the 12.1 column heading is now "Put forward in". Publications 1 to 3 are Working Draft 0.1 (13 and 16 November 2026); comments close four weeks after circulation, and the date of closure could not be confirmed. |
| 29 | Applied with change | Confirmed. FedRAMP row now describes active CMVP validation, update streams, and the Moderate allowance; it notes that FIPS 140-2 certificates moved to the historical list in September 2026. Adding `moduleValidationRef` to the depth was not applied: it is a design change to a draft profile, for the author. |
| 30 | Gap: next draft | The EUCS row is correct. The proposed sentence on the revised Cybersecurity Act and national schemes (C5, SecNumCloud) is new content; the reviewer did not verify the schemes either. |
| 31 | Applied with change | Confirmed. The CSA paper (30 July 2024) is now cited in chapter 11. The statement that the mapping targets CCM v4.1 was not added, because the paper's control list against v4.1 was not checked. |
| 32 | Applied | Both storage rows in chapter 5 now say what a customer can observe under customer-managed or external keys. |
| 33 | Applied | 8.2 now says "every communication interface", observable on customer-facing interfaces (baseline I1 to I6 are not required on storage). |
| 34 | Applied | Rules reordered I1, I2, I3. I14 scope now "each customer-facing interface", matching Publication 2, 8.2. |
| 35 | Gap: next draft | Changing `storageRegion` (a Release 1 attribute) or adding a country value is a design change, not a factual error. |
| 36 | Applied | Chapter 9 now refers to the key wrapping of each store (baseline I10) and the links that carry its keys. |
| 37 | Applied | 12.3 now lists the open questions. Base of the key-custody depth is not listed, because finding 11 was applied; `keysHeldBy` versus `keysStoredIn` is listed as the alignment with the HSM document. |
| 38 | Applied | "All four kinds are in scope." |
| 39 | Applied | Backslashes removed. |
| 40 | Applied | "the version pinned by Release 1" added. No later version number is stated, so it did not need confirming. |
| 41 | Applied | Self-reference replaced. |

## For the author to check

- The draft rules files in `drafts/saas-services/` and `tools/build_service_examples.py` were not available. Findings 11, 12 and 18 change the text of three draft profiles (`service-key-custody` base and restricted pair; `tenant-disclosure` I2 now `keysStoredIn`; `service-key-custody` I3 placement). The rules files and the 10.2 verdicts must be updated to match.
- The HSM and key management document must change `keysHeldBy` to `keysStoredIn`, or the two documents must agree otherwise (finding 12).
- Whether backups and replicas count as stores of customer data under `service-disclosure#P2` (finding 1), and the tag `service-disclosure-restricted#P1` (finding 26).
- Whether Release 1 comments have closed, so that "puts forward" can become "ratified" (finding 28).

## Sources used to confirm facts

- EUR-Lex, Commission Implementing Regulation (EU) 2024/2690 (title names cloud computing service providers): https://eur-lex.europa.eu/eli/reg_impl/2024/2690/oj/eng
- Text of Implementing Regulation (EU) 2024/2690, Article 1 and Annex section 9 "Cryptography" (copy hosted at UCL): https://homepages.ucl.ac.uk/~ucqnmve/laws/cirnis.html
- EUR-Lex, Commission Implementing Regulation (EU) 2024/2956 (register of information templates, DORA Article 28(3)): https://eur-lex.europa.eu/eli/reg_impl/2024/2956/oj/eng
- Advisera, Delegated Regulation (EU) 2024/1774, Article 6 "Encryption and cryptographic controls" and Article 7 "Cryptographic key management": https://advisera.com/cdr-2024-1774/encryption-and-cryptographic-controls/
- FedRAMP, Using cryptographic modules (20x): https://www.fedramp.gov/docs/20x/using-cryptographic-modules/
- NIST CSRC, FIPS 140-3 Transition Effort (FIPS 140-2 certificates to historical list, 21 or 22 September 2026): https://csrc.nist.gov/Projects/FIPS-140-3-Transition-Effort
- Cloud Security Alliance, "Quantum-Safe Security Governance with the Cloud Controls Matrix", 30 July 2024: https://cloudsecurityalliance.org/artifacts/quantum-safe-security-governance-with-the-cloud-controls-matrix
- Release 1: Publication 2, 5.6, 6.2, 6.6, 6.8, 8.2, 10.4, 11.3, 12.4, positions 38 to 47, Annex A, Annex C; Publication 3, Step 2 (13.2), positions 21 and 27, 16.4, Annex D.
- `domain-financial-services.md`, 10.3, and `domain-hsm-and-key-management.md`, chapter 1 and positions table.
