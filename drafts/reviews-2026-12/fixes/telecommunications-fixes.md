# Fix log: CBOM Profiles — Application domain: Telecommunications

Document: `publications/src/domain-telecommunications.md` (Working Draft 0.1, 16 November 2026)
Corrected document: `outputs/fixed/domain-telecommunications.md`
Technical report: `outputs/reviews/telecommunications-technical.md` (40 findings: 6 errors, 12 major, 22 minor)
Brief: `outputs/reviews/fixer-brief.md`
Date of this pass: 12 December 2026

## Summary

| Decision | Count | Findings |
|---|---|---|
| Applied | 19 | T-01, T-02, T-03, T-06, T-15, T-16, T-17, T-19, T-20, T-21, T-22, T-23, T-24, T-25, T-26, T-29, T-34, T-36, T-39 |
| Applied with change | 15 | T-04, T-05, T-07, T-08, T-09, T-13, T-14, T-18, T-27, T-28, T-30, T-33, T-37, T-38, T-40 |
| Not confirmed | 0 | |
| Deferred: methodology decision | 0 | No finding depends on one of the pending decisions listed in the brief |
| Gap: next draft | 6 | T-10, T-11, T-12, T-31, T-32, T-35 |
| Rejected | 0 | |

Brief items 3 and 4: the document cites no ratified question-register item (R2-30 to R2-34); its only citation, R2-24 in Decision 4, is not in the brief's mapping and is left as it is. The document never said a protocol name would be "checked against the CycloneDX cryptography registry". The Chapter 5 paragraph rewritten under T-27 now states the Release 1 rule: protocols come from the list in Publication 2, Annex C.2, and a protocol not on it is recorded as `other` with a pointer to its specification.

None of the settled facts in the brief appears in the document, apart from RFC 9964 (ML-DSA for JOSE and COSE, May 2026), which is used under T-02.

## Findings

| ID | Severity | Decision | Reason and what changed |
|---|---|---|---|
| T-01 | error | Applied | Chapter 5, service-based interface row: the specification column now cites TS 33.501 clause 13.1, TS 33.210 clause 6.2 and TS 33.310. The row now says that TLS 1.2 and 1.3 are both mandatory to support, that the TLS 1.2 phase-out is only a TR 33.703 conclusion, and that NDS/IP or physical protection may replace TLS inside the PLMN. It also says that a deployment record states which of the two the operator uses. The report's sources (TS 33.210 V19.3.0 and V20.0.0) are primary. |
| T-02 | error | Applied | Chapter 5: tokens are protected with JWS by a signature or a MAC (TS 33.501 13.4.1). Annex A, service-based interface row: a note that the token's post-quantum status depends on which is used, with ML-DSA for JOSE (RFC 9964) for signatures. RFC 9964 is a settled fact in the brief. |
| T-03 | error | Applied | Chapter 5 air interface row: lists the full 256-bit sets in TS 35.240 to 35.248. It now says they are not yet in the algorithm annex of TS 33.501 V20.3.0, and the wrong claim "specified for Release 20" is gone. **Author:** ask a 3GPP SA3 delegate which release of TS 33.501 adopts them. |
| T-04 | error | Applied with change | Chapter 5 O-RAN row: lists M-plane, O1, A1, E2 and CUS-plane protection, and says that MACsec on the CUS-plane is optional. I kept one row instead of splitting it, to keep the table's structure. A1 (mutual TLS) and O1 (mutual TLS) were confirmed against the O-RAN ALLIANCE security update 2026. The row cites ETSI TS 104 107 V9.0.0 (O-RAN Security Protocols Specification), the report's source, in place of individual WG11 specification numbers. Annex A: management-plane and E2 rows corrected. The E2 item in 12.3 is marked resolved. |
| T-05 | error | Applied with change | 8.4: the date "19 November 2026" is removed. The text now cites "Publication 2, position 41", which is in Publication 2 WD 0.1 of 15 November 2026. The header date is changed to 12 December 2026, and "as of November 2026" is changed to "as of December 2026" in the Purpose section and in Annex A, because the corrected facts are as of this pass. **Author:** the version number is unchanged (Working Draft 0.1). Decide whether this revision needs a new version. |
| T-06 | error | Applied | Chapter 9: "without change" now applies to algorithm transition only. The text states that the readiness gap reads product, configured and observed records matched by `correspondsTo` (Publication 2, 10.4), and not system records. Applying it to a service needs deployment records or a change to the policy, which the document will propose to the question register. |
| T-07 | major | Applied with change | 10.1 and the Annex A N32-c row are rewritten as the report proposes: TS 33.210 neither names nor excludes a post-quantum group, and TR 33.703 V20.1.0 lists RFC 9954 and two drafts for consideration. The unsupported claim "Release 20 work will profile it" is removed. On which `blockedBy` value applies: the SEPP record states none, because it is not written for the change core, and `standard` would be wrong. **Author:** the `blockedBy` vocabulary (Publication 2, C.2: provider, product, hardware, standard, certification) has no value for a peer or the operator's configuration. Consider whether that needs a question-register item. |
| T-08 | major | Applied with change | The report offered two options. I chose (a), because it keeps "extending Procurement" as drafted: the profile stays inventory-only and requires `referencePoint` and `governingSpecification`, and the roadmap is asked for in a second document against PQC Migration or the change core. The C12 reason is stated. **Author:** confirm (a), or switch to (b), extending the change core. |
| T-09 | major | Applied with change | The paper is now named the same way everywhere: "the telecom paper, *CBOM for Telecommunications* v1.0". "GSMA" is removed from Chapter 1, 10.1 and 12.2, because GSMA's adoption could not be confirmed (the report could not find the paper among GSMA's published documents). **Author:** add the paper's actual author or owner, status and date. |
| T-10 | major | Gap: next draft | The missing 4G, NSA, Diameter, GTP, SS7, IMS, ePDG, N3IWF and lawful interception coverage is new material. Chapter 1 now has a short statement of what this draft covers, with these areas listed as open work, so that "covers public mobile networks" no longer overstates the scope. |
| T-11 | major | Gap: next draft | New section on the harvest-now-decrypt-later key chain over N32 and the service-based interfaces. No existing statement is wrong without it. |
| T-12 | major | Gap: next draft | An authentication status column and operator and eSIM PKI rows are new material. |
| T-13 | major | Applied with change | Part (e): the Annex A remote SIM provisioning row now describes the GSMA PQTN impact analysis across GSMA specifications (the report's source, GSMA, 6 July 2026). Decision 4 now says that the subject of the IoT Device Estate record is the UICC or eUICC model, and that the operator's profile is described separately; this corrects the document's own proposal. Parts (a) to (d) (SGP.02, SGP.42, personalisation key transport, the SUCI key on the USIM) are a gap for the next draft. |
| T-14 | major | Applied with change | 8.2 rules I2 and I3 and Annex B now use `boundary`, as Publication 3, 13.2 asks, and a sentence gives the reason. The values `intra-operator` and `inter-operator` are unchanged: the report only asks the author to *consider* a wider set (`intra-plmn`, `inter-plmn`, `plmn-to-intermediary`, `plmn-to-npn`). **Author:** decide on the value set, because the IPX hop in 10.1 does not fit the two values well. The rules file in `drafts/telecom-service-assurance/` must be updated to match. It was not in the review material. |
| T-15 | major | Applied | 8.1: `governingSpecification` is now a list. Each entry gives the specification, the clause and the version or release, with the N32 example. **Author:** update the rules file in `drafts/telecom-network-function/` to match. |
| T-16 | major | Applied | Chapter 4 now says that Release 1 has no platform record and names the record type for each case. Annex B and Annex C changed to match. Decision 3 and 12.2 do not use the term "platform record", so they are unchanged. |
| T-17 | major | Applied | The Chapter 11 NIS2 row now gives the roadmap date (23 June 2025), its addressees (Member States), and the milestones for the end of 2026 and the end of 2030. The report's source is the European Commission's page. |
| T-18 | major | Applied with change | Chapter 9, edge posture: the policy needs the partner's deployment record, pointed to by `connectsTo`. Such a record is sensitive and would be exchanged under the roaming agreement as a restricted variant. Without it, `connectsTo` is `peer-not-recorded` (Publication 2, C.1). The exchange channel the report proposes is a design proposal, so the text says it is open work. |
| T-19 | minor | Applied | 10.2: blocked in the server role. The client side with OpenSSL 3.5 would offer X25519MLKEM768, and the text says the record should state the two roles separately. The report verified this against the Open5GS v2.8.0 source. |
| T-20 | minor | Applied | The verdict tables in 10.1 and 10.2 cite rules in the form `tag#id` (Publication 2, 6.9). |
| T-21 | minor | Applied | 8.4: `none` is added to the `terminatedBy` values (Publication 2, C.2). |
| T-22 | minor | Applied | 8.2 Check column: the labels `inSubjectList` and `refersToLocal` are replaced by plain descriptions, matching Publication 2, 6.2. |
| T-23 | minor | Applied | 12.1: every row cites a publication and a row. The first row is reworded to match Publication 2, row 26. The restricted-variant row cites Publication 2, row 23; the report did not name a row for it, and row 23 is the closest ratified position. |
| T-24 | minor | Applied | The count in the Chapter 8 introduction is corrected: two drafted, one proposed, and two more proposed in Chapter 6, with 8.4 described as a Release 1 rule. Chapter 2 now says four kinds of record and adds the service record. |
| T-25 | minor | Applied | Annex C: "the baseline (I9, R2, R3)". Chapter 6: the deployed estate uses Deployment Disclosure, and change impact compares two product records against the baseline. |
| T-26 | minor | Applied | 8.1: "a change-planning profile that extends the change core", in place of "a planning depth". |
| T-27 | minor | Applied with change | The Chapter 5 paragraph now says that a derived profile may not add protocol values (Publication 2, 7.3). Protocols not on the C.2 list are recorded as `other` with a pointer to the specification, and are proposed for the list through the question register (brief item 4). SGP.22 interface names are moved to `referencePoint`, and NETCONF is added. How a record states 5G AKA and EAP-AKA' is not decided in Release 1, so the text says it is open work instead of choosing one of the report's two options. |
| T-28 | minor | Applied with change | 8.1 vocabulary: adds `n1`, `uu`, `n26`, `f1`, `e1` and `xn`, replaces `nds-ip` with the reference points NDS/IP protects, and allows an SBI service name as a qualifier. The 4G interfaces are left to the scope extension in T-10. **Author:** update the draft rules file to match. |
| T-29 | minor | Applied | 10.3: RSA 2048 is attributed to Istio's built-in CA, as an example. |
| T-30 | minor | Applied with change | Chapter 11 GSMA row: exact titles, versions and dates of PQ.03 v2.0 and PQ.05 v1.0 (both confirmed by the report against the GSMA PDFs). Adding PQ.06, PQ.04 and PQ.07, and a row for ETSI TC CYBER, is new coverage and a gap for the next draft. The report did not give primary sources for PQ.04, PQ.06 or PQ.07. |
| T-31 | minor | Gap: next draft | Naming national instruments and adding CRA dates is missing information, not a factual error. The report has not checked the national instruments. |
| T-32 | minor | Gap: next draft | Naming SCP80, SCP81, TS 31.115 and TS 31.116, and the expected key lengths, is missing information. The existing text ("Symmetric keys on the card"; "key length to confirm") is not wrong. The report's claims about TS 102 225 come from the reviewer's own knowledge and were not confirmed in this pass, so they are not applied. |
| T-33 | minor | Applied with change | Chapter 5 now cites ETSI GS NFV-SOL 004, clause 5 (package signing), V4.4.1, March 2023. I confirmed this against the ETSI PDF; V4.4.1 is the latest version I could confirm. The 3GPP SCAS software-integrity point was not confirmed and is not added. **Author:** check whether ETSI has published a later version. |
| T-34 | minor | Applied | Annex A SUCI row reworded as proposed: "at least one" of each kind, algorithms not selected, null scheme allowed. |
| T-35 | minor | Gap: next draft | Adding the SEPP-to-IPX transport hop changes the worked example and its records in `drafts/`, which this pass cannot change. |
| T-36 | minor | Applied | Annex A transport row: the full IKEv2 list from TR 33.703 clause 8.1.1, with a note that the ML-KEM document is still an Internet-Draft. |
| T-37 | minor | Applied with change | Annex A E2 row: "O-RAN WG11 has post-quantum work items; no O-RAN specification yet names a post-quantum option". "(6G)" from the report's wording is left out, because the O-RAN source I fetched lists PQC as a WG11 work item without tying it to 6G. |
| T-38 | minor | Applied with change | Chapter 6 regulatory row: no profile; the regulation register and coverage matrix (Publication 3, 16.4), which includes NIS2 with Implementing Regulation (EU) 2024/2690. The register (`regulation/`) was not in the review material, so the row does not name the profiles that the NIS2 entries cite. **Author:** add them. |
| T-39 | minor | Applied | Chapter 3 bullet rewritten as proposed. Chapter 1 now says that fixed and optical networks are out of scope for this version. |
| T-40 | minor | Applied with change | 10.2: one sentence saying that the configuration shipped with the source is a sample for lab use, and that the record describes a deployer's starting defaults. Without it, "by default" read as a statement about production. 12.3 already plans to share the record with the maintainers, so no change was needed there. |

## Sources used to confirm facts in this pass

- O-RAN ALLIANCE, "O-RAN ALLIANCE security update 2026" (blog), https://www.o-ran.org/blog/o-ran-alliance-security-update-2026. Used to confirm E2 IPsec, A1 and O1 mutual TLS, M-plane TLS or SSH with mandatory mutual authentication, optional MACsec on the CUS-plane, and PQC as a WG11 work item with no algorithms named (T-04, T-37).
- ETSI GS NFV-SOL 004 V4.4.1 (2023-03), *VNF Package and PNFD Archive specification*, clause 5, https://www.etsi.org/deliver/etsi_gs/NFV-SOL/001_099/004/04.04.01_60/gs_NFV-SOL004v040401p.pdf. Used for T-33.
- Release 1: Publication 2 WD 0.1 (6.1, 6.2, 6.9, 7.3, 8.3, 10.4, C.1, C.2, positions 23, 26, 37, 41); Publication 3 WD 0.1 (13.2, 16.1 to 16.4, positions 21, 27, 32); Publication 1 (2.4).
- I relied on the technical report's primary sources, as listed in its "Facts checked" table, for the findings it had already verified: 3GPP TR 33.703 V20.1.0, TS 33.210 V19.3.0 and V20.0.0, the TS 33.501 V20.3.0 table of contents, the 3GPP 35-series list, GSMA PQ.03 v2.0 and PQ.05 v1.0, the GSMA news item of 6 July 2026, the European Commission roadmap page, the Istio documentation, and the Open5GS v2.8.0 source.

## For the author to check

1. The owner, status and date of *CBOM for Telecommunications* v1.0 (T-09).
2. Which release of TS 33.501 adopts the 256-bit algorithms (T-03).
3. The procurement profile option: (a) was chosen (T-08).
4. The value set for `boundary`, and updating the draft rules files for `boundary`, `governingSpecification` and the `referencePoint` vocabulary (T-14, T-15, T-28). The `drafts/telecom-*` folders were not available.
5. Whether `blockedBy` needs a value for a peer or the operator's configuration (T-07).
6. The version number for this revision (T-05), whether NFV-SOL 004 has a version later than V4.4.1 (T-33), and which profiles the NIS2 register entries cite (T-38).
