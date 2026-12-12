CBOM Profiles — Application domain: Identity
============================================

Working Draft 0.1 · Dec 12, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of identity: identity providers and federation, the authenticators people use to sign in, digital identity wallets and the credentials they hold, and the relying parties that check them. It is written for readers outside the working group: vendors of identity and access management products, operators of identity providers, wallet providers and credential issuers, relying parties, and the bodies that supervise trust frameworks.

Identity is a domain of its own for four reasons:

-   A signed artefact outlives the session that produced it. An access token lives for minutes, but a credential in a wallet or a signed attestation is checked for months or years. The signature algorithm that protects it, and whether that algorithm can be replaced, matter more than the TLS session that carried it.

-   One issuer key is checked by many verifiers. An identity provider can move to a new signature algorithm only when the relying parties that check its tokens can verify the new algorithm. The issuer's own capability is not enough.

-   Identity uses its own algorithm names. JOSE and COSE identifiers such as `RS256`, `ES256` and `EdDSA` are what an identity product discloses. Some of them do not say how long the key is, which is exactly the case that the classification set now reports as indeterminate (R2-32).

-   Regulation is arriving now. Member States must offer European Digital Identity Wallets by the end of 2026, and regulated relying parties must accept them afterwards. Post-quantum signatures for JOSE and COSE were standardised in 2026.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **identity providers and federation**: OpenID Connect, OAuth 2.0 and SAML, for workforce and customer identity;

-   **authenticators**: FIDO passkeys and security keys, smart cards, and the platform authenticators built into phones and computers;

-   **digital identity wallets and verifiable credentials**: the European Digital Identity Wallet, SD-JWT verifiable credentials and ISO/IEC 18013-5 mobile documents, with the services that issue them;

-   **relying parties**: the services that verify tokens, assertions and credentials.

Electronic passport chips and national identity cards, and the matching of biometric data, are out of scope for a first version. The certificate authorities and trust service providers behind identity systems are covered by the proposed PKI and trust services document, which this draft refers to.

The readers are:

| Reader | What they decide |
|---|---|
| Vendors of identity and access management products | What to disclose about token signing, federation and key storage |
| Operators of identity providers | When to move token signing to a new algorithm, and which relying parties must move first |
| Wallet providers and credential issuers | Which algorithms to issue under, and how holders' keys can be replaced |
| Relying parties | Whether they can verify the algorithms their issuers will move to |
| Supervisory bodies and trust framework operators | Whether a wallet, issuer or relying party meets the framework's cryptographic requirements |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar identity products can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. For an identity provider, the interfaces include the endpoint that issues tokens, the endpoint that publishes the keys that verify them, the federation link to another identity provider, the administration interface, and the store that holds the signing keys. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library that implements them.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to identity.

3. What is different about cryptography in identity
----------------------------------------------------

**Signatures outlive sessions.** The cryptography that matters most in identity is the signature on what the identity system issues: a token, an assertion, a credential or an attestation. How long each one stays valid decides how long its signature must resist forgery. The baseline already records this: `intrinsicData` states that an interface carries credentials, tokens or keys for the product's own operation, and `credentialLifetime` states how long they stay valid. In identity these two attributes carry the decision. A short-lived token can move to a new algorithm at the next key rotation. A credential issued for several years ties the issuer to its algorithm for that long, or forces it to reissue.

**Forgery matters more than harvest-now-decrypt-later.** An adversary who records a signed token cannot use a future quantum computer to read anything that was not already visible. The risk is that the adversary can forge new tokens or credentials once the signature algorithm is broken. The exception is the personal data that identity systems carry, which can stay sensitive for a lifetime and is protected by key establishment like any other data.

**One key, many verifiers.** An identity provider publishes the keys that verify its tokens, and every relying party checks them. A wallet credential is checked by every verifier the holder visits. The issuer cannot switch to a new algorithm until its verifiers can verify it, unless it signs with both for a while. PQC Migration Extended already asks, for the entity-authentication and non-repudiation purposes, who must verify a signature (`verifierPopulation`) and in which trust domain (`trustDomain`). Hybrid and composite signatures for JOSE and COSE are being standardised, and give issuers a way to serve old and new verifiers at once.

**Names do not always bind the key.** `ES256` names the P-256 curve, so its strength follows from the name. `RS256` names RSA with SHA-256 but not the key size, which can be 2048 bits or more. Since R2-32 the classification set gives such a name no strength, and the algorithm-transition policy reports the finding as indeterminate unless every possible strength gives the same status. A record avoids this by stating the key size, for example `RSA-2048`, or by naming the curve.

**Keys are bound to devices.** A passkey's private key lives in an authenticator, and a wallet's holder key often lives in a secure element or a remote secure device. Whether those keys and their algorithms can be replaced decides whether a fleet of authenticators or wallets can migrate in place. That is the decision IoT Device Estate was written for, and the change core records whether keys can be replaced (`keyReplaceable`).

**Keys are published, not shipped.** Verification keys are distributed through metadata: JSON Web Key Sets, SAML metadata, and the trust lists of a wallet framework. A new algorithm reaches verifiers through that metadata. A deployment record can point to where the keys are published, so that a policy can compare what the issuer signs with and what it publishes.

4. Identity in the methodology's terms
--------------------------------------

| Identity term | Methodology term |
|---|---|
| An identity provider product, such as Keycloak | A product record, written by the vendor or the project |
| An identity provider as one operator runs it | Deployment records, configured and observed |
| A managed identity service | A service record under Service Disclosure |
| An authenticator model or a wallet app | A product record; for a hardware authenticator, a device model under IoT Device Estate |
| A credential issuer | A service record of the issuing service |
| A relying party | A deployment or service record whose interfaces verify tokens or credentials |
| A federation or a wallet ecosystem | Read through each participant's own records, as a payment scheme is |

No record describes a federation as a whole. Each participant describes its own interfaces, and a policy reads several records together. This follows the Release 1 position that records are joined, not merged.

5. Protocols and their cryptography
-----------------------------------

| Protocol or format | Where the cryptography sits | Typical algorithms today | Post-quantum status |
|---|---|---|---|
| OpenID Connect and OAuth 2.0 | JWS signatures on ID tokens, access tokens and client assertions; TLS on every endpoint | `RS256`, `PS256`, `ES256`, `EdDSA` | ML-DSA identifiers for JOSE are standardised (RFC 9964, May 2026). Composite signatures are an Internet-Draft |
| SAML 2.0 | XML Signature on assertions and metadata; optional XML Encryption | RSA with SHA-256 | No post-quantum profile |
| FIDO2 and WebAuthn | COSE signatures by the authenticator; attestation certificates | `ES256`, `EdDSA`, `RS256` | ML-DSA identifiers for COSE are standardised (RFC 9964). Support in authenticators and platforms is starting |
| SD-JWT verifiable credentials | JWS signature by the issuer; key binding signature by the holder | `ES256` | Follows JOSE. The SD-JWT VC specification is with the IESG |
| ISO/IEC 18013-5 mobile documents | COSE signatures by the issuer and by the device | ECDSA on P-256 and other curves | Follows COSE |
| OpenID for Verifiable Credential Issuance and Presentations | TLS, and the signatures of the credential formats above | As above | Follows the credential format |
| Kerberos | Symmetric encryption of tickets; PKINIT for certificate-based sign-in | AES; RSA or ECDH in PKINIT | Symmetric parts are unaffected. PKINIT needs a post-quantum key establishment |
| Smart cards and PIV | On-card signatures and key establishment through PKCS\#11 or APDUs | RSA, ECDSA, ECDH | Depends on the card and its middleware |

JWS, JWE, COSE, SAML, WebAuthn, SD-JWT VC, mdoc, OpenID4VCI and OpenID4VP are candidates for the working group's list of protocol names. They have to be checked against the CycloneDX cryptography registry first.

6. Identity use cases
---------------------

| Use case | Decision | Records read |
|---|---|---|
| Token signing migration | When an identity provider can sign tokens with a post-quantum algorithm, and which relying parties must be able to verify first | The identity provider's product and deployment records; each relying party's record |
| Wallet ecosystem readiness | Whether issuers, wallets and verifiers in one framework can move together | Each participant's records; the framework's trust list as context |
| Procurement of an identity product or service | Whether the product can change its signing algorithm, how keys are stored and replaced, and what is on its roadmap | The vendor's product or service record |
| Authenticator fleet | Which authenticator models can take a new algorithm, and which must be replaced | Product records of each authenticator model, under IoT Device Estate |

7. Records across the life of an identity system
------------------------------------------------

A vendor publishes a product record for each release of an identity product. It states what each interface can do: the signing algorithms it supports, whether new algorithms can be enabled by configuration or need a new release, and where the signing keys are stored.

An operator writes a configured record for each deployment. It states the algorithms each realm or tenant actually signs with, the lifetime of the tokens it issues, and where it publishes its verification keys. When the operator rotates a signing key to a new algorithm, it writes a new configured record. The earlier record is kept, because credentials signed under it may still be valid.

An observed record states what a verifier or a scanner saw: the algorithms in the published key set and in a sample of tokens. Comparing the configured and the observed record shows, for example, that a client is still issued tokens under an older algorithm.

A credential issuer states, for each credential type, the signature algorithm and the validity period. Together these give the date until which the issuer's current algorithm must remain verifiable.

8. Profiles identity relies on
------------------------------

### 8.1 Release 1 profiles

-   **Interface Disclosure Baseline.** `intrinsicData` and `credentialLifetime` at MAY. An identity profile raises both on every interface that issues tokens or credentials.

-   **PQC Migration and PQC Migration Extended.** Capability per purpose, what blocks it, and whether old and new algorithms can run side by side. Extended adds `verifierPopulation` and `trustDomain` for the signing purposes, which is the one-key-many-verifiers problem in section 3.

-   **Deployment Disclosure and Service Disclosure.** For an operator's identity provider and for a managed identity service.

-   **IoT Device Estate.** For hardware authenticators, as device models.

### 8.2 Identity provider profile (proposed)

A profile for identity providers would extend PQC Migration Extended and add these rules on every interface that issues tokens, assertions or credentials:

| Rule (proposed) | Requirement | Level |
|---|---|---|
| ID1 | `intrinsicData`, raised from MAY | MUST |
| ID2 | `credentialLifetime`, raised from MAY | MUST |
| ID3 | `verifierPopulation` and `trustDomain` for entity authentication and non-repudiation, raised from SHOULD | MUST |
| ID4 | A context pointer to where the verification keys are published, such as a JWKS endpoint or a trust list | MUST at `configured` |
| ID5 | Each signing algorithm named with its parameter, for example `RSA-2048` rather than `RS256` alone, or the key size stated | SHOULD |

ID5 is a SHOULD because many products report JOSE names as configured. A profile cannot require a fact that products do not yet expose, but it can ask for it and let a policy report the gap.

### 8.3 Wallets and authenticators

Wallet apps with a secure element and hardware authenticators are devices. Their needs, such as the holder key's algorithm and whether the key can be replaced, belong in the proposed future devices document, beside the medical device, payment card and automotive extensions.

9. Policies in identity
-----------------------

-   **Algorithm transition** applies as in the other domains. For JOSE names that do not bind the key size, the result is indeterminate until 2035 unless the record states the size.

-   **Verifier readiness (proposed).** An issuer can switch its signing algorithm when every verifier in its population can verify the new algorithm. The edge posture policy compares the two ends of one connection. Verifier readiness would compare one issuer with many verifiers, reading the issuer's record and each relying party's record. It would report, for each relying party, whether it is ready, not ready or unknown.

-   **Credential horizon (proposed).** For each credential type, the issue date plus `credentialLifetime` gives the last date on which a signature must still be trusted. A policy can report credential types whose horizon runs past the date its schedule disallows the signature algorithm.

10. Worked examples
-------------------

### 10.1 Keycloak token signing (from the published records)

The published Keycloak records already contain the token-signing case. The product record states that ML-DSA token signing is committed for a later release and blocked by a standard. The roadmap context it points to names the JOSE specification for ML-DSA as an Internet-Draft. That specification was published as RFC 9964 in May 2026, so the stated blocker is out of date. The finding shows why a roadmap is a context pointer and not a fact in the CBOM: the vendor updates the roadmap, and the product record stays valid. The readiness-gap result already reports token signing as not capable. An identity draft example would add a relying party's record and show verifier readiness.

### 10.2 A wallet ecosystem (proposed)

A worked example built from the open-source reference implementation of the European Digital Identity Wallet would describe an issuer, a wallet and a verifier, each in its own record. It would show how the holder key in the wallet, the issuer's signing key and the verifier's accepted algorithms combine.

### 10.3 A hardware authenticator (proposed)

An illustrative security key, described as a device model under IoT Device Estate, would show whether its attestation key and its credential algorithms can be replaced, and what the fleet owner must do if they cannot.

11. Standards and regulation
----------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| Regulation (EU) 2024/1183 (European Digital Identity Framework) and its implementing acts | Member States must offer wallets by the end of 2026, and regulated relying parties must accept them afterwards. The implementing acts set the protocols and certification requirements. Wallet, issuer and relying-party records supply the algorithms in use and whether they can change | The certification of the wallet and the framework's governance |
| RFC 9964, ML-DSA for JOSE and COSE (May 2026) | Algorithm identifiers that an identity record can name for post-quantum signatures | Whether a product implements them, which the record states |
| JOSE and COSE composite signatures (Internet-Draft) | Identifiers for signatures that combine ML-DSA with ECDSA or EdDSA, for issuers that must serve old and new verifiers | — |
| W3C WebAuthn and the FIDO2 specifications | The algorithms an authenticator can use, identified by COSE numbers | Certification by the FIDO Alliance |
| SD-JWT VC (Internet-Draft with the IESG) and ISO/IEC 18013-5 | The credential formats whose signatures an issuer record describes | — |
| NIST SP 800-63, Digital Identity Guidelines | Authenticator and federation assurance levels, which depend on the cryptography a record states | The assurance assessment |
| NIS2, through national transposition | Identity providers are often part of a covered entity's critical services. The cryptography policy questions of the regulatory sufficiency register apply | The entity's policies |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2 |
| Records cite each other by link and digest, and are joined, not merged. | Publication 2 |
| A roadmap is a context pointer, so a changed date does not force a new CBOM. | Publication 2 |
| The baseline defines `intrinsicData` and `credentialLifetime` at MAY. | Publication 2 |
| PQC Migration Extended asks for `verifierPopulation` and `trustDomain` on the signing purposes. | Publication 2 |
| A name that does not bind its key size or curve has no strength in the classification set. | Publication 2, position 48 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| In identity, the signature on what the system issues comes first, and its lifetime decides how long the signature must resist forgery. | 3 |
| An identity provider profile extends PQC Migration Extended and raises `intrinsicData`, `credentialLifetime`, `verifierPopulation` and `trustDomain` to MUST on issuing interfaces. | 8.2 |
| A federation or wallet ecosystem is read through each participant's records. | 4 |
| Wallets with a secure element and hardware authenticators belong in the future devices document. | 8.3 |
| A verifier readiness policy compares one issuer with its verifiers. | 9 |

### 12.3 Open work

1.  Update the Keycloak roadmap context: RFC 9964 is published, so ML-DSA token signing is no longer blocked by a standard. Regenerate the examples and results that depend on it.

2.  Write a relying party's record for the Keycloak example and draft the verifier readiness policy.

3.  Draft the identity provider profile (8.2) as a rules file.

4.  Build the wallet ecosystem example from the reference implementation (10.2).

5.  Add the European Digital Identity Framework and its implementing acts to the regulatory sufficiency register.

6.  Check the proposed protocol names (chapter 5) against the CycloneDX cryptography registry.

Annex A. Identity terms and methodology terms
---------------------------------------------

| Identity term | Methodology term |
|---|---|
| Identity provider, authorisation server, issuer | A product, or a service when it is managed |
| Relying party, verifier, client | A deployment or service whose interfaces verify |
| Signing key, JWKS, metadata | Keys in a storage interface; their publication as a context pointer |
| Token, assertion, credential, attestation | Data an interface carries for the product's own operation (`intrinsicData`) |
| Token or credential validity | `credentialLifetime` |
| Authenticator, wallet secure element | A device model under IoT Device Estate |
| Key rotation | A new configured record |
| Trust framework, trust list | Context for the participants' records |

Sources: [Regulation (EU) 2024/1183](https://eur-lex.europa.eu/eli/reg/2024/1183/oj); [RFC 9964, ML-DSA for JOSE and COSE](https://www.rfc-editor.org/info/rfc9964); [JOSE and COSE composite signatures](https://datatracker.ietf.org/doc/draft-ietf-jose-pq-composite-sigs/); [SD-JWT VC](https://datatracker.ietf.org/doc/draft-ietf-oauth-sd-jwt-vc/); [W3C Web Authentication](https://www.w3.org/TR/webauthn/); [NIST SP 800-63](https://pages.nist.gov/800-63-4/).
