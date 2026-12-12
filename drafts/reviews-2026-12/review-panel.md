# Review of the application-domain documents, December 2026

Review plan · 12 December 2026 · Mike

All ten application-domain documents receive two reviews each: a technical review by a reviewer with the domain's skills, and an English review for clarity. The reviewers report findings. They do not edit the documents. The author decides what to apply.

## The documents

| Document | Source | State |
|---|---|---|
| Operational technology | `publications/src/domain-operational-technology.md` | Working Draft 0.2 |
| Telecommunications | `publications/src/domain-telecommunications.md` | Working Draft 0.1 |
| SaaS and cloud services | `publications/src/domain-saas-and-cloud-services.md` | Working Draft 0.1 |
| Financial services | `publications/src/domain-financial-services.md` | Working Draft 0.1 |
| HSMs and key management | `publications/src/domain-hsm-and-key-management.md` | Working Draft 0.1 |
| Healthcare | `publications/src/domain-healthcare.md` | Working Draft 0.1 |
| Automotive | `publications/src/domain-automotive.md` | Working Draft 0.1 |
| Identity | `publications/src/domain-identity.md` | Working Draft 0.1 |
| Defence and national security | `publications/src/domain-defence.md` | Working Draft 0.1 |
| PKI and trust services | `publications/src/domain-pki-and-trust-services.md` | Working Draft 0.1 |

The Release 1 publications (`publication-1-foundations.md`, `publication-2-profiles-and-conformance.md` and `publication-3-applying-the-methodology.md`) are the reference for the methodology. A domain document must agree with them.

## The panel

The KB team already covers algorithms and standards (Alan), assurance and compliance (Pat), products and libraries (Sam) and threat intelligence (Tara). None of them has the sector skills a domain review needs, and none is an editor. Two roles were added: a domain technical reviewer, briefed for each sector below, and an English clarity editor.

| Document | Technical reviewer's skills | Sources the reviewer checks against |
|---|---|---|
| Operational technology | Industrial control systems security engineer. Substation automation and plant networks; IEC 62443 (zones, conduits, security levels), IEC 62351, IEC 61850 (MMS, GOOSE, SV), IEC 60870-5-104, DNP3, Modbus, OPC UA; passive monitoring practice | IEC 62351 and IEC 62443 public summaries, vendor and project documentation, NERC CIP |
| Telecommunications | 3GPP security architect. 5G standalone core, SEPP and N32, service-based interfaces, TS 33.501, IPsec and TLS profiles in the core, SIM and eSIM, GSMA post-quantum work | 3GPP specifications, GSMA PQTN publications, ETSI |
| SaaS and cloud services | Cloud security architect. Managed key services, BYOK and HYOK, multi-tenancy, service assurance, shared responsibility; CSA CCM, EUCS, FedRAMP | Cloud provider documentation, CSA, ENISA |
| Financial services | Payments cryptography specialist. HSMs in payments, PIN security, key blocks (TR-31, X9.143), remote key loading (TR-34), EMV, Triple DES retirement; PCI DSS, PCI PIN, PCI PTS HSM; DORA | PCI SSC, ANSI X9, EMVCo, EBA and DORA texts |
| HSMs and key management | HSM and key management engineer. FIPS 140-3 and its security policies, Common Criteria protection profiles, PKCS #11, KMIP, key hierarchies and wrapping, cloud KMS, software vaults | NIST CMVP, vendor security policies, OASIS |
| Healthcare | Medical device cybersecurity engineer. FDA section 524B and premarket guidance, the EU MDR and MDCG 2019-16, IEC 81001-5-1, DICOM, HL7 FHIR, IHE ATNA, hospital clinical engineering | FDA, European Commission MDCG, IEC, HL7, DICOM |
| Automotive | Vehicle cybersecurity engineer. ISO/SAE 21434, UN R155 and R156, AUTOSAR SecOC, secure boot and update, V2X (IEEE 1609.2, ETSI ITS), ISO 15118 charging, OCPP | UNECE, ISO, AUTOSAR, ETSI, IEEE |
| Identity | Digital identity architect. OpenID Connect, OAuth 2.0, SAML, FIDO2 and WebAuthn, JOSE and COSE, SD-JWT VC, ISO/IEC 18013-5, eIDAS 2 and the EUDI Wallet, NIST SP 800-63 | IETF, OpenID Foundation, W3C, FIDO Alliance, European Commission |
| Defence and national security | National security cryptography and acquisition specialist, public sources only. CNSA 2.0 and CNSSP 15, NIAP and CSfC, NATO, long-lived platforms, restricted disclosure | NSA, NIAP, DoD and DoW public documents, NATO, NCSC |
| PKI and trust services | CA and trust services expert. X.509 and RFC 5280, CA/Browser Forum requirements, ETSI EN 319 401 and 411, eIDAS trust services, certificate transparency, ACME, EST, CMP, OCSP, timestamping, post-quantum certificates | IETF LAMPS and PLANTS, CA/Browser Forum, ETSI, root program policies |

Every technical reviewer also checks that the document uses the methodology as Release 1 defines it: attribute names, profile names and rule identifiers, the four disclosure states, and the positions it says it starts from.

The English editor reviews every document against the working group's editorial rules (below).

## What a technical review checks

1. **Facts.** Every statement about a standard, a regulation, a product, a date or a status is correct and current. A reviewer checks against the primary source where one is available, and says which statements it could not check.
2. **Domain judgement.** The document describes the sector as a practitioner would recognise it: the right systems, protocols, constraints and decisions, and nothing important missing.
3. **Methodology.** The document uses Release 1 correctly and cites real attribute names, rule identifiers, profiles and positions.
4. **Proposals.** The proposed profiles, rules and policies are sound, and would work for the sector.
5. **Scope.** The document stays within public information and within the methodology's scope.

## What the English review checks

The working group writes for buyers and engineers, in clear English rather than concise English. A longer sentence or document is acceptable if it reads more clearly. The editor checks that:

1. Sentences are full sentences, with the connecting words kept. No telegraphic fragments.
2. One idea is stated per sentence, or the ideas are split into a list. No run-on sentences joined only by commas.
3. The actor is clear: who does what, and why. No abstract nominalisations or passives that hide the actor.
4. Every technical term, abbreviation and piece of standards jargon is explained where it is introduced.
5. The text addresses the reader directly where that helps, and uses practical, operational language rather than committee style.
6. The document does not announce what it will say, does not refer to itself as "this document" more than it needs to, and does not address its own authors.
7. Verbs for CBOM workflows are consistent: a tool evaluates, a rule checks, a schema validates, anyone verifies.
8. Spelling is British, and BCP 14 keywords (MUST, SHOULD, MAY) are used only for requirements.

The editor does not change meaning, does not shorten for its own sake, and flags any sentence whose meaning it cannot determine.

## Report format

Each reviewer writes one report: `drafts/reviews-2026-12/<document>-technical.md` or `<document>-english.md`. A report has:

- a short overall assessment;
- a findings table with the location (section and a short quote), the finding, why it matters, the proposed change, and a severity: **error** (wrong or out of date), **major** (a gap or a misleading statement), or **minor** (clarity, wording, small improvement);
- for technical reviews, a list of the facts checked, with their sources, and the facts that could not be checked.

The author applies, rejects or defers each finding, and records the decision in the report.
