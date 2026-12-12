# Fix log: Financial services (Working Draft 0.1)

Date: 12 December 2026
Document: `publications/src/domain-financial-services.md` (Working Draft 0.1 of 26 November 2026)
Corrected document: `outputs/fixed/domain-financial-services.md`
Technical report: `outputs/reviews/financial-services-technical.md`
Brief: `outputs/reviews/fixer-brief.md`

## Summary

| Decision | Count | Findings |
|---|---|---|
| Applied | 12 | 3, 4, 5, 7, 13, 16, 17, 18, 19, 22, 25, 31 |
| Applied with change | 11 | 1, 8, 10, 12, 14, 20, 21, 23, 26, 28, 29 |
| Not confirmed | 0 | |
| Deferred: methodology decision | 2 | 2, 6 |
| Gap: next draft | 7 | 9, 11, 15, 24, 27, 30, 32 |
| Rejected | 0 | |
| **Total** | **32** | |

Brief items 3 and 4: the document cites no ratified register items R2-30 to R2-34, so no mapping was needed. The one statement that protocol names "will be checked against the CycloneDX cryptography registry" (chapter 5, and 13.4 item 6) was replaced with the Publication 2, Annex C.2 rule (see finding 28). None of the settled facts in the brief (Department of War strategy, CNSA 2.0 FAQ, root term limits, UN R155/R156, `keysStoredIn` literals, RFC 9964) appear in this document. The text on `out-of-band` agrees with them.

## Decisions by finding

| # | Decision | Reason |
|---|---|---|
| 1 | Applied with change | Confirmed on the AWS user guide page on multi-Region replication and the AWS Security Blog post of 16 September 2025. The report wrote "exportable symmetric keys". The AWS page says that exportable symmetric *and* asymmetric keys can be replicated, and that the replicas are read-only, so the row says "exportable keys". **Author:** `build.py` and the example JSON are not in the package, so `storageRegion` has not been updated and the record has not been rebuilt. Re-run it and cite the replication page. |
| 2 | Deferred: methodology decision | 9.1 now says correctly that Release 1 already defines `productCertificationScheme` (Publication 2, Annex C), that its vocabulary has no PCI value, and that a derived profile may not widen it. It says that how a PCI PTS HSM approval is recorded is a pending decision. 13.4 item 5 no longer says that the 9.1 needs are met. No vocabulary value or new attribute was proposed. The matching correction in the HSM document is outside this pass. |
| 3 | Applied | Annex A, key-block row. The wrapping algorithm goes in `keyWrapping` (defined on storage interfaces in Release 1). The format goes in the proposed `keyBlockFormats` / `keyBlockFormatsSupported` (from the HSM drafts, marked as not in Release 1). The row also notes that `keyStoreFormats` has no key-block value. |
| 4 | Applied | Chapter 3, 6.3 and Annex A now use `keysStoredIn` for the link from an interface to its store, and `protectedBy` (proposed in HSM Key Hierarchy, not in Release 1) for the link from store to store. 6.3 says that the analysis needs the HSM Key Hierarchy depth. |
| 5 | Applied | 9.1 now says "at Working Draft 0.1". This was checked against the header of the HSM document. |
| 6 | Deferred: methodology decision | The wrong claim "The two migrations use the same attributes" now applies to public-key algorithms only. A new paragraph in 6.2 states the gap: there is no `encryptionSupported`, no MAC attribute (I5 is a signature algorithm) and no PIN block format attribute, and a decision is pending. No attribute names were proposed. The 13.2 row is qualified to match. |
| 7 | Applied | Chapter 3 now uses the proposed wording on PIN lifetime. The EMVCo statement is limited to chip authentication, and the final "data … does not need to stay secret" clause has been removed. |
| 8 | Applied with change | Rows added for offline enciphered PIN (RSA, confidentiality) and for the EMV contactless kernel, Book C-8 (published 5 October 2022: ECC authentication and secure channel). The EMVCo announcement confirms the C-8 facts. The EMVCo SB 243 page confirms that SB 243 (October 2021) covers contact chip and is *to be* incorporated in Contact Specification v4.4. I could not confirm that v4.4 has been published with SB 243 in it, so the row says "to be incorporated" rather than citing "Book 2 v4.4 (which includes SB 243)". Chapter 3 now mentions both confidentiality uses in one sentence. |
| 9 | Gap: next draft | The report asks for a new paragraph on the PCI PIN key-strength rule and the RSA-2048 limit. This is new content: no existing statement is wrong without it. **Author:** the reviewer calls this the strongest argument for the document. Consider it for the next draft. |
| 10 | Applied with change | (a) The schedule is renamed "classical-strength schedule" in 6.2, 10.1, 13.3 and 13.4. (b) 10.1 now restricts a `reference` version to dates the working group can check against source text, and keeps member-only scheme dates in an illustrative or member-only layer (Publication 2, 10.2, position 45). (c) 6.2 states the position 48 consequence and that records must name the Triple DES keying option. No algorithm literals were invented. (d) The EMV CA key-length row was not added, because it is new content (gap). |
| 11 | Gap: next draft | New coverage rows (PCI DSS 3.6.1.1, PCI PIN v3.1). No existing statement is wrong without them. |
| 12 | Applied with change | The Article 6(2) row is corrected: the question now includes data in use and traffic with external parties, the verdict is Partial, and the gaps are named (data in use, data classification). The Article 6(2) and 6(3) text was checked on a mirror of the Official Journal text, because EUR-Lex returned only metadata. The new Article 6(3) Judgement row was not added, because it is new coverage (gap). |
| 13 | Applied | Chapter 4, 9.3 and 10.2. `verifierPopulation` goes on the CA's signing interfaces in the scheme record. `trustDomain` and `trustAnchorRef` go on the participants' accepting interfaces. Both are SHOULD, for `entity-authentication` and `non-repudiation` only (Publication 2, 7.4, position 8). |
| 14 | Applied with change | Confirmed from EMVCo's own knowledge-hub page: the second position statement was published on 24 August 2026; the outlook is "at least 2040"; harvest-now-decrypt-later does not apply to chip authentication; and EMVCo is considering mitigations for offline transactions. 6.1 is updated from that summary. The resource page for the statement held no readable text or PDF, so 6.1 says that the full text has not yet been read, and the paper is removed from the chapter 12 list. **Author:** read the statement and remove the remaining hedge. |
| 15 | Gap: next draft | It asks for new systems in the scope (personalisation, tokenisation, P2PE, MPoC, SWIFT PKI, ISO 20022 signatures). |
| 16 | Applied | Chapter 3 and Annex A now use `keyStoreLocation` for stores and `executionEnvironment` for where operations run (Publication 2, Annex C). |
| 17 | Applied | R2-27, R2-22 and R2-23 in chapter 3 are replaced by Publication 2, positions 43 and 42. The same correction was made for R2-23 in 9.1, which the report did not list. |
| 18 | Applied | 13.1 now cites Publication 2, position 18, and positions 3 and 28. |
| 19 | Applied | 9.2 now names `keyReplaceable` (change core, inherited by IoT Device Estate) raised to MUST for cards and terminals. |
| 20 | Applied with change | The PCI SSC FAQ on PTS POI expiry confirms that the payment brands decide whether a device may be bought and used after its approval expires. I could not confirm the report's further claim that expiry "mainly stops new deployments", so the new text states only what the FAQ says. |
| 21 | Applied with change | Added a sentence on manual exchange of zone master keys as key components under dual control and split knowledge, which is not quantum-exposed. I left out the report's "recorded as `out-of-band`", because in Release 1 `out-of-band` is a `keysStoredIn` value for a key store with no record (position 43), not a method of key exchange. **Author:** decide how a manual exchange is recorded, if at all. |
| 22 | Applied | "PCI HSM" is replaced by "PCI PTS HSM" in chapters 3, 8, 9.1 and 12. |
| 23 | Applied with change | Added: three-key TDEA disallowed after 2023, two-key TDEA after 2015, SP 800-131A Rev. 3 still an initial public draft (21 October 2024), and the IR 8547 statement that 112-bit symmetric standards will be disallowed in 2030. All four were confirmed. I could not confirm the PCI PIN rule on "keys of at least double length" in the primary text, so the sentence says only that Triple DES is still permitted for PIN processing under PCI PIN, subject to the restrictions that follow it. |
| 24 | Gap: next draft | It adds version and bulletin citations. The draft's dates are correct according to the report, so nothing is wrong without them. |
| 25 | Applied | Purpose now says that DORA asks for a register of certificates and certificate-storing devices. |
| 26 | Applied with change | (b) The bullet is reworded: the migration work lies mainly in key exchange, and the customer enables hybrid TLS in its SDK. (a) was not applied. Filling I5 from the SigV4 documentation means rebuilding the record and changing the verdict counts (52, 21, "Five"), and `build.py` is not in the package. **Author:** decide whether to use the SigV4 page and re-run. |
| 27 | Gap: next draft | It adds cards and the CRA Annex IV note. The present sentence is incomplete but not wrong. |
| 28 | Applied with change | Under brief item 4, the registry sentence in chapter 5 and 13.4 item 6 now follows Publication 2, Annex C.2: none of the names is on the list, a record states `other` with a pointer to the specification, the names can be proposed for the list, and the registry covers algorithms and curves only. The report's suggestion to drop `x9.143-keyblock`, `iso8583` and `iso20022` as protocol names is framed as "consider" and changes the draft's proposal, so it is left to the author. |
| 29 | Applied with change | The PIN block row now reads: formats 0, 1 and 3 with Triple DES online, and format 2 for offline PIN to the card. The ISO question is resolved: ISO 20038 is "Key wrap using AES" (the 2017 edition, and ISO 20038:2026, published August 2026, which replaces it), and its abstract names AES only. The key-block row now says Triple DES or AES in X9.143, and AES only in ISO 20038. |
| 30 | Gap: next draft | It adds the G7 indicative dates and the inventory step. The present sentence is correct (non-binding roadmap, January 2026). |
| 31 | Applied | "Key-transport interface" is replaced by `interconnect` in Annex A (remote key loading, key-encryption key and key-block rows). |
| 32 | Gap: next draft | It asks for a note on the next PCI DSS revision. "PCI DSS 4.0.1" is current, so nothing is wrong. |

## For the author to check

1. Finding 1: re-run `build.py` with the multi-Region replication fact and check `storageRegion`.
2. Finding 14: read EMVCo's second position statement of 24 August 2026 and remove the hedge in 6.1.
3. Finding 26(a): decide whether I5 for the two API interfaces should come from the SigV4 documentation. If it does, the verdict counts in 11.1 change.
4. Findings 2 and 6: the pending methodology decisions (how a PCI PTS HSM approval is recorded; attributes for symmetric capability, MACs and PIN block formats). Finding 2 also needs the same correction in the HSM document.
5. Finding 21: how, if at all, a manual exchange of key components is recorded.
6. Finding 9: strongly recommended for the next draft.
7. The new text names `keyBlockFormats`, `keyBlockFormatsSupported` and `protectedBy` as proposals of the HSM drafts. Keep these names aligned with the HSM document.

## Sources used to confirm facts

- AWS Payment Cryptography User Guide, "Replicating AWS Payment Cryptography keys" (docs.aws.amazon.com/payment-cryptography/latest/userguide/keys-multi-region-replication.html)
- AWS Security Blog, "Multi-Region keys: a new approach to key replication in AWS Payment Cryptography", 16 September 2025 (aws.amazon.com/blogs/security/multi-region-keys-a-new-approach-to-key-replication-in-aws-payment-cryptography)
- EMVCo knowledge hub, "Quantum Computing and EMV Chip: What's the Threat?" (emvco.com/knowledge-hub/quantum-computing-and-emv-chip-whats-the-threat/), updated for the second position statement of 24 August 2026
- EMVCo resource page, "Security Position Statement: Update on Quantum Computing and EMV Chip Cryptography" (no readable text was available)
- PostQuantum.com, commentary on the EMVCo paper (a secondary and critical source, used only to confirm the date. Its content was not used in the document.)
- EMVCo news, "EMVCo Publishes EMV Contactless Kernel Specification" (5 October 2022)
- EMVCo knowledge hub, "EMV Chip Specifications to Support Elliptic Curve Cryptography" (SB 243, 28 October 2021)
- PCI SSC FAQ, "What are the expiry dates for PTS POI device approvals?"
- Commission Delegated Regulation (EU) 2024/1774, Article 6, read through the SpringLex mirror of the Official Journal text (EUR-Lex returned only metadata)
- NIST IR 8547 (final, 2026), nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf
- NIST CSRC, SP 800-131A Rev. 3 initial public draft page (21 October 2024)
- PCI SSC blog, "PCI SSC Cryptography Expert on Triple DEA" (9 November 2017): the 2015 NIST withdrawal of two-key TDEA, and the longer phase-out for PIN
- ISO, ISO 20038:2026 catalogue page (iso.org/standard/86699.html), and the ISO 20038:2017 title
- Release 1: Publication 2 (Annex C.1 and C.2, 7.4, 10.2, positions 3, 8, 18, 28, 42, 43, 45, 48) and the header of the HSMs and key management domain document
