# Fix log: Operational technology domain document

Document: `publications/src/domain-operational-technology.md`, Working Draft 0.2 (17 November 2026)
Technical report: `reviews/operational-technology-technical.md`
Corrected document: `fixed/domain-operational-technology.md`
Date of fixing pass: 12 December 2026

## Decisions

| # | Decision | Reason |
|---|---|---|
| 1 | applied | lib60870 CHANGELOG at tag v2.4.1 lists TLS 1.3 with Mbed TLS 3.6 under 2.3.3. 12.1 now says "since v2.3.3". |
| 2 | applied | Mbed TLS 2.28 reached end of life in March 2025; 2.28.10 was its last release. 12.1 corrected. |
| 3 | applied | Confirmed in v1.6.2 source: `CONFIG_IEC61850_R_GOOSE` and `CONFIG_IEC61850_R_SMV` default to ON, and a new R-session starts with `R_SESSION_SEC_ALGO_NONE` and `R_SESSION_SIG_ALGO_NONE`. Table row rewritten and a paragraph on `defaultState` added in 10.2. The author must check what the record file actually states for `defaultState`. |
| 4 | applied | CycloneDX 1.7 schema has `service.trustZone` and `service.x-trust-boundary`. 11.5 corrected. |
| 5 | applied | Chapter 6 bullet split into NIS2 (essential and important entities, the asset owner) and CRA (manufacturers, the product supplier, from 11 September 2026). Note added that MZ Automation's CRA role is for the maintainer to state. Stewards' reporting starts 11 December 2027 (not stated in the text). |
| 6 | applied with change | The attribution is corrected: the suite is now described as mandatory according to the library's own source comment, which was copied from libIEC61850 and refers to the MMS profiles. Whether IEC 62351-3:2023 Table 1 still makes the suite mandatory is **not confirmed** (paywalled; the sample shows only the table of contents), and the text says so. The author must check Table 1. |
| 7 | applied with change | RFC 9838 (Standards Track, November 2025, obsoletes RFC 6407, compatible with RFC 9370 and RFC 8784), the ML-KEM for IKEv2 draft (-09, RFC Editor queue as of 12 December 2026) and RFC 9881 (October 2025) confirmed. Chapter 3, the 11.3 `int-gdoi` row and 11.4 now say that the IETF mechanisms exist and the blocker is IEC 62351-9 and product implementation. "Role tokens" is left as waiting for its standard, because the report gives no evidence that this has changed. |
| 8 | applied with change | Confirmed that the limit is checked per certificate (`crt->raw.len` in `tls_mbedtls.c`). 10.4 rewritten as the report proposes, with the size of an ML-DSA-87 certificate stated as an estimate to confirm in the build; the check was added to 14.3. |
| 9 | applied | Mbed TLS 3.6 LTS maintained until March 2027 and 4.1 LTS (March 2026) until March 2029, per `BRANCHES.md`; 3.6.8 tag exists. A finding was added to 10.4 and 12.1, and the question was added to 10.5 and 14.3. The record still names 3.6.0; the author must state the patch version actually used in the record. |
| 10 | deferred: methodology decision | Security levels per zone and conduit in `ot-system` is a pending decision. 8.3 now states the gap plainly (per-zone and per-conduit levels, no way to express level 0) and that the decision is pending. S5 and its attribute row are unchanged. |
| 11 | deferred: methodology decision | A literal for a protocol version that is not on the wire is a pending decision. 8.5 now states that `unknown` fails I2 in Interface Enumeration and the baseline, so passively observed Modbus/TCP, DNP3 and IEC 104 records conform to no profile, and that such records must be paired with a configured record until the decision is made. No position added to 14.2. |
| 12 | applied | "It does not see" for TLS 1.2 now names resumed sessions and renegotiation, and explains why `observedAt` matters. |
| 13 | gap: next draft | NERC CIP, Regulation (EU) 2024/1366 and ICCP/TASE.2 are new coverage for the outline chapters 5 and 13. |
| 14 | gap: next draft | The inconsistencies in the worked example (gateway or WAN router as the conduit, a control centre outside the declared zones, an "enrolment service" that is not a component, and no product records for the bay controller and workstation) can only be fixed by reworking the system record and its verdicts. Those files are not in the material provided. The author must rework 8.3 and 11.2 together with the record. |
| 15 | applied with change | Settled fact: `keysStoredIn` accepts `none`, `out-of-band` and `product-managed` (PQC Migration Extended I8), and Publication 2 Annex C is being corrected. 10.3 now cites `pqc-migration-extended#I8` and notes the Annex C correction. Rule reference changed to `pqc-migration-ot#I3`. |
| 16 | applied with change | Publication 2 lists `observationMethod` in C.1 only and has no C.2 vocabulary; `passive-sensor` and `inspection` appear nowhere in Publications 1 to 3. 8.5 now says the values are not yet published in Release 1 and the vocabulary needs adding to Annex C.2. The Deployment Disclosure rules file was not available to cite. |
| 17 | applied with change | IEC 62351-3:2023 is edition 2.0 and covers TLS 1.2 and 1.3; RFC 5746 is a normative reference (IEC webstore and the iTeh sample). Chapter 3 names the edition. 10.4 now says legacy renegotiation is the finding. The claim that the standard "lists no post-quantum groups" was left in place but is **not confirmed**: the groups table is behind the paywall. |
| 18 | applied | Type 1A, classes P2 and P3 added, with the point that a 2,420-byte signature does not fit in a standard Ethernet frame. Source: the report's citation (ABB paper, Table I); the frame-size point is standard Ethernet. |
| 19 | applied | Source cells changed to the header file (`ACSE_AUTH_PASSWORD`) and the release source. The unreleased branch `v1.6_develop_329_GOOSE_signatures` exists (confirmed) and is mentioned in the request to MZ Automation in 10.5. |
| 20 | applied | v1.6.2.1 tag dated 24 July 2026, commit "fixed off-by-one bug in GOOSE receiver length check (#603)". Noted in chapter 10's opening paragraph. |
| 21 | applied | The IEC webstore says IEC 62351-9:2023 (edition 2.0) added GDOI support for PTP under the IEC/IEEE 61850-9-3 power profile. `peer-ptp` row updated. |
| 22 | gap: next draft | New table rows (DNP3 SAv5, Modbus/TCP Security, IEC 104 with IEC 62351-5) are new coverage. The OPC UA claim was not checked by the reviewer either. |
| 23 | gap: next draft | Service providers (IEC 62443-2-4) belong in the chapter 4 outline. |
| 24 | applied | `mgmt-eng` expected finding changed as the report proposes. |
| 25 | applied | Long-lived sensitive OT data named in the chapter 3 table. |
| 26 | applied | `I3` changed to `pqc-migration-ot#I3` in the 8.2 table. |
| 27 | applied | `ot-system` is drafted in this document, so this does not change Release 1. S3 and its attribute row now make `crossesConduit` a list with each entry checked by `refersToLocal`. The author must update the `ot-system` rules file to match. |
| 28 | applied | 12.1 now says the front end "is assumed to accept only this suite". |
| 29 | gap: next draft | New protocol candidates for chapter 5. |
| 30 | applied | 11.4 now says the conduit can be protected once the WAN router supports IKEv2 with ML-KEM or RFC 8784. |
| 31 | applied | Roadmap confirmed (ML-DSA initial support in calendar quarter 2 of 2026; ML-KEM under Future; nothing on TLS or X.509). 10.4 now cites the roadmap as the main source and the thread as supporting context. |
| 32 | applied | "as an illustrative example profile" added in 8.2 (Publication 2, Annex A). |

## Summary

| Decision | Findings | Count |
|---|---|---|
| applied | 1, 2, 3, 4, 5, 9, 12, 18, 19, 20, 21, 24, 25, 26, 27, 28, 30, 31, 32 | 19 |
| applied with change | 6, 7, 8, 15, 16, 17 | 6 |
| not confirmed | none as a whole finding (the IEC 62351-3:2023 parts of 6 and 17 are not confirmed and are flagged) | 0 |
| deferred: methodology decision | 10, 11 | 2 |
| gap: next draft | 13, 14, 22, 23, 29 | 5 |
| rejected | none | 0 |
| **Total** | | **32** |

Brief items 3 and 4: the document cites no question-register items (R2-nn) and makes no statement about checking protocol names against the CycloneDX registry, so no change was needed. None of the settled facts other than `keysStoredIn` appears in the document.

## For the author to check

- IEC 62351-3:2023, Table 1: whether `TLS_RSA_WITH_AES_128_CBC_SHA256` is still mandatory, and whether the groups table lists any post-quantum group (findings 6 and 17).
- The libIEC61850 record: what it states for `defaultState` on `svc-rsession`, and which Mbed TLS 3.6 patch version was used (findings 3 and 9).
- The `ot-system` rules file: change `crossesConduit` to a list (finding 27).
- The reference substation's system record, 8.3 and 11.2: rework the zones, conduits and enrolment service so the text and record agree (finding 14).
- Whether the Deployment Disclosure rules file defines the `observationMethod` values, so that the request to add them to Annex C.2 can cite it (finding 16).

## Sources used to confirm facts

- lib60870 CHANGELOG at tag v2.4.1: https://raw.githubusercontent.com/mz-automation/lib60870/v2.4.1/CHANGELOG
- libIEC61850 tags v1.6.2 and v1.6.2.1, `CMakeLists.txt`, `src/r_session/r_session.c`, `hal/tls/mbedtls3/tls_mbedtls.c`, and branch list: https://github.com/mz-automation/libiec61850
- Mbed TLS maintained branches (`BRANCHES.md`) and tags: https://github.com/Mbed-TLS/mbedtls
- Mbed TLS 2.28 end of life and 2.28.10: https://endoflife.ai/mbedtls/2.28 and the Mbed TLS announcement list, March 2025: https://lists.trustedfirmware.org/archives/list/mbed-tls-announce@lists.trustedfirmware.org/2025/3/
- Mbed TLS roadmap: https://mbed-tls.readthedocs.io/en/latest/roadmap/
- RFC 9838: https://www.rfc-editor.org/rfc/rfc9838.html
- draft-ietf-ipsecme-ikev2-mlkem status: https://datatracker.ietf.org/doc/draft-ietf-ipsecme-ikev2-mlkem/
- RFC 9881: https://www.rfc-editor.org/info/rfc9881
- IEC 62351-9:2023: https://webstore.iec.ch/en/publication/66864
- IEC 62351-3:2023 sample (table of contents and normative references): https://cdn.standards.iteh.ai/samples/105100/b7a344cdd98f47e4a67e4a94e9df50b5/IEC-62351-3-2023.pdf
- CRA reporting: https://digital-strategy.ec.europa.eu/en/policies/cra-reporting
- CycloneDX 1.7 schema: https://github.com/CycloneDX/specification (schema/bom-1.7.schema.json)
- Publication 2 (6.6, 8.2, positions 37 to 50, Annex A, Annex C) for the methodology statements.
