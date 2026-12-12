# Fix log: Identity (Working Draft 0.1)

Fact-fixing pass on `publications/src/domain-identity.md`, 12 December 2026, against the technical review `reviews/identity-technical.md` and the fixer brief. Corrected document: `outputs/fixed/domain-identity.md`.

## Decisions by finding

| # | Decision | Reason |
|---|---|---|
| 1 | applied | Section 3 paragraph rewritten: JOSE `ES256`/`ES384`/`ES512` bind their curves; COSE `ES256` (-7), `EdDSA` in both registries, and `RS256`/`PS256` do not. RFC 9864 cited with `ESP256` (-9), `Ed25519`, `Ed448`. Purpose bullet now says "key size or curve". ID5 accepts an RFC 9864 identifier. Confirmed against RFC 9864. |
| 2 | applied | Section 3 and section 11 now say composite signatures give hybrid security only, and a verifier that knows only `ES256` cannot verify them. The combinations are named, with no RSA combination. Confirmed on the datatracker (revision -07, 23 November 2026, JOSE WG document). |
| 3 | applied with change | Section 5 and section 11 now say the IESG approved draft-ietf-oauth-sd-jwt-vc and it is in the RFC Editor queue (December 2026). RFC 9901 is cited and added to the sources. There is no RFC number yet, so none is given. Confirmed on the datatracker (revision -28, RFC Ed Queue, awaiting editor assignment) and the RFC Editor (RFC 9901, November 2025). |
| 4 | applied | "R2-32" replaced with "Publication 2, position 48" in the Purpose and in section 3 (brief item 3). |
| 5 | applied | 10.1 rewritten: `capabilityStatus` and `blockedBy` are facts in the product record, only the roadmap is a pointer, so a new product record is needed. Open work item 7 added to record an erratum for Publication 2, 5.2 and 10.4. Publication 2 itself is not changed. Checked against Publication 2, 5.2, 10.4 and Annex C. |
| 6 | applied with change | The false statements in section 3, section 7, the credential horizon policy (9) and 12.2 are corrected: the issuer key must resist forgery for as long as verifiers accept it, and credential lifetime sets the lead time for stopping issuance. The report's request to ask for the validity of the verification key is new scope. The text now states this as a gap for the next draft. |
| 7 | applied with change | The section 3 sentence "unless it signs with both for a while" is corrected. A JWT always uses compact serialization with one signature (RFC 7519). OIDC relying parties can register their algorithm (`id_token_signed_response_alg`), and credential issuers can issue parallel credentials. Not done (gap: next draft): the SAML algorithm-support metadata profile, OpenID4VCI credential configurations, and reading per-relying-party registrations in the verifier readiness policy. |
| 8 | applied with change | ID3 kept at MUST, but as a tightened rule with a dated grace period (Publication 2, position 40). An explanatory paragraph and 12.2 are updated. **Author to check:** whether to choose this option or the report's other option (SHOULD). The end date of the grace period is left for the working group to set. No date was invented. |
| 9 | deferred: methodology decision | Several lifetimes per interface for `credentialLifetime` is a pending decision. Sections 7, 8.2 (new ID2 paragraph) and 9 now state the gap plainly and say that a decision is pending. No Annex C wording is proposed. |
| 10 | gap: next draft | A mapping from identity artefacts to purposes, and possibly extending ID3 to `data-integrity`, is new coverage. The current text is not wrong. |
| 11 | gap: next draft | Key establishment inside identity protocols (JWE, XML Encryption, mdoc session encryption) is new coverage. The existing sentence is incomplete but not wrong. The mdoc MAC option is mentioned under finding 19. |
| 12 | gap: next draft | A paragraph on ML-DSA signature size and `integrationConstraints` is new coverage. |
| 13 | applied with change | Section 3 now separates device-bound authenticators from synced passkeys. Synced passkeys are described in the credential manager's product or service record. The NIST SP 800-63B-4 AAL rule is stated. Section 6, 8.3, 12.2 and Annex A are made consistent: hardware authenticators are device models under IoT Device Estate now, with an extension in the future devices document. The text says "many", not "most", consumer passkeys are synced, because no source was found for "most". Confirmed against NIST SP 800-63B-4. |
| 14 | applied | Purpose and section 11 now give the wallet deadline of 24 December 2026 and the three acceptance duties: Article 5f(1), public sector, with no separate deadline; Article 5f(2), private relying parties required to use strong user authentication, other than micro and small enterprises, at the user's request, 36 months, which is 24 December 2027; Article 5f(3), very large online platforms, at the user's request. Confirmed against the consolidated text of Regulation (EU) No 910/2014 on EUR-Lex and against Implementing Regulation (EU) 2024/2981 (OJ 4 December 2024, in force on the twentieth day). **Author to check:** only 2024/2981 (Article 5c(6)) was opened. That the Article 5a(23) acts entered into force on the same day (24 December 2024) rests on the review's sources. The consolidated text consulted is dated 18 October 2024, so check for any later amendment. |
| 15 | gap: next draft | HAIP 1.0, FAPI 2.0 and the ARF are new coverage. |
| 16 | applied | The Kerberos row now says PKINIT needs post-quantum signatures (CMS and X.509) and post-quantum key establishment, and refers to the PKI and trust services document. Confirmed against RFC 4556 (signed AuthPack, signed KDC reply). |
| 17 | applied | Section 9 now says the result is indeterminate through 31 December 2035 and disallowed after that date whatever the strength, and covers names that do not bind the curve. Checked against Publication 2, 10.3. |
| 18 | gap: next draft | "No post-quantum profile" is correct. Mentioning the individual XML Security URI draft is new coverage. |
| 19 | applied with change | ISO/IEC 18013-5:2021 is cited, with a second edition in preparation. Device authentication is now a COSE signature or an ECDH-derived MAC. Confirmed against the ISO catalogue (DIS edition 2, stage 40.60, 27 March 2026) and the text of ISO/IEC 18013-5:2021 (DeviceAuth is a signature or a MAC; the MAC key comes from ECKA-DH). ISO/IEC 18013-7 is not added (gap: next draft). |
| 20 | applied | "NIST SP 800-63-4, Digital Identity Guidelines (July 2025)" is cited, with the AAL3 rule for non-exportable keys. Confirmed on NIST CSRC (published 31 July 2025, supersedes SP 800-63-3). |
| 21 | applied with change | WebAuthn Level 3 is cited as a W3C Recommendation of 25 August 2026, with the dated URL. The unsupported claim "support is starting" is replaced with "each product record states whether it supports them", instead of asserting that no support exists, which could not be confirmed either way. Confirmed on the W3C TR page. |
| 22 | applied | Open work item 1 and 10.1 now ask for the blocker to be re-stated, not removed. The text notes that the example runs on OpenJDK 21 and that ML-DSA arrived in JDK 24 (JEP 497). The Keycloak issue tracker is named as the roadmap context, without a URL. Confirmed: JEP 497 (release 24). OpenJDK 21 in the example comes from Publication 2, 5.1 and 5.2. |
| 23 | gap: next draft | DPoP, mTLS, `private_key_jwt`, JAR and Token Status List are new coverage. |
| 24 | gap: next draft | OpenID Federation and the FIDO Metadata Service are new coverage. |
| 25 | gap: next draft | The status of OpenID4VCI and OpenID4VP is new information, and the row is not wrong. The review also did not confirm the Final status directly. |
| 26 | applied | 8.2 now notes that ID4 needs a context kind that Publication 2, 12.4, does not have, and proposes `key-publication` (endpoint form). It is added to 12.2. Annex A clarifies that the endpoint is an interface and the pointer refers to it. Checked against Publication 2, 12.4. |
| 27 | applied | 8.1 adds Procurement, which the Keycloak product record conforms to (Publication 3, Annex D), and completes the description of PQC Migration Extended (key management and storage). Checked against Publication 2, 8.2, and Publication 3, Annex D. |
| 28 | applied | The 12.1 citations now give positions 18, 3, 28 with 12.4 `pqc-migration#R2`, 27, 8 and 48. Checked against the Publication 2 positions list. |
| 29 | gap: next draft | The dependency on national eID cards for onboarding is new coverage. The scope statement is not wrong. |
| 30 | gap: next draft | The policy default for missing relying-party records and the JWKS `kty` failure mode are new coverage. |

## Changes under the brief that are not report findings

| Brief item | Decision | Reason |
|---|---|---|
| 3 (R2-nn citations) | applied | R2-32 is the only R2-nn citation in the document. It is handled under finding 4. |
| 4 (registry check) | applied | Section 5: protocols are named from the list in Publication 2, Annex C.2, which already has `OIDC`, `SAML` and `OAuth 2.0`. The others are recorded as `other` with a pointer to their specification and can be proposed for the list. The registry covers algorithms and curves only. Open work item 6 is rewritten to match. |

## Counts

applied 12 · applied with change 7 · deferred: methodology decision 1 · gap: next draft 10 · not confirmed 0 · rejected 0 (total 30).

## For the author to check

- Finding 8: whether ID3 should be a MUST with a grace period, as now written, or stay at SHOULD. The grace-period end date also needs setting.
- Finding 14: the entry into force of the Article 5a(23) implementing acts (only 2024/2981 was opened), and whether the eIDAS text has been amended since the consolidated version of 18 October 2024.
- Finding 3: the RFC number for SD-JWT VC, if it is published before circulation.
- Finding 9 (deferred): sections 7, 8.2 and 9 depend on the pending decision on several lifetimes per interface.

## Sources used to confirm facts

- RFC 9864, Fully-Specified Algorithms for JOSE and COSE: https://www.rfc-editor.org/rfc/rfc9864.html
- Datatracker, draft-ietf-jose-pq-composite-sigs: https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/
- Datatracker, draft-ietf-oauth-sd-jwt-vc: https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/
- RFC Editor, RFC 9901: https://www.rfc-editor.org/info/rfc9901
- EUR-Lex, Regulation (EU) No 910/2014, consolidated text (Articles 5a(1), 5f(1) to 5f(3)): https://eur-lex.europa.eu/eli/reg/2014/910/en/cons
- EUR-Lex, Implementing Regulation (EU) 2024/2981: https://eur-lex.europa.eu/eli/reg_impl/2024/2981/oj/eng/pdf
- NIST CSRC, SP 800-63-4: https://csrc.nist.gov/pubs/sp/800/63/4/final
- NIST SP 800-63B-4: https://pages.nist.gov/800-63-4/sp800-63b.html
- W3C TR, Web Authentication (Level 4 FPWD page, which links the Level 3 Recommendation): https://www.w3.org/TR/webauthn/
- ISO, ISO/IEC DIS 18013-5 edition 2: https://www.iso.org/standard/91081.html
- ISO/IEC 18013-5:2021 text: https://law.resource.org/pub/us/cfr/ibr/inc/iec/iec.18013-5.2021.pdf
- RFC 4556, PKINIT: https://www.rfc-editor.org/rfc/rfc4556
- RFC 7519, JWT: https://rfc-editor.org/rfc/rfc7519
- OpenID Connect Dynamic Client Registration 1.0: https://openid.net/specs/openid-connect-registration-1_0-36.txt
- JEP 497: https://openjdk.org/jeps/497
- Release 1: Publication 2 (5.1, 5.2, 7.4, 8.2, 10.3, 10.4, 12.4, positions list, Annex C) and Publication 3 (Annex D).
