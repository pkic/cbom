# Fix log: Healthcare application-domain document

Document: `publications/src/domain-healthcare.md`, Working Draft 0.1 (26 November 2026)
Corrected copy: `outputs/fixed/domain-healthcare.md`
Technical report: `outputs/reviews/healthcare-technical.md` (33 findings: 4 errors, 11 major, 18 minor)
Date: 12 December 2026

## Summary

| Decision | Count | Findings |
|---|---|---|
| Applied | 17 | 1, 4, 6, 7, 8, 10, 15, 16, 17, 19, 20, 22, 23, 27, 29, 32, 33 |
| Applied with change | 11 | 2, 3, 5, 9, 11, 14, 21, 24, 26, 28, 30 |
| Not confirmed | 0 | (one element of 11 was not confirmed: the rule identifier "P2"; see below) |
| Deferred: methodology decision | 0 | (one element of 9 is deferred: how a medical device approval is recorded; see below) |
| Gap: next draft | 5 | 12, 13, 18, 25, 31 |
| Rejected | 0 | |

Brief items 3 and 4 were also applied: the R2-30 citation is replaced by Publication 2 position 46 with `change-core#I19` and `change-core#I20`, and the "checked against the CycloneDX cryptography registry" statements (chapter 5 and 12.3 item 4) are replaced by the Annex C.2 protocol-list rule. R2-24 (8.1) is not in the brief's ratified mapping, so it is left as written. The document contains none of the other settled facts in the brief (DoW strategy, CNSA 2.0 FAQ, root term limits, UN R156, `keysStoredIn`, RFC 9964).

## Decisions by finding

| # | Severity | Decision | Reason |
|---|---|---|---|
| 1 | error | Applied | Chapter 5 paragraph and 12.3 item 4 now say that protocols are named from Publication 2, Annex C.2 (Publication 3, 14.6), that a protocol not on the list is `other` with a pointer to its specification, and that the registry covers algorithms and curves only. Checked against Publication 3, 14.6 and position 7, and Publication 2, Annex C.2. |
| 2 | error | Applied with change | Chapter 5 rows now model each layer as a separate interface (Publication 2, 5.2): DICOM and HL7 v2 as `TLS` interfaces; FHIR/SMART as a `TLS` interface plus an `OAuth 2.0` or `OIDC` token interface, plus a client-assertion interface where used; ATNA as an integration profile and conformance claim, with ITI-19 TLS and ITI-20 audit transports as separate interfaces. Proposed names are `DICOM`, `HL7v2` and `FHIR`. `DICOMweb` is not proposed here because it has no row; it goes with finding 12 (gap). ITI-20 transports confirmed: syslog over TLS or UDP, and a FHIR feed option from RESTful ATNA. |
| 3 | error | Applied with change | Chapter 3, 8.3, 12.1 and 12.3 item 5 now state that Release 1 defines `data-register` (`deployment-disclosure#R3`, SHOULD, withholdable) and the register fields (Publication 2, 11.6, 12.4; positions 26 and 28). The report asked to state what cluster J still has to settle. The cluster J backlog was not available, so the cluster J references were removed rather than guessed at. 12.3 item 5 now names open work from the draft itself: how a healthcare policy reads `confidentialityLifetime` and `exposure`. **Author to check** whether anything in cluster J remains open for healthcare. |
| 4 | error | Applied | "electronic health information" replaced by "electronic protected health information (ePHI)". Confirmed against the Federal Register title of 6 January 2025. |
| 5 | major | Applied with change | Purpose bullet 1 and chapter 3 rewritten. The FDA FAQ position and the MDCG 2020-3 Rev.1 "security update" example were confirmed. The report dates Rev.1 to September 2023; the document itself is dated May 2023 (published on the Commission site in September 2023), so no date is given in the text. The text says the MDCG guidance is written for legacy devices under Article 120. The report's claim that notified bodies apply the same reasoning more widely was not confirmed and is not in the text. |
| 6 | major | Applied | Stored-data row now separates symmetric bulk encryption (not exposed) from RSA/ECC key wrapping or transport and signatures on stored records (exposed), with a pointer to `keyWrapping` (Publication 2, Annex C.1). |
| 7 | major | Applied | MDR/IVDR row now limits the CRA exclusion to products that are medical devices or IVDs, and says that other health software falls under the CRA and EHR systems also fall under the EHDS. |
| 8 | major | Applied | 12.2 position restated to follow Publication 3, 15.5 (arrangements A, C and D). Chapter 7 now says the record relates to its SBOM as 15.5 recommends. Checked against Publication 3, 15.5. |
| 9 | major | Applied with change | 8.1 now reuses `certificationImpact` and `impactedCertification` (`change-core#I17`, `#I18`), proposes raising I17 to MUST as the substation profile does (position 42), and says the extension would define the mapping from FDA and EU change routes. The mapping itself is not written, because that is new content. Chapter 7 now says `certificationImpact` states, in the earlier record, what enabling a planned capability would trigger. **Partly deferred: methodology decision.** `productCertificationScheme` has no value for a medical device approval, and a derived profile cannot add one (position 31). The text states the gap and says that a decision is pending, by analogy with the brief's pending PCI PTS item. |
| 10 | major | Applied | R2-30 replaced by Publication 2 position 46, `change-core#I19` (`updateVerificationAlgorithm`, MUST) and `change-core#I20` (`verifierReplaceable`, SHOULD) (brief item 3). 8.1 now says the extension raises I20 to MUST, with `in-field`, `bootloader-update` and `not-replaceable`. This is a monotonic tightening in a proposed profile and does not change Release 1. |
| 11 | major | Applied with change | Chapter 7, 10.3 and Annex A now name `updateSupportStatus` with the value `ended`. **Rule identifier "P2": not confirmed.** Release 1 confirms only `iot-device#P1` (`resourceLimits`), so "P2" was removed rather than kept. In 8.1, the fixer chose the pointer approach of the two the report offers: keep the commitment class and point to the published date outside the record, as `roadmapRef` does, with the FDA labelling recommendation as support. **Author to check** that this is the approach the author wants, rather than a date attribute. |
| 12 | major | Gap: next draft | Asks for six new mechanisms (DICOMweb, DICOM signatures and attribute encryption, IHE XUA and document signatures, Direct, national eHealth PKIs, the SMART client-assertion JWT). This is new coverage, and no current statement is wrong without it. Finding 2's fix does mention the client-assertion interface in the FHIR row. |
| 13 | major | Gap: next draft | Asks for MDS2, IEC 80001-1 and IMDRF rows and the relationship to MDS2. This is new coverage. |
| 14 | major | Applied with change | Chapter 5 software update row now separates forgery after a quantum computer exists from harvest-now-decrypt-later, and notes that a device shipped today may still be in service then. The two-sided 12.2 position and the new policy input in chapter 9 (service life against arrival date) are a change to the draft's own proposed position and policy rather than a factual fix, so they are left as **gap: next draft** for the author. |
| 15 | major | Applied | 10.2 now says HAPI FHIR has no built-in authorisation server, that its own record would show the token interface as `deployment-defined` or `peer-defined`, and that the example pairs it with an authorisation server record such as Keycloak. Confirmed against the HAPI FHIR security documentation. |
| 16 | minor | Applied | Chapter 3 now says "only verifier fixed in boot ROM (`not-replaceable`)" and explains the `bootloader-update` case (Publication 2, Annex C.2 vocabulary). |
| 17 | minor | Applied | HL7 v2 row now says MLLP has no security of its own, gives "TLS per IHE ATNA or local policy" as the governing specification, and says that plaintext links declare `none`. Confirmed against the HL7 wiki. |
| 18 | minor | Gap: next draft | Asks to name the BCP 195 profiles and their required suites. The existing cells are not wrong, only less specific. The ITI-19 suites were confirmed (four DHE/ECDHE-RSA AES-GCM suites, TLS 1.2 floor using BCP195) and can be used in the next draft. |
| 19 | minor | Applied | NIS2 row now adds device and IVD manufacturers (Annex II, point 5(a)) and manufacturers of devices on the critical devices list (Annex I). Applied because manufacturers are a primary readership and the row misstated scope for them. Confirmed against the NIS2 annexes. |
| 20 | minor | Applied | EHDS row now gives Regulation (EU) 2025/327, entry into force on 26 March 2025, and the 2029 and 2031 exchange dates. EHDS added to 12.3 item 3. Confirmed against the European Commission EHDS page. |
| 21 | minor | Applied with change | Full title applied, with the replaced version of 27 June 2025 (confirmed on the FDA guidance page). The list of cryptography expectations and the SP 800-131A policy note are new content and are left as **gap: next draft**. The report checked them only in the June 2025 text. |
| 22 | minor | Applied | 524B row now paraphrases the three requirements of 524B(b) and says they apply to submissions made on or after 29 March 2023. Confirmed against the FDA FAQ. |
| 23 | minor | Applied | 8.3 and chapter 9 now say the policy reads `confidentialityLifetime` and `exposure` (Publication 2, 11.6), and that most clinical data falls in the top two bands. |
| 24 | minor | Applied with change | 8.1 now proposes the UDI-DI as the model identifier (GUDID in the US; Basic UDI-DI as the EUDAMED key), with approval references as optional. The report says position 49 "already allows identifiers other than package URLs". Position 49 covers only a manufacturer part number with the manufacturer's name, so the text says the UDI-DI would be proposed "in the same way". **Author to check.** |
| 25 | minor | Gap: next draft | Asks for guidance on one deployment record per configuration or per device. This is missing guidance, not a wrong statement. `estate-subset` is reserved in Annex C.2 and can be cited in the next draft. |
| 26 | minor | Applied with change | Now reads "The United States requires by law an SBOM in the premarket submission for a cyber device, and other regulators recommend one." Health Canada's guidance (a cybersecurity BOM in a guidance document that does not have force of law) was confirmed but is not named in the text. |
| 27 | minor | Applied | 12.1 now cites Publication 2 positions 18, 3, and 26 and 28. The citations of Publication 3 positions 28 and 30 were checked and are correct. |
| 28 | minor | Applied with change | Chapter 6 now names IoT Device Estate, explains that the baseline allows I9 to be withheld but IoT Device Estate does not (Publication 2, 6.6), and mentions the 524B SBOM. The report's "or the restricted variant" was not applied, because Release 1 defines no restricted variant of IoT Device Estate. |
| 29 | minor | Applied | Now reads "a classical signature (RSA, ECDSA or EdDSA)". |
| 30 | minor | Applied with change | Now reads "Final action was projected for July 2027 in the Unified Agenda, as reported in July 2026." The sources (July 2026) do not name the agenda's edition, so no edition is named. |
| 31 | minor | Gap: next draft | Asks to add manufacturer-operated remote monitoring services to the scope. This is new scope. |
| 32 | minor | Applied | Now reads "Hospitals do not write the product records of their devices." |
| 33 | minor | Applied | Chapter 9 now names the NIS Cooperation Group's post-quantum roadmap as the EU alternative to NIST IR 8547 (Publication 3, 16.4). |

## Items for the author to check

1. **Cluster J (finding 3).** All references to cluster J were removed because Release 1 already defines the pointer and the register fields. Confirm whether any healthcare-relevant item in cluster J remains open.
2. **End-of-support approach (finding 11).** The fixer chose the pointer approach in 8.1. The alternative is a date attribute justified by the FDA labelling recommendation. The rule identifier "P2" could not be confirmed and was removed.
3. **UDI-DI and position 49 (finding 24).** The UDI-DI is proposed by analogy with position 49, which covers only a manufacturer part number.
4. **Pending decision (finding 9).** 8.1 now states that how a medical device approval is recorded is pending, because `productCertificationScheme` has no value for it. This mirrors the brief's pending PCI PTS HSM item. Confirm that it belongs in the same decision.
5. **FDA end-of-support labelling.** The 8.1 text relies on the technical reviewer's reading of the June 2025 guidance. The February 2026 reissue is reported as QMSR alignment only, but its full text was not re-read.

## Sources used to confirm facts

- FDA, Cybersecurity in Medical Devices FAQs: cybersecurity-only changes, 524B effective date and the three 524B(b) requirements. https://www.fda.gov/medical-devices/digital-health-center-excellence/cybersecurity-medical-devices-frequently-asked-questions-faqs
- FDA guidance page, "Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions" (3 February 2026, supersedes 27 June 2025). https://www.fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket
- MDCG 2020-3 Rev.1 (May 2023), Chart C, "security update" example. https://health.ec.europa.eu/system/files/2023-09/mdcg_2020-3_en_1.pdf
- Federal Register, HIPAA Security Rule proposal, 6 January 2025 (title names ePHI). https://www.federalregister.gov/documents/2025/01/06/2024-30983/hipaa-security-rule-to-strengthen-the-cybersecurity-of-electronic-protected-health-information
- Holland & Knight (July 2026) and Fierce Healthcare (10 July 2026): July 2027 projection. https://hklaw.com/en/insights/publications/2026/07/hipaa-security-rule-amendments-now-projected-for-july-2027 ; https://www.fiercehealthcare.com/health-tech/feds-push-back-hipaa-security-rule-overhaul-july-2027
- NIS2 annexes (Prighter): Annex I health sector, Annex II point 5(a). https://prighter.com/resources/laws/nis2/chapters/annexes
- European Commission, EHDS Regulation page: entry into force and 2029/2031 dates; Official Journal reference L_202500327. https://health.ec.europa.eu/ehealth-digital-health-and-care/european-health-data-space-regulation-ehds_en
- HAPI FHIR security introduction: no single built-in security layer; interceptors. https://hapifhir.io/hapi-fhir/docs/security/introduction.html
- HL7 wiki, Implementation FAQ: Encryption and Security: MLLP has no encryption; TLS per IHE ATNA. https://wiki.hl7.org/Implementation_FAQ:Encryption_and_Security
- IHE ITI-19: TLS 1.2 floor using BCP195 option and its required suites. https://profiles.ihe.net/ITI/TF/Volume2/ITI-19.html
- IHE ITI-20 (syslog over TLS or UDP) and RESTful ATNA ITI-20 (FHIR feed option). https://profiles.ihe.net/ITI/TF/Volume2/ITI-20.html ; https://build.fhir.org/ig/IHE/ITI.RESTfulATNA/ITI-20.html
- European Commission UDI helpdesk: UDI-DI and Basic UDI-DI, the Basic UDI-DI as the EUDAMED key. https://webgate.ec.europa.eu/udi-helpdesk/en/udi-assignment/identifiers.html
- FDA GUDID page: GUDID holds the device identifier. https://www.fda.gov/medical-devices/unique-device-identification-system-udi-system/global-unique-device-identification-database-gudid
- Health Canada, Pre-market Requirements for Medical Device Cybersecurity: cybersecurity BOM, in a guidance document without force of law. https://www.canada.ca/en/health-canada/services/drugs-health-products/medical-devices/application-information/guidance-documents/cybersecurity/document.html
- Release 1: Publication 2, 5.2, 6.6, 11.6, 12.4, positions 3, 18, 26, 28, 31, 42, 46, 49, Annex C.1 and C.2; Publication 3, 14.6, 15.5, 16.3, 16.4, positions 6, 7, 28, 30.
