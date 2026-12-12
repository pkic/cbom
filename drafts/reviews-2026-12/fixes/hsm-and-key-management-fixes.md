# Fix log: HSMs and key management (Working Draft 0.1)

Date: 12 December 2026
Document: `publications/src/domain-hsm-and-key-management.md`
Corrected document: `outputs/fixed/domain-hsm-and-key-management.md`
Technical report: `outputs/reviews/hsm-and-key-management-technical.md`
Brief: `outputs/reviews/fixer-brief.md`

## Summary

| Decision | Count | Findings |
|---|---|---|
| Applied | 11 | 2, 3, 4, 7, 12, 16, 17, 19, 24, 26, 28 |
| Applied with change | 5 | 13, 14, 18, 21, 25 |
| Not confirmed | 0 | (two sub-points not confirmed and not applied: XMSS^MT in PKCS #11 3.2, under 14; the MTK "M-of-N" recovery split, under 18) |
| Deferred: methodology decision | 1 | 1 |
| Gap: next draft | 12 | 5, 6, 8, 9, 10, 11, 15, 20, 22, 23, 27, 29 |
| Rejected | 0 | |

Brief item 3 (R2-nn citations): all three R2 citations (R2-33 once, R2-34 twice) replaced. Brief item 4 (CycloneDX registry for protocol names): the document makes no such statement; nothing to change. None of the settled facts in the brief (DoW strategy, CNSA 2.0 FAQ version, root term limits, UN R156, `keysStoredIn` literals, RFC 9964) appears in the document.

## Decisions by finding

| # | Decision | Reason |
|---|---|---|
| 1 | Deferred: methodology decision | Depends on the pending decision on recording PCI PTS HSM approval. The false claim that HSM Product adds `productCertificationScheme` is removed. 8.1 now says that Release 1 already defines the attribute (vocabulary `common-criteria`, `eucc`, `national-scheme`, `none`), that a derived profile can neither redefine it nor add a value, and that the decision is pending. The PCI rows in chapter 11, 12.2 and 12.3 item 3 are aligned. Neither of the report's two routes was chosen. The financial services draft (9.1) has the same error and is out of scope here. |
| 2 | Applied | R2-33 replaced by "Publication 2, position 49, and baseline rule P3". R2-34 replaced by "Publication 2, position 50, and 6.6" in 10.2, and by "Publication 2, position 50" in 12.3 item 2. Mapping as given in the brief. P3 checked in Publication 2, 6.2. |
| 3 | Applied | CSBR row rewritten as proposed. The section reference now reads "version 3.11.0, sections 6.2.7.3 and 6.2.7.4". Confirmed against CSBR 3.11.0 (16 June 2026): there is no "or equivalent" in the post-June-2023 text; three options (a module certified to FIPS 140-2 Level 2 or CC EAL 4+, a cloud-based key solution, a signing service at FIPS 140-2 Level 3 or CC EAL 4+); FIPS 140-3 named only for CA keys (6.2.7.1). Note added that subscriber keys do not yet have FIPS 140-3. |
| 4 | Applied | HSM Product (8.1) now requires `keyBlockFormats` with `keyBlockFormatsSupported`, citing Publication 2, 7.1. 8.2 now points to HSM Product for `keyBlockFormats`, so HSM Key Hierarchy no longer introduces it. |
| 5 | Gap: next draft | Asks for a new annex of attribute definitions and a respelling of the values in C.1 style. That is new content, and the respelling interacts with finding 11. |
| 6 | Gap: next draft | A design choice between reusing `keysStoredIn` and defining `protectedBy` precisely, and over the root vocabulary. This is not a factual error, and it is not on the brief's pending list. Left for the author. |
| 7 | Applied | A correction to the drafted profile (allowed by the brief). 8.1 now adds HSM Product rules for `updateVerificationAlgorithm` on the firmware load interface and for `verifierReplaceable`, reusing the Release 1 names and meanings and citing position 46. The 10.2 table maps the firmware load test to `updateVerificationAlgorithm`. Release 1 is unchanged: adding a rule on a catalogued attribute is permitted by 6.8. |
| 8 | Gap: next draft | Adds a key attestation interface row and use-case text, which is new coverage. Note for the author: CSBR 6.2.7.4.2 lists "counter-signed requests backed by key attestation" as a verification method. |
| 9 | Gap: next draft | Adds a Common Criteria / EN 419221-5 / EUCC row and an eIDAS work item, which is new coverage. 8.1 now mentions that `productCertificationScheme` holds `common-criteria` and `eucc` (under finding 1). EN 419221-5 not checked. |
| 10 | Gap: next draft | Adds a paragraph on where the post-quantum exposure lies, plus a BYOK interface row. The reviewer says the existing chapter 3 text is correct, so no wrong statement needs a one-sentence fix. |
| 11 | Gap: next draft | Asks for a vocabulary redesign (format plus protection algorithm or version, and merging TR-31 with X9.143). This is a design change, and the standards are paywalled and unchecked. |
| 12 | Applied | Chapter 3 now states the FIPS 140-2/140-3 Level 3 requirement, "even in encrypted form", the November 2024 announcement of the revision, and that no draft had been published by December 2026. Confirmed in SP 800-208 (section 1 and 8.1), the pqc-forum post of 8 November 2024, and the NIST HBS project page (last updated 2 October 2026, revision still in progress). |
| 13 | Applied with change | Chapter 3 facts applied: the CNSA 2.0 FAQ approves all SP 800-208 LMS/XMSS parameter sets, excludes HSS and XMSS^MT, and recommends LMS SHA-256/192. RFC 10033 is now described as Informational. Cited as "the CNSA 2.0 FAQ" without a version, as the brief requires. The redesign of the proposed signature-state attribute (tree type plus approach) is left as a gap for the next draft. |
| 14 | Applied with change | PKCS #11 row rewritten: 3.1 added HSS/LMS; 3.2 is an OASIS Standard since July 2026 (press release 15 July 2026) and adds ML-KEM, ML-DSA, SLH-DSA and XMSS, and new functions for encapsulation and decapsulation; "the interface version" added to the record column. **XMSS^MT not confirmed** (IETF 123 slides list XMSS only), so it is left out. Validation objects not added (unconfirmed in the specification, and new content). |
| 15 | Gap: next draft | A pinned CMVP snapshot and a status declaration for each policy are design changes to the proposed policies. Author to note that Publication 2, position 45 requires every policy to declare its status. The draft gives only the interpretation. |
| 16 | Applied | Chapter 4 row and 8.2 now say that HSM Key Hierarchy records the supported structure (product at `implemented`, Publication 2, 6.8), and that the hierarchy as loaded goes in HSM Deployment, citing the product record. |
| 17 | Applied | Decommissioning sentence replaced: decommissioning ends the deployment record series, and evidence of key destruction stays in the owner's procedures. |
| 18 | Applied with change | Added the vendor entity (Thales Trusted Cyber Technologies), both part numbers (872-500025-001, 875-500025-002), section numbers 2.1, 4.4 and 11.1.2 for the contradiction, the certificate caveat as a condition of validity, and an explanation of "PED". Confirmed on the CMVP certificate page and in security policy table 2. **The MTK recovery split as a store is not applied.** It is a change to the record in `drafts/hsm-luna-t7/`, and the "M-of-N" detail is not confirmed: security policy 7.7.1 describes two MTK splits, one held on the Secure Recovery PED key. |
| 19 | Applied | Kryoptic text now says the FIPS build links OpenSSL's FIPS module statically, and that the record cites the token's own certificate, if any, not the provider's. Confirmed in the Kryoptic README. |
| 20 | Gap: next draft | Adds an illustration of `blockedBy` `certification`. This is an improvement, not a correction. |
| 21 | Applied with change | The root is now described as depending on the seal (Shamir in software; auto-unseal through an HSM or KMS). External keys are treated as a separate feature and a second kind of store. The note that the PKCS #11 seal moved to an external plugin and the HSM distribution was discontinued is added. "Require" is replaced by the release notes' wording: the operator sets key exchange preferences so that listeners enforce post-quantum key exchange. The notes do not say a listener refuses a client, and the text does not claim this. |
| 22 | Gap: next draft | Choosing between adding telecom coverage and removing "telecom" from the Purpose is a scope decision for the author. |
| 23 | Gap: next draft | No KMIP version is stated, which is an omission, not a wrong version. Adding one is new content. Reviewer notes KMIP 3.0 was a Committee Specification Draft in May 2026 (not re-checked). |
| 24 | Applied | Chapter 1 now says the tenant's record names the key service with `keysHeldBy` when custody is external (SaaS document, 8.6). The 12.2 row is aligned. Checked in `domain-saas-and-cloud-services.md`, 8.6. |
| 25 | Applied with change | Written as "The CMVP allows agencies to keep using modules validated only under FIPS 140-2, but in existing systems only." This follows the CMVP's own wording ("existing systems only") rather than the report's "not procured for new ones". Note: the CMVP timeline table reads differently, but the Historical-list text is clear. |
| 26 | Applied | 12.1 now cites Publication 2, position 18, position 3, and 8.5 (key material exclusion, not a numbered position). Checked against the Publication 2 positions list and 8.5. |
| 27 | Gap: next draft | The direction of the Hierarchy order policy is a definition for the author, not a factual correction. |
| 28 | Applied | Annex A row now distinguishes a partition, slot or configured token in a multi-token HSM (deployment) from a stand-alone hardware token (product), consistent with chapter 1. |
| 29 | Gap: next draft | Adds an evidence link (DORA RTS Article 7(4)), not a correction. Not checked. |

## For the author to check

1. **Rules files not updated.** The text now says HSM Product requires `keyBlockFormats`, `updateVerificationAlgorithm` (firmware load interface) and `verifierReplaceable`, and no longer adds `productCertificationScheme`. `drafts/hsm-product/` and `drafts/hsm-luna-t7/` were not supplied and are unchanged. They must be brought into line, including rule identifiers and levels, and the claimed verdicts must be re-run. The 10.1 claim that the example payment HSM "conforms to both profiles" depends on this.
2. **Pending decision (finding 1):** how to record PCI PTS HSM approval. The financial services draft (9.1) carries the same error.
3. **Not confirmed, left unchanged in the text** (not review findings): Kryoptic "PKCS #11 3.2 by default" and "OpenSSL 3.5 or later". The README states neither.
4. **Position 45:** the three policies in chapter 9 declare an interpretation but no status (finding 15, deferred).

## Sources used to confirm facts

- CA/Browser Forum, Code Signing Baseline Requirements 3.11.0, sections 6.2.7.1, 6.2.7.3, 6.2.7.4.1, 6.2.7.4.2: https://cabforum.org/working-groups/code-signing/requirements/
- NIST CMVP project page (FIPS 140-2 Historical list, 21 September 2026): https://csrc.nist.gov/projects/cryptographic-module-validation-program
- NIST CMVP certificate #5450 (vendor, dates, caveat): https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5450
- Luna T7 FIPS 140-3 security policy (table 2, sections 2.1, 4.1, 4.4, 7.7.1): https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5450.pdf
- NIST SP 800-208, sections 1 and 8.1: https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-208.pdf
- NIST pqc-forum, 8 November 2024, planned revision of SP 800-208: https://groups.google.com/a/list.nist.gov/g/pqc-forum/c/t8SSD639Z0M
- NIST Stateful Hash-Based Signatures project page: https://csrc.nist.gov/projects/stateful-hash-based-signatures
- NSA, CNSA 2.0 FAQ (cited without version): https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0_FAQ_.PDF
- OASIS PKCS 11 TC, press release thread, 15 July 2026: https://groups.oasis-open.org/discussion/help-us-promote-the-oasis-pkcs-11-press-release-out-today?hlmlt=VT
- IETF 123 LAMPS slides on PKCS #11 v3.2: https://datatracker.ietf.org/meeting/123/materials/slides-123-lamps-falko-discussion-of-pkcs11-v32-proposal-00
- Kryoptic README: https://github.com/latchset/kryoptic
- OpenBao 2.7.0 release notes (23 September 2026): https://openbao.org/community/release-notes/2-7-0/
- OpenBao seal configuration: https://openbao.org/docs/configuration/seal/
- Release 1: Publication 2, 6.2, 6.6, 6.8, 7.1, 7.3, 8.2, 8.5, positions 3, 18, 31, 45, 46, 49, 50, Annex C.1 and C.2; `domain-saas-and-cloud-services.md`, 8.6.
