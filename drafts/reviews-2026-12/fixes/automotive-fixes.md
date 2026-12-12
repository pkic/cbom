# Fix log: Automotive application-domain document

Document: `publications/src/domain-automotive.md`, Working Draft 0.1 (26 November 2026)
Technical report: `reviews/automotive-technical.md` (34 findings)
Corrected document: `fixed/domain-automotive.md`
Brief: `reviews/fixer-brief.md`
Date of this pass: 12 December 2026

## Counts

| Decision | Count | Findings |
|---|---|---|
| applied | 14 | 1, 3, 6, 9, 11, 14, 15, 21, 24, 25, 27, 29, 32, 34 |
| applied with change | 11 | 2, 7, 8, 10, 16, 18, 19, 20, 22, 23, 30 |
| not confirmed | 0 | |
| deferred: methodology decision | 1 | 28 |
| gap: next draft | 8 | 4, 5, 12, 13, 17, 26, 31, 33 |
| rejected | 0 | |

## Decisions

| # | Decision | Reason |
|---|---|---|
| 1 | applied | §11 R156 row now gives the EU dates settled in the brief (new types 7 July 2024; new complete vehicles 7 July 2026; completed multi-stage vehicles 7 July 2029) and says other contracting parties set their own dates. Exact days used rather than months. |
| 2 | applied with change | §11 R155 row now says "In the EU", gives the settled days (6 July 2022, 7 July 2024) and says other contracting parties set their own dates. The category scope, the L-category dates (Delegated Regulation (EU) 2025/1455) and a China row (GB 44495-2024, GB 44496-2024) add coverage and are left for the next draft. |
| 3 | applied | §11 CRA row now names the scope of Regulation (EU) No 168/2013, the Article 2(5) basis and the pedal-operated L1e exception. Confirmed against the Official Journal text. |
| 4 | gap: next draft | The row is not wrong as written; listing the automotive products the CRA still covers and the CRA application dates is added coverage. |
| 5 | gap: next draft | AFIR and Delegated Regulation (EU) 2025/656 are absent, not misstated. Author should note that the ISO 15118-20 requirement applies from 1 January 2027, three weeks from now. |
| 6 | applied | "R2-30" replaced in §3, §8.1 and Annex A by Publication 2, position 46, with `change-core#I19` and `change-core#I20`. The report says Publication 3, 16.4 still calls these facts a "candidate attribute"; no such sentence about update verification was found there (16.4 uses the term only in general), so nothing is passed to the Publication 3 editor. Release 1 not changed. |
| 7 | applied with change | §3 rewritten around the three values of `verifierReplaceable` (Publication 2, Annex C.2); §10.3 now states `not-replaceable`. Called the bootloader case "common", not "the most common", because the frequency claim was not confirmed. |
| 8 | applied with change | Annex A no longer maps secure boot to the update verification facts. It points to `integrityProtection` on the storage interface (`interface-disclosure#I15`, position 47), and states that replaceability of the boot verifier is not covered and is a need for the devices document. No new attribute is proposed in the text. |
| 9 | applied | §7 Platform design: design choices are requirements or context; no `intended` record (position 33); first system record at production release. |
| 10 | applied with change | §7 ECU sourcing separates nomination (requirements in the RFQ, design document as context) from B/C-sample and production (product record at `implemented`, Procurement and IoT Device Estate). §6 row qualified. Did not say intentions are recorded as capability statuses at nomination, because capability statuses sit in a product record, which needs an implemented product. |
| 11 | applied | §4 rows for charging network and sector PKI corrected to deployment or service records (Publication 1, 2.3; Publication 2, 5.6). Annex A and §12.2 contain no text that assigns these subjects to system or service records, so no change there. |
| 12 | gap: next draft | ECU identification (position 49, part numbers, RXSWIN) is missing coverage, not a wrong statement. |
| 13 | gap: next draft | Broadcast and group modelling (position 34) is missing coverage. The rewritten §8.2 no longer implies two-ended links. |
| 14 | applied | §8.2 rewritten: System Disclosure lists every interface of each cited product record with `designUse`, and `keysProvidedBy` for SecOC (position 37). Annex A in-vehicle bus row aligned. |
| 15 | applied | §8.1 bus limits now cites `resourceLimits` (`iot-device#P1`) and `integrationConstraints` (`performance`) and lists only the additions. Corrects the document's own proposal. |
| 16 | applied with change | §8.3 rewritten: change core does not accept systems; `certificationImpact` (I17) with `impactedCertification` (I18) on ECU product records; vehicle-type consequence decided in the R156 impact assessment; RXSWIN named. RXSWIN expanded as "RX software identification number" (the report's "R156 Software Identification Number" is not the expansion sources give). Annex A type-approval row updated; no separate RXSWIN row added. |
| 17 | gap: next draft | OCPP is absent, not misstated. |
| 18 | applied with change | §5 ISO 15118 row now says TLS is mandatory in ISO 15118-2 only for Plug and Charge, so EIM sessions may run without it, and that ISO 15118-20 requires TLS for every session. Confirmed. A DIN SPEC 70121 row is added coverage, left for the next draft. |
| 19 | applied with change | "the charging PKI" changed to plural in the purpose list, §5, §10.1 and §11, with one explanatory phrase. Splitting the row into -2 and -20 with their algorithms is added coverage, left for the next draft (the -2 algorithm details were also not confirmed by the reviewer). |
| 20 | applied with change | §5 diagnostic row now names ISO 14229-1:2020 Authentication service 0x29, which corrects an out-of-date statement. Confirmed. The MACsec/CANsec, DoIP-TLS, digital key and smart tachograph rows are left for the next draft. |
| 21 | applied | §3 and §5 key-store row no longer generalise. SHE key update confirmed as AES-only. |
| 22 | applied with change | §5 V2X row now includes ECIES encryption and "Signatures and encryption exposed". Confirmed that IEEE 1609.2 relies on ECIES. Implicit (ECQV) certificates, butterfly keys and the V2X channel-budget sentence in §3 are left for the next draft. |
| 23 | applied with change | §5 says "Uptane Standard"; §10.2 retitled "Uptane (proposed)" and based on Standard 2.1.0 with a maintained client to be chosen. aktualizr not named because its maintenance status was not confirmed. |
| 24 | applied | §5 and §12.3 item 4: names proposed for Publication 2, Annex C.2, `other` with a pointer until added, names in specification form, security layer versus application protocol over TLS, registry covers algorithms and curves only. |
| 25 | applied | §9 PKI readiness now extends the readiness-gap method (Publication 2, 10.4) and selects by `verifierPopulation` and `trustDomain`. |
| 26 | gap: next draft | Clarifications, not factual inaccuracies; outside a fact-fixing pass. |
| 27 | applied | §3 now names NIST IR 8547 and the NIS Cooperation Group's roadmap (name as in Publication 1 and 3), and limits CNSA 2.0 to vehicles procured for national security use. |
| 28 | deferred: methodology decision | Not on the brief's list, but recording one deployment for all vehicles on a software configuration changes the unit of a deployment and may pre-empt the reserved `estate-subset` subject type (Publication 2, Annex C.2). §7 now states the gap and that a decision is pending. Author must decide. |
| 29 | applied | §7 End of support now cites `updateSupportStatus` = `ended`; the unverifiable "P2" removed. |
| 30 | applied with change | §12.1 rows numbered (positions 18 and 3), and positions 33, 37, 42, 46 and 47 added because the corrected text relies on them. Positions 34, 39, 49 and Publication 3 positions 27, 29, 31 not added, because the corrected text does not cite them. |
| 31 | gap: next draft | Additional reader rows are added coverage. |
| 32 | applied | §11 now gives ISO/SAE 21434:2021 (second edition in preparation) and ISO 24089:2023 with Amendment 1:2024. Confirmed at ISO. |
| 33 | gap: next draft | §2 is not wrong; naming the four states and the manufacturer-writes-for-supplier case (position 50) is added coverage. |
| 34 | applied | §5 SecOC row says "usually" and notes the asymmetric authenticator. Confirmed in the AUTOSAR SecOC protocol specification. |

Brief items 3 and 4 checked: the only question-register citation was R2-30 (finding 6); the only registry statements were §5 and §12.3 item 4 (finding 24). None of the brief's other settled facts (DoW strategy, CNSA 2.0 FAQ version, root term limits, `keysStoredIn`, RFC 9964) appears in this document.

## Sources used to confirm facts

- UN R156 and R155 EU dates: settled in the brief.
- Delegated Regulation (EU) 2025/1535: EUR-Lex entry (entry into force 18 November 2025), https://eur-lex.europa.eu/eli/reg_del/2025/1535/oj/eng ; Official Journal text via BOE, https://www.boe.es/doue/2025/1535/L00001-00002.pdf (basis Article 2(5); exclusion of the Regulation 168/2013 scope; pedal-operated L1e exception).
- ISO 15118-2 TLS for Plug and Charge only, optional for EIM; ISO 15118-20 TLS for all sessions: Switch EV, https://www.switch-ev.com/blog/new-features-and-timeline-for-iso15118-20 ; Wikipedia, https://en.wikipedia.org/wiki/ISO_15118 (Plug and Charge only).
- UDS Authentication service 0x29 in the 2020 update: Embedded Computing Design, https://embeddedcomputing.com/application/automotive/new-uds-authentication-enhanced-security-familiar-challenges
- SecOC symmetric and asymmetric authenticators: AUTOSAR FO PRS SecOcProtocol R23-11, https://www.autosar.org/fileadmin/standards/R23-11/FO/AUTOSAR_FO_PRS_SecOcProtocol.pdf
- SHE memory update protocol (M1 to M5, AES-128 only): AUTOSAR TR SecureHardwareExtensions R21-11, https://www.autosar.org/fileadmin/standards/R21-11/FO/AUTOSAR_TR_SecureHardwareExtensions.pdf
- IEEE 1609.2 reliance on ECIES: arXiv 2605.10175, https://arxiv.org/pdf/2605.10175 ; SCMS encryption to the vehicle and implicit certificates: arXiv 1802.05323, https://ar5iv.labs.arxiv.org/html/1802.05323
- Uptane Standard 2.1.0 latest: https://uptane.org/docs/latest/all-versions
- ISO 24089:2023/Amd 1:2024: https://www.iso.org/standard/87522.html ; ISO/SAE 21434 Edition 2 registered (stage 20.00), to replace the 2021 edition: https://www.iso.org/standard/95437.html
- RXSWIN: UL, https://www.ul.com/sis/insights/software-update-management-systems-according-unece-r156 ; msg group, https://msg.group/en/automotive/software-identifikation-using-rxswin-for-homologation
- Release 1: Publication 1, 2.3; Publication 2, 5.6, 6.8, 7.4, 10.4, positions 3, 18, 33, 37, 42, 46, 47, Annex C.1 and C.2; Publication 3, register list (16.4) and positions.

## For the author to check

- Finding 28 deferred as a methodology decision although it is not on the brief's list (touches the reserved `estate-subset` subject type).
- Finding 5 (AFIR) is a gap, but the ISO 15118-20 requirement applies from 1 January 2027.
- Statements kept from the report on the reviewer's knowledge, not web-confirmed: bootloader-update path needs workshop conditions or dual-bank memory (§3); secure boot often uses a different algorithm from update verification (Annex A); several V2G root PKIs linked by cross-certification (purpose list).
- The report's claim of a stale "candidate attribute" sentence in Publication 3, 16.4 could not be found; check before telling the Publication 3 editor.
