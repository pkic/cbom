# Fix log: Defence and national security (Working Draft 0.1)

Date: 12 December 2026 · Input: `publications/src/domain-defence.md` · Technical report: `reviews/defence-technical.md` · Output: `fixed/domain-defence.md`

Counts: applied 13 · applied with change 12 · not confirmed 0 · deferred: methodology decision 2 · gap: next draft 2 · rejected 0 (29 findings).

## Decisions

| # | Decision | Reason |
|---|---|---|
| 1 | applied | Settled fact in the brief, and confirmed against the strategy PDF (dated 1 April 2026; 2030 support-or-phase-out, 2031 use). Changed in the Purpose bullet and Ch. 11. The CNSA 2.0 sentence for NSS was added from the brief's settled facts. |
| 2 | applied with change | 8.3 rewritten: any record may have two variants (Pub. 2, ch. 11); what is missing is a restricted profile for product records. The citation between variants is dropped (11.4, 11.5). The report's "derive from the public procurement profile" was changed to "the public profile it restricts, such as the national security procurement profile (8.2)", to match the new base in finding 3. 12.2 row 3 and 12.3 item 3 changed to match. |
| 3 | applied | Option (a), as the report recommends and the brief allows (it corrects a proposed profile): the profile now extends the change core, like `pqc-migration-ot`. 8.1 now says the change core and PQC Migration Extended are separate branches (Pub. 3, 16.2). 12.2 row 2 updated. |
| 4 | applied | Ch. 3 rewritten: `trustDomain` gives the kind of trust anchor, `verifierPopulation` says who verifies, `trustAnchorRef` names the anchor (checked against Pub. 2, 7.4 and Annex C). |
| 5 | applied with change | Confirmed against EUR-Lex: CRA Art. 2(7), 2(8) and NIS2 Art. 2(7), 2(8). The NIS2 Art. 2(8) wording was narrowed to "from some obligations for those activities", because the exemption covers Articles 21 and 23 for those activities only. |
| 6 | deferred: methodology decision | Withholding facts on a classified interface is a pending decision. The wrong claim (that the record conforms or that a profile can allow it) was corrected in Ch. 1, Ch. 3, Ch. 4 and Annex A. 12.2 row 4 now states the two options Release 1 already offers and that a decision is pending. No new sibling profile is proposed. |
| 7 | applied with change | Settled fact in the brief: the FAQ is cited as "the CNSA 2.0 FAQ" with no version. The report's "version 2.1" was not used. |
| 8 | applied with change | Confirmed in the FAQ: "unless otherwise noted", earlier waivers revoked by the 2024 CNSSP 15 update, and no waivers for CMVP-validated signing hardware. The report's "unless an NSA profile or capability package notes otherwise" was not found in the FAQ, so the text uses "unless otherwise noted". |
| 9 | deferred: methodology decision | Expressing sequential hybrid key exchange in IKEv2 is a pending decision. The CNSA 2.0 facts in the IPsec row were corrected after checking them (FAQ; draft-guthrie-cnsa2-ipsec-profile-06). The "What a record states" cell now says that `keyExchange` holds one algorithm and that the decision is pending. No open-work item was added. |
| 10 | applied | The evaluated configuration is now mapped to `certifications[]` / `productCertificationScheme`, `validatedModeAvailability` and a `configuration-guidance` pointer (Pub. 1, 3.4; Pub. 2, 12.4) in Ch. 4, Annex A and 10.2. |
| 11 | applied with change | Raised rules keep their identifiers (`change-core#I20`, `pqc-migration#I17`, `#I18`). Old NS3 was dropped and replaced by a sentence saying the inherited capability group already covers it. New rules are NS1 (`moduleValidationScheme`), NS2 (`productCertificationScheme`), NS3 (parameter sets) and NS4 (Procurement's coverage and storage requirements, from Pub. 2, 8.2). The library rule is not repeated, because the change core already makes I9 non-withholdable (Pub. 2, 6.6). The group is not cited as `pqc-migration#G1`, because Release 1 does not say under which tag the change core holds it. |
| 12 | applied | Added: category of equipment as a policy input; status `illustrative`, then `reference`, endorsed only by NSA (position 45); edge posture against a target both suites allow. |
| 13 | applied | Coalition comparison now needs a deployment record at each end, joined by `connectsTo`, with `peer-not-recorded` where the peer is not shared (Pub. 2, 10.4 and Annex C). Changed in Ch. 3, Ch. 4, Ch. 6 and 12.2. |
| 14 | gap: next draft | Missing sources and regimes (CNSSP 11, FIPS 140-3/CMVP, CSfC Selections and addendum, EO and M-26-15, NSA advisory, NIAPC). This adds coverage and corrects no wrong statement. |
| 15 | applied with change | Confirmed on the IETF datatracker: pkix-profile-08 (2 Dec 2026), tls-profile-07, ssh-profile-08 and ipsec-profile-06 are all Independent Submission and Informational. pkix and tls are in the RFC Editor queue; ssh and ipsec are on "stream hold". Each draft is named in its row. The S/MIME and CMC profiles were not checked and are not named. |
| 16 | applied | Confirmed against draft-becker-cnsa2-tls-profile-07: TLS 1.3 only, ML-KEM-1024 only, ML-DSA-87, TLS_AES_256_GCM_SHA384. The X25519MLKEM768 example was added to the parameter-set explanation, which is now NS3. |
| 17 | applied | Confirmed in the FAQ: HSS and XMSS^MT excluded, LMS SHA-256/192 preferred, HashML-DSA and SLH-DSA excluded, signing in CMVP-validated hardware. |
| 18 | applied with change | The 2030 and 2031 dates were confirmed in the FAQ and added to Ch. 11 row 1. The category timeline is referred to without years, because the 2025 to 2033 range was not checked. |
| 19 | applied with change | R2-30 was replaced by position 46 with its rule identifiers, as brief item 3 requires; the register number is not kept alongside. "Regulatory sufficiency register" became "regulation register (Publication 3, 16.4)" in Ch. 5 and 12.3. The verdict is now stated by which profile the question names, because the register was not available. **Author:** report the conflict between Pub. 3, 16.4 ("no profile yet requires the algorithm") and position 46 to the Release 1 editors. |
| 20 | applied | Rules are now cited as `tag#id` in 3, 8.1 and 8.2. |
| 21 | applied | Position numbers 18, 22 and 23, 4, 46 and 8 were added to 12.1 (checked against the Pub. 2 positions table). 12.2 row 1 was reworded as applying position 18. |
| 22 | applied | Reworded to the CycloneDX 2.0 draft that Release 1 pins (Pub. 2, position 1). This rests on Release 1 itself, so no web check was needed. |
| 23 | applied | Confirmed against the NATO public summary: PQC standards (ongoing), action plan update (Q3 2027), NIAG readiness study (Q2 2027), and no general transition of NATO's cryptographic systems. |
| 24 | applied with change | Confirmed in the memorandum: its wider scope, the PSK phase-out by 31 Dec 2030, and the symmetric-key phase-out by 2030 (2031 for CSfC-registered solutions). The strategy link was replaced with the dodcio.defense.gov address, which loads. EO 14347 is cited once, in the Purpose bullet. The tension with the CSfC addendum was not added, because the addendum was not checked. |
| 25 | applied | Confirmed in the strongSwan 6.0.0 release notes (ML-KEM-512/768/1024, RFC 9370). No ML-DSA support was found, so the text keeps "to be confirmed". |
| 26 | applied with change | Ch. 9 now says the policy reads `verifierReplaceable`, `keyReplaceable` and `updateAuthority` through the system record (Pub. 3, 16.2; Annex C), and that the `bootloader-update` mapping is still to be decided. Ch. 7's "verifier facts show which case applies" was corrected with `keyReplaceable`. |
| 27 | applied with change | GCM-AES-256 / XPN-256 and the CAK source (pre-shared or derived from 802.1X EAP) were confirmed in vendor documentation. "Under the CNSA 2.0 TLS profile" for EAP-TLS was not confirmed and was dropped. `keysStoredIn` `out-of-band` comes from the brief's settled facts. The CSfC addendum's PSK recommendation was not added. |
| 28 | gap: next draft | Aggregation, export control and which variant a system record cites are new coverage. No current statement is wrong. |
| 29 | applied with change | Confirmed on the NCSC page that the guidance is general, for all organisations. The sentence about separate UK schemes for classified use was not confirmed and was not applied. |

## For the author to check

- The base chosen for the national security profile (change core, finding 3) and its new rules NS1 to NS4 (finding 11).
- Whether `trustAnchorRef` is enough to name a coalition PKI, or a candidate attribute is needed (finding 4).
- How `bootloader-update` maps to "in service" or "refit" (finding 26).
- Whether strongSwan supports ML-DSA-87 authentication (finding 25).
- Which profile the regulation register's CNSA 2.0 update-verifier question names. Also report the Pub. 3, 16.4 / position 46 conflict to the Release 1 editors (finding 19).
- Pending methodology decisions: a classified interface (finding 6) and sequential key exchange in IKEv2 (finding 9).

## Sources used to confirm facts

- NSA, CNSA 2.0 and Quantum Computing FAQ (media.defense.gov PDF, as linked in the draft). Cited without a version, per the brief.
- US DoW CIO, Preparing for Migration to Post Quantum Cryptography (18 Nov 2025), dodcio.defense.gov.
- US DoW, Post Quantum Cryptography Strategy (1 Apr 2026), dodcio.defense.gov/Portals/0/Documents/Library/DoW-PQC-Strategy.pdf.
- EUR-Lex: Regulation (EU) 2024/2847 (CRA), Art. 2(7) and 2(8); Directive (EU) 2022/2555 (NIS2), Art. 2(7) and 2(8).
- NATO, Quantum Technology Roadmap public summary (29 Sep 2026), nato.int.
- UK NCSC, Timelines for migration to post-quantum cryptography (20 Mar 2025).
- IETF datatracker: draft-jenkins-cnsa2-pkix-profile, draft-becker-cnsa2-tls-profile, draft-becker-cnsa2-ssh-profile, draft-guthrie-cnsa2-ipsec-profile.
- strongSwan: 6.0.0 release notes (3 Dec 2024) and the home page (6.2.0, 7 Dec 2026).
- Cisco, Configuring MACsec Encryption (Catalyst 9000 configuration guide), for the MACsec cipher suites and CAK derivation. This is a secondary source; the IEEE 802.1AE and 802.1X texts were not read.
- Release 1: Publication 1 (3.4), Publication 2 (6.6, 6.8, 6.9, 7.4, 8.2, 10.2, 10.4, 11.1 to 11.5, 12.4, positions table, Annex A, Annex C), Publication 3 (16.2, 16.4).
