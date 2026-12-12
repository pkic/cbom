# Fix log: PKI and trust services (Working Draft 0.1)

Date: 12 December 2026 · Brief: `reviews/fixer-brief.md` · Technical report: `reviews/pki-and-trust-services-technical.md` · Corrected document: `fixed/domain-pki-and-trust-services.md`

Counts: applied 8 · applied with change 8 · not confirmed 0 · deferred: methodology decision 1 · gap: next draft 14 · rejected 2 (33 findings in total).

| # | Sev. | Decision | Reason |
|---|---|---|---|
| 1 | error | applied with change | Ch. 3 "Roots outlive algorithms" rewritten with the settled facts from the brief: Chrome Root Program Policy version 1.8 (removal 15 years after key generation) and Mozilla (websites trust bit 15 years, S/MIME distrust date 18 years). The report's "Policy 1.5" citation was not used. The root program term was not added to Ch. 9 as new text. |
| 2 | error | applied | Ch. 5 last paragraph and open work item 5. EST is on the C.2 list (checked in Publication 2, Annex C.2). The others are recorded as `other` with a pointer to the specification and are proposed for the list. Brief item 4 wording on the registry is used. |
| 3 | error | applied | 8.2 split into a CA Product profile (extends PQC Migration Extended) and a CA Deployment profile (extends Deployment Disclosure). Checked against Publication 2, 6.8 (scope may not widen; one base) and Publication 3, 16.2. Release 1 is not changed. |
| 4 | error | applied with change | 12.1 row replaced with the actual Release 1 position (Publication 2, position 37: a system record cites product records). A proposed position that a system record may cite deployment records was added to 12.2, with the alternative left open for the author. A sentence was added to Ch. 4, and 8.3 now says that it depends on this proposal. |
| 5 | minor | applied | R2-30 and R2-31 replaced as the brief maps them: `change-core#I19`/`#I20` (position 46) in Ch. 3, and `interface-disclosure#I13` (position 27) and `#I15` (position 47) in 8.1. Positions 27, 46 and 47 are given in 12.1. |
| 6 | major | applied with change | CA6 now inherits `deployment-disclosure#R4` (`certificate-policy`), raised to MUST in CA Deployment. The same kind covers the CPS, as in the Publication 2 Keycloak example (12.4). Whether the kind should accept a hashed document is stated as an open question; it is not proposed as a decision. |
| 7 | major | deferred: methodology decision | It depends on "multiple lifetimes per interface for `credentialLifetime`" (pending list). CA3 now carries only the CA certificate's own validity. The text says plainly that how the maximum issued validity is recorded is pending. No `maxIssuedValidity` attribute was invented. The SC-081 schedule was not added. |
| 8 | major | applied with change | Ch. 3 and the Ch. 6 "Long-term validation" row corrected: `credentialLifetime` does not record how long a signature or timestamp must stay verifiable (C.1 definition; position 26 analogy). The text states that Release 1 has no attribute for this. It does not choose between a data register band and a new attribute; that is left to the working group. |
| 9 | major | gap: next draft | It asks for new content (a table mapping CA signatures to cryptographic purposes), and the mapping involves a judgement by the operator. |
| 10 | major | applied | "Issuing interface" removed throughout (Ch. 4 table, 8.2, Annex A). An explicit mapping to `interfaceType` (`service` for request, OCSP and CRL endpoints; `storage` for the CA key) was added to Ch. 4, checked against C.2. CA rules now apply to the storage interface of each CA key. |
| 11 | minor | applied with change | CA4 now uses `keysStoredIn` with the I8 literals `none`, `out-of-band` and `product-managed` (settled in the brief). CA Product inherits `pqc-migration-extended#I8`, raised to MUST. CA Deployment cannot inherit I8, because Deployment Disclosure extends the baseline (Publication 2, Annex A), so it adds a rule that uses the global attribute with the same meaning. |
| 12 | major | applied | Cross-certificate sentence in Ch. 3 rewritten as proposed. |
| 13 | major | applied with change | Ch. 3 now lists four routes: pure ML-DSA, composite (RFC 10073), parallel, and related certificates (RFC 9763, confirmed). CA5 is generalised. The text notes that the S/MIME BR allows only single-algorithm, non-hybrid certificates (SMC013, confirmed). The Red Hat Certificate System and Chrome 150 details were not added: they are not needed to correct the statement. |
| 14 | major | applied with change | One-sentence fixes only. The ETSI row in Ch. 11 and the requirements check in Ch. 9 now say that EN 319 411-1 refers to ETSI TS 119 312 for algorithms and key sizes (confirmed: GEN-6.5.1-06/-07 and OVR-6.3.5-01 in EN 319 411-1). A full TS 119 312 row with V2.1.1 content (PQ algorithms, the RSA end dates of 31 Dec 2026 and 2028) is gap: next draft. Those V2.1.1 details were not confirmed in this pass. |
| 15 | major | gap: next draft | "Its implementing acts" is not wrong. Naming 2025/1943 and 2025/1942 and adding EN 319 412 is added coverage. |
| 16 | major | gap: next draft | Missing coverage (SCEP key transport, ACME account keys, RFC 9810 and RFC 9935 citations). The existing row contains no false statement. |
| 17 | major | gap: next draft | Key archival is new content (a paragraph, a storage interface and a rule). |
| 18 | minor | gap: next draft | The draft does not say that OCSP is required. The SC-063 and short-lived certificate context is added coverage. |
| 19 | minor | rejected | The statement "was under discussion in 2026" is correct, and the reviewer confirms this. No inaccuracy to fix. The author should re-check the ballot's status before publication. |
| 20 | minor | gap: next draft | The MTC row is broadly right, and the Chrome blog post (confirmed) also describes a signed tree head. Cosigners and the dated Chrome plan are added coverage. |
| 21 | minor | rejected | "(Internet-Draft)" is correct. The author should add the RFC number once one is assigned. |
| 22 | minor | applied | RFC 10073 link now goes to rfc-editor.org (confirmed: Proposed Standard, November 2026). Chrome blog link updated to blog.google (confirmed: post of 27 February 2026). Sources added for RFC 9763, Implementing Regulation 2025/1567 and EN 319 411-1. |
| 23 | minor | gap: next draft | Completeness (extra RFC citations). The draft states nothing false. |
| 24 | minor | gap: next draft | Choosing the example is the author's decision. The report itself lists the Dogtag and step-ca facts as unchecked. |
| 25 | major | gap: next draft | New content (stateful hash-based signing in 8.4; a PQ statement on the Code Signing BR). The draft does not claim that the Code Signing BRs allow PQ algorithms. |
| 26 | major | applied | 8.3 rewritten to model certification per certificate, with a proposed `certifiedBy` list (issuer, signature algorithm, validity) and a cycle check that refers to the HSM document's open work item 7 (checked). Annex A cross-certificate row updated. |
| 27 | minor | applied with change | Ch. 1 now uses the regulation's term: management of remote qualified electronic signature and seal creation devices (confirmed in Implementing Regulation (EU) 2025/1567). Whether the new qualified services are in scope is gap: next draft. |
| 28 | minor | gap: next draft | Missing rows (WebTrust, PQC Capabilities Matrix). |
| 29 | minor | gap: next draft | No statement is wrong. Declaring a policy status (`reference`) is the author's choice under position 45. |
| 30 | minor | gap: next draft | The withheld sentence is correct. Adding `unknown` and `undeclared` is added coverage. |
| 31 | minor | gap: next draft | Schedule variants and the split between issuer and subject algorithms are new content. |
| 32 | minor | gap: next draft | Dedicated hierarchies and EKU scope are new content. |
| 33 | minor | applied | I20 `verifierReplaceable` added in Ch. 3 together with I19 (brief item 3, position 46). |

## Sources used to confirm facts

- RFC Editor, RFC 10073 info page: https://www.rfc-editor.org/info/rfc10073 (Proposed Standard, November 2026).
- RFC Editor, RFC 9763 info page: https://www.rfc-editor.org/info/rfc9763 (Related Certificates, Proposed Standard, June 2025).
- CA/Browser Forum, ballot SMC013: https://cabforum.org/2025/07/02/ballot-smc-013/ (single-key, non-hybrid PQC certificates; S/MIME BR v1.0.11).
- Chrome team, "Cultivating a robust and efficient quantum-safe HTTPS", 27 February 2026: https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/
- Commission Implementing Regulation (EU) 2025/1567: https://eur-lex.europa.eu/eli/reg_impl/2025/1567/oj (term for the remote QSCD management service).
- ETSI EN 319 411-1 V1.2.2 (copy hosted by the CA/Browser Forum): https://cabforum.org/uploads/en_31941101v010202p.pdf (GEN-6.5.1-06/-07, OVR-6.3.5-01 refer to TS 119 312). This is an older version. The author should check the reference in the current version.
- Settled facts applied from the brief without a new search: Chrome Root Program Policy 1.8 and Mozilla term limits; `keysStoredIn` literals.
- Release 1 checked locally: Publication 1 glossary (system record); Publication 2, 5.3, 6.8, 12.4, the positions list (4, 26, 27, 31, 37, 43, 45 to 47, 50), Annex A, C.1 and C.2; Publication 3, 16.2; and the HSM domain draft, open work item 7.

## For the author to check

- Pending decision (finding 7): how CA3 records the maximum validity of the certificates a CA issues.
- Decisions for the working group that the text now states as open: whether `certificate-policy` should accept a hashed document (finding 6); how the archive period for long-term validation is recorded (finding 8); whether a system record may cite deployment records, or the hierarchy should be modelled as linked deployment records (finding 4).
- Before publication: the status of the ML-DSA TLS ballot (finding 19) and the RFC number of draft-jenkins-cnsa2-pkix-profile (finding 21).
- ETSI TS 119 312 V2.1.1 content and its RSA end date of 31 December 2026 (finding 14) were not confirmed in this pass. They matter for the next draft.
