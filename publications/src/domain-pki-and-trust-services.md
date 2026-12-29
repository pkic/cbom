CBOM Profiles — Application domain: PKI and trust services
==========================================================

Working Draft 0.1 · Dec 29, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of public key infrastructure and trust services: certificate authorities, qualified trust service providers, timestamping and validation services, code signing, and the certificate lifecycle management products that organisations use to run their own PKI. It is written for readers outside the working group: CA operators and trust service providers, vendors of PKI and certificate lifecycle products, relying parties and the operators of root programs, conformity assessment bodies and supervisory bodies.

PKI is a domain of its own for four reasons:

-   It is the PKI Consortium's home ground. Most of the Consortium's members build, run or audit these products and services. The worked examples and the reviewers are close at hand.

-   A CA key signs for the lifetime of everything below it. A root key stays in service for decades, and every certificate issued under it depends on its algorithm. The algorithm at each level of a hierarchy, and whether it can be replaced, decides the order in which the hierarchy can migrate.

-   Trust is distributed separately from issuance. A CA can move to a new algorithm only when relying parties trust a root or a cross-certificate that uses it. Root stores and trust lists decide when that happens, not the CA.

-   The rules are already audited. The CA/Browser Forum requirements, the ETSI standards for trust service providers and the eIDAS conformity assessment all say which algorithms a CA may use. A CBOM supplies those facts in a form that a tool can check.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **public and private certificate authorities**, from the root to the issuing CA, for TLS, S/MIME, code signing, document signing and device identity;

-   **qualified trust service providers** under eIDAS: qualified certificates, qualified timestamps, validation and preservation services, and the management of remote qualified electronic signature and seal creation devices;

-   **code signing services** and the timestamps that keep a code signature valid after its certificate expires;

-   **certificate lifecycle management products** and the protocols they use to request and renew certificates: ACME, EST, SCEP and CMP.

The identity systems that consume certificates are covered by the identity document. The HSMs that hold CA keys are covered by the HSM and key management document. This draft cites both.

The readers are:

| Reader | What they decide |
|---|---|
| CA operators and trust service providers | When each level of a hierarchy moves to a new algorithm, and what to disclose to auditors and relying parties |
| Vendors of PKI and certificate lifecycle products | What their products can issue, sign and validate, and what to disclose about it |
| Relying parties and root program operators | When a new root or cross-certificate can be trusted, and which algorithms they accept |
| Conformity assessment bodies and supervisory bodies | Whether a CA's disclosed cryptography matches its policy and the requirements it is audited against |
| Organisations that run their own PKI | Which internal CAs and certificate profiles must change, and in which order |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar CA products can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable for a root, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. For a CA, the interfaces include the endpoint that receives certificate requests, the OCSP responder, the endpoint that publishes revocation lists, the administration interface, and the store in which the CA's signing key is held. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library that implements them.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to PKI.

3. What is different about cryptography in PKI
----------------------------------------------

**The hierarchy sets the order.** A root signs intermediate CAs, and an intermediate signs end-entity certificates. Each signature depends on the algorithm of the key above it. A hierarchy can migrate to post-quantum signatures by four main routes. The first is a new root that uses ML-DSA alone, under which new intermediates are created. The second is composite certificates (RFC 10073), which carry an ML-DSA signature and a traditional signature together. The third is parallel hierarchies, in which each subject holds a traditional certificate and an ML-DSA certificate side by side. The fourth is related certificates (RFC 9763), in which a post-quantum certificate is linked to a traditional certificate of the same subject. The S/MIME Baseline Requirements allow only the first form: their post-quantum certificates use ML-DSA or ML-KEM alone, without a traditional algorithm. A cross-certificate from the old root to the new root lets relying parties that support the new algorithm, but do not yet trust the new root, build a path. It does not help relying parties that cannot verify the new algorithm. A path through a traditional cross-certificate is also only as strong as the traditional signature on it. The HSM and key management document records which key protects which with `protectedBy`. The same idea, applied to certificates, records which CA certifies which.

**The trust context decides which routes are open.** The four routes are open to a private PKI, to S/MIME and to qualified trust services under eIDAS, within the rules of each. They are not open to publicly trusted TLS today. The CA/Browser Forum TLS Baseline Requirements (version 2.3.2, ballot SC105) permit only RSA keys and ECDSA keys on the P-256, P-384 and P-521 curves. Chrome will not add traditional X.509 certificates that carry post-quantum algorithms to the Chrome Root Store. Its Quantum-resistant Root Program Policy, version 1.0.0 of 4 December 2026, admits only Merkle Tree Certificates to a separate quantum-resistant root store, which Chrome plans to open to more CAs from the third quarter of 2027. Mozilla has said that it considers Merkle Tree Certificates the right path for web authentication. The same algorithm can therefore be a valid choice for a CA in one trust context and unavailable to a CA in another. This draft proposes that a CA record states which trust context the CA serves: private, S/MIME, qualified trust service or publicly trusted TLS (12.3).

**Roots outlive algorithms.** A root certificate is often valid for twenty years or more, but the major root programs now limit how long they trust it. Chrome removes a root from its root store 15 years after the root's key material was generated (Chrome Root Program Policy, version 1.8). Mozilla removes a root's websites trust bit at 15 years and sets a date after which it is distrusted for S/MIME at 18 years. Each public root therefore has a known replacement date, and that date is the natural point to change its algorithm. A root created today with a traditional algorithm is likely to outlast that algorithm. The choice of algorithm for a new root, and the plan for replacing an old one, are the longest-running decisions in a PKI.

**Trust is distributed by others.** A CA cannot make relying parties trust a new root. Browser and operating system root programs, the European trust lists and an organisation's own device management decide which roots are trusted. The policy of each root program decides which algorithms it accepts. A CBOM records what the CA does. Whether relying parties trust it is context, recorded outside the CBOM.

**Certificates are not the only signed artefacts.** A CA also signs revocation lists and OCSP responses. A trust service signs timestamps, validation reports and evidence records. A code signing service signs software. Each of these must stay verifiable for as long as someone relies on it. A timestamp on a signed contract may need to be verified decades later. How long a signature, timestamp or evidence record must stay verifiable is a property of the signed data, not of a credential. The baseline's `credentialLifetime` does not record it, because that attribute records how long a credential, key or token carried by an interface stays valid. The relying party states the archive period, in the same way that an operator states the confidentiality lifetime of its data in its data register (Publication 2, position 26). The trust service's record states the algorithms it signs and renews with. Release 1 has no attribute for the archive period. The working group decided on 12 December 2026 that it belongs in the data register, as a verification-lifetime band beside the confidentiality band of position 26, not in a CBOM attribute (question register, R2-40).

**Code signing is the update path of everyone else.** The algorithm that signs software decides which algorithm devices must use to verify it. The change core requires the signature algorithm that verifies an update on every interface that delivers updates (`change-core#I19`, `updateVerificationAlgorithm`, MUST), and asks whether that algorithm can be replaced (`change-core#I20`, `verifierReplaceable`, SHOULD). Both rules come from Publication 2, position 46. The code signing service is the other end of that interface.

**Requirements already exist.** The CA/Browser Forum's Baseline Requirements say which algorithms and key sizes a publicly trusted CA may use. The S/MIME Baseline Requirements were amended in 2025 to allow ML-DSA and ML-KEM. Two draft ballots to allow ML-DSA in TLS certificates were under discussion in 2026, one limited to ML-DSA-87 and one allowing all three parameter sets; no ballot had been adopted by December 2026, and members had raised the load that larger signatures put on Certificate Transparency logs. Ballot SC-106, which would have allowed post-quantum keys in TLS server certificates, was closed without being adopted on 21 October 2026. Outside the Web PKI, Chrome announced ML-DSA trust anchors for private PKI in TLS 1.3 from Chrome 150. ETSI EN 319 411 and the eIDAS implementing acts set requirements for qualified trust service providers. Each requirement is a policy that a CBOM's facts can be checked against.

4. PKI in the methodology's terms
---------------------------------

| PKI term | Methodology term |
|---|---|
| A CA product or a certificate lifecycle management product | A product record, written by the vendor or the project |
| A CA as one operator runs it | Deployment records, configured and observed |
| A trust service, such as a qualified timestamp service | A service record under Service Disclosure |
| A CA hierarchy | A system record that cites the record of each CA in it |
| A CA's signing key | A storage interface, citing the HSM record where the key is held |
| A root program or a trust list | Context for the records, not a record |
| A certificate profile | Facts on the storage interface of the CA key that signs it: the signature algorithm, the key types the CA certifies, and the validity |

A hierarchy is a system because its parts are run together but described separately. The system record lists each CA, cites its record, and states which CA certifies which. A policy reads the system record to find the order in which the hierarchy must move. Release 1 lets a system record cite only the product records of its components. A hierarchy record that cites an operator's configured CA records therefore needs a new position, which chapter 12.2 proposes.

The interfaces of a CA map to the `interfaceType` vocabulary as follows. The endpoints that receive certificate requests (ACME, EST, CMP and SCEP), the OCSP responder and the CRL distribution point are `service` interfaces, and each of them states its own transport and request-signature cryptography. The store that holds a CA key is a `storage` interface. The CA's signature is produced there, although it is delivered over several service interfaces, so the signature algorithm, the key types the CA certifies and the validity are stated on the storage interface.

5. Protocols and their cryptography
-----------------------------------

| Protocol or format | Where the cryptography sits | Post-quantum status |
|---|---|---|
| X.509 certificates and CRLs | The CA's signature on each certificate and CRL; the subject's public key | ML-DSA in X.509 is RFC 9881 (October 2025). SLH-DSA in X.509 is RFC 9909, and ML-KEM public keys in certificates are RFC 9935. Composite ML-DSA is RFC 10073 |
| OCSP | The responder's signature on each response | Follows the certificate algorithms |
| ACME, EST, SCEP, CMP | TLS on the transport; the requester's signature on the certificate request; in CMP, signatures on protocol messages | The transport follows TLS. The request signature follows the key being certified. An ML-KEM key cannot sign its own request, so it needs another proof of possession, which CMP provides |
| Timestamping (RFC 3161) | The timestamp authority's signature on each token; the hash in ESSCertIDv2 that binds the token to the authority's certificate | Follows CMS signatures. RFC 5816 adds ESSCertIDv2, so that hash need not be SHA-1 |
| CMS, CAdES, XAdES, PAdES | Signatures on documents and evidence | CMS has profiles for ML-DSA (RFC 9882), SLH-DSA (RFC 9814) and composite ML-DSA (RFC 10082), and for ML-KEM to establish content-encryption keys (RFC 9936). ETSI TS 119 312 V2.2.1 recommends SLH-DSA and pure ML-DSA for the ETSI signature formats, ML-DSA in a hybrid with a classical algorithm rather than alone |
| Certificate Transparency | Log signatures on certificate timestamps and tree heads | Under discussion, because post-quantum certificates and signatures are larger |
| Merkle Tree Certificates | A CA signs a tree head; the certificate is a proof of inclusion | Specified in the IETF PLANTS working group. Chrome's Quantum-resistant Root Program Policy v1.0.0 (4 December 2026) admits only Merkle Tree Certificates to its quantum-resistant root store |

The size of post-quantum signatures matters in PKI more than in most domains. A TLS handshake carries several certificates and signatures. For the Web PKI, Chrome will not add X.509 certificates with post-quantum algorithms to its root store. Its quantum-resistant root store accepts only Merkle Tree Certificates (Chapter 3). Private PKI and S/MIME are moving to ML-DSA in X.509 directly. A CBOM records which formats and algorithms each interface uses, so that both paths can be described.

EST, ACME, SCEP, CMP, OCSP and TSP (RFC 3161 timestamping) are on the working group's list of protocol names (Publication 2, Annex C.2), each with its defining document. The CycloneDX cryptography registry covers algorithms and curves only, so it does not decide protocol names.

6. PKI use cases
----------------

| Use case | Decision | Records read |
|---|---|---|
| Hierarchy migration | Which CA moves first, which new root or cross-certificate is needed, and what relying parties must trust before each step | The system record of the hierarchy and the record of each CA |
| Procurement of a CA or certificate lifecycle product | Whether the product can issue and validate post-quantum and composite certificates, and when | The vendor's product record |
| Conformity assessment | Whether a CA's disclosed algorithms, key sizes and validity periods match its certificate policy and the requirements it is audited against | The CA's deployment record and its certificate policy as context |
| Code signing readiness | Whether software signed today will verify on the devices that must install it, and whether those devices can verify a new algorithm | The code signing service's record and the device records' update verifier facts |
| Long-term validation | Whether timestamps and evidence records will stay verifiable for the archive period | The trust service's record, for the algorithms it signs and renews with. The archive period is a property of the signed data and is recorded in the data register (chapter 3) |

7. Records across the life of a CA
----------------------------------

A vendor publishes a product record for each release of a CA or certificate lifecycle product. It states, for each interface, the signature algorithms and key types the product can issue and validate, and whether a new algorithm can be enabled by configuration or needs a new release.

An operator writes a configured record for each CA it runs. It states the algorithm and key size of the CA's own key, the certificate profiles it issues, and the HSM in which the key is held. A key ceremony that creates a new CA key produces a new configured record. A key rollover produces a new record and keeps the old one, because certificates issued under the old key stay valid until they expire.

A system record describes the hierarchy. When a cross-certificate is issued, the system record is reissued to show the new path. When an old root is withdrawn from root stores, the records do not change. The change is in the context: the root programs' lists.

An observed record states what a relying party or a scanner saw: the certificates and chains served, and the algorithms in them. Comparing the configured and observed records shows, for example, that a server still presents a chain through a retired intermediate.

8. Profiles PKI relies on
-------------------------

### 8.1 Release 1 profiles

-   **Interface Disclosure Baseline.** `credentialLifetime` at MAY (`interface-disclosure#I13`, Publication 2, position 27), and `integrityProtection` at MAY on storage interfaces (`interface-disclosure#I15`, Publication 2, position 47).

-   **PQC Migration and PQC Migration Extended.** Capability per purpose, what blocks it, whether old and new algorithms can run side by side, and, for the signing purposes, `verifierPopulation` and `trustDomain`.

-   **Change core.** The update verifier facts, for code signing.

-   **Deployment Disclosure, Service Disclosure and System Disclosure.** For CAs as operated, trust services, and hierarchies.

### 8.2 CA profile (proposed)

Each profile extends exactly one base profile (Publication 3, 16.2), and a derived profile may never widen the subject types or lifecycle stages that its base accepts (Publication 2, 6.8). PQC Migration Extended accepts only a product at `implemented`, so a profile derived from it cannot serve an operator's configured record. The proposal is therefore split into two profiles:

-   a **CA Product** profile, which would extend PQC Migration Extended and state what a CA product can issue and validate;

-   a **CA Deployment** profile, which would extend Deployment Disclosure and state what a CA as operated actually uses.

Rules CA1, CA2, CA3 and CA5 apply to the storage interface that holds each CA key, because the CA's signature is produced there (chapter 4).

| Rule (proposed) | Requirement | Level | Profile |
|---|---|---|---|
| CA1 | On the storage interface of each CA key, the signature algorithm of the key, named with its parameter set or key size. In CA Product, the signature algorithms the product can use | MUST | CA Product and CA Deployment |
| CA2 | On the same interface, the key types the CA certifies. In CA Product, the key types the product can certify | MUST | CA Product and CA Deployment |
| CA3 | On the same interface, the validity of the CA certificate, with `credentialLifetime` | MUST | CA Deployment |
| CA4 | Where the CA key is held, with `keysStoredIn`: a BOM-Link to an interface of the HSM record that the document cites, or one of the literals `none`, `out-of-band` or `product-managed` (PQC Migration Extended I8). CA Product inherits `pqc-migration-extended#I8` and raises it to MUST for the CA key store. CA Deployment does not inherit I8, because Deployment Disclosure extends the baseline, so it adds a rule that uses `keysStoredIn` with the same meaning and literals | MUST | CA Product and CA Deployment |
| CA5 | On the same interface, which post-quantum and hybrid forms the CA issues: pure, composite, parallel or related certificates, with the algorithm combinations. In CA Product, the forms the product can issue | SHOULD | CA Product and CA Deployment |
| CA6 | A pointer to the certificate policy and the certification practice statement. This is `deployment-disclosure#R4` (context kind `certificate-policy`), raised from MAY to MUST. The pointer is a URL and may carry a hash of the document | MUST | CA Deployment |
| CA7 | On each certificate request interface, the longest validity of the certificates it issues, with `credentialLifetime` | MUST | CA Deployment |

Two points were settled on 12 December 2026. First, `credentialLifetime` holds one ISO 8601 duration per interface (`interface-disclosure#I13`), defined as the longest lifetime of what the interface issues or accepts. The CA certificate's own validity is therefore stated on the storage interface of the CA key (CA3), and the longest validity of the certificates the CA issues is stated on each certificate request interface (CA7). Second, an auditor checks a particular version of a certificate policy or practice statement, so the `certificate-policy` pointer is a URL that may carry a hash of the document, which lets a reader check that the document has not changed since the record was written. Publication 2 uses the same kind for a certification practice statement in its Keycloak example (12.4), so one kind covers both documents.

### 8.3 Hierarchy system profile (proposed)

A system profile for a hierarchy would extend System Disclosure and require each CA in the hierarchy to be cited. Certification is a link from the issuer's key to the subject's key, carried by one certificate with one signature algorithm, so the profile would record it per certificate rather than per CA. It would add an attribute, for example `certifiedBy`, on the storage interface of each CA key. The attribute is a list with one entry for each CA certificate issued for that key, and each entry gives the issuer, the signature algorithm and the validity. A re-keyed CA, a re-issued CA certificate and a cross-certificate each add an entry. A policy can then compute the order of migration from the algorithm and validity of each certifying signature. The profile would also check that following `certifiedBy` never forms a cycle, as the HSM and key management document proposes for key hierarchies (its open work item 7). The profile depends on the proposed position in 12.2 that a system record may cite deployment records.

### 8.4 Code signing extension (proposed)

A code signing service shares its facts with the devices that verify its signatures. A small extension would require the signature algorithms the service can sign with, the timestamp service it uses, and the validity of its signing certificates. The device side is already covered by the change core's update verifier facts.

9. Policies in PKI
------------------

-   **Algorithm transition per level.** The algorithm-transition policy applies to each CA's key. A root and an issuing CA are evaluated against the same schedule, but the policy reports them by level, because they move at different times.

-   **Hierarchy order (proposed).** When the algorithm at one level is deprecated, the policy lists the CAs below it in the order in which they must move. The HSM and key management document proposes the same policy for key hierarchies.

    Chrome's rule on P-256 CA keys shows how the policy works. From 00:00 UTC on 15 March 2027, Chrome 164 and later block a TLS server certificate that chains to a root in the Chrome Root Store if any CA certificate in the chain has an ECDSA P-256 key. Roots, subordinate CAs and cross-certificates all count. Subscriber keys are not affected. On 2 December 2026, about 330 subordinate CA certificates and three roots in the Chrome Root Store had P-256 keys. A set of CA records in which each CA states its key algorithm is enough for the policy to find every affected hierarchy. The policy then lists the CAs that must be replaced, starting from the highest affected level, and the CAs below them that must be reissued.

-   **Root program readiness (proposed).** For a new root or cross-certificate, the policy reports which root programs and trust lists accept its algorithm, read from context the operator supplies.

-   **Requirements check (proposed).** A mechanical policy written from the CA/Browser Forum Baseline Requirements, or from ETSI EN 319 411 together with ETSI TS 119 312, to which EN 319 411-1 refers for algorithms and key sizes, compares a CA's disclosed algorithms, key sizes and validity periods with the requirements.

10. Worked examples
-------------------

### 10.1 An open-source CA (proposed first)

A product record of an open-source CA, written from its public source, would show what a CA product says about issuing and validating post-quantum and composite certificates. Candidates are EJBCA Community Edition, step-ca and Dogtag. The choice depends on which has post-quantum support in a released version, which is to be confirmed against each project's source.

### 10.2 An illustrative two-level hierarchy (proposed)

An illustrative hierarchy would be described as a system record citing a root and two issuing CAs, with an HSM record for the root key. A second variant would add a new ML-DSA root and a cross-certificate. The hierarchy order policy would then show which CA moves first.

11. Standards and regulation
----------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| CA/Browser Forum Baseline Requirements for TLS server certificates | The algorithms, key sizes and validity periods a publicly trusted CA may use. Two draft ballots to allow ML-DSA were under discussion in 2026; none adopted by December 2026 | Audits and root program decisions |
| CA/Browser Forum S/MIME Baseline Requirements | Since version 1.0.11 (2025), ML-DSA and ML-KEM are allowed in S/MIME certificates. A CA record states which it issues | — |
| CA/Browser Forum Code Signing Baseline Requirements | Algorithms, key protection and timestamping for code signing | — |
| RFC 9881 (ML-DSA in X.509) and RFC 10073 (composite ML-DSA) | The algorithm identifiers a CA record names | Whether a product implements them, which the record states |
| ETSI EN 319 401, EN 319 411-1 and -2, EN 319 421 | Requirements on trust service providers, CAs and timestamp authorities, including key management. For algorithms and key sizes, EN 319 411-1 refers to ETSI TS 119 312 (Cryptographic Suites) | The conformity assessment |
| ETSI TS 119 312 V2.2.1 (December 2026), Cryptographic Suites | The algorithms and key sizes for signatures and timestamps and, since this version, for confidentiality (ML-KEM, normally only in a hybrid). No new certificate may be issued for RSA keys of 1,900 to 2,999 bits, which include 2048-bit keys, after 31 December 2026, and certificates issued by then must expire by 31 December 2028. RSA keys below 3,000 bits shall not be used at all after 31 December 2028. ML-DSA (pure mode only), SLH-DSA (192- and 256-bit sets), and LMS and XMSS under conditions are listed as recommended. ML-DSA should be combined with a classical algorithm and not used alone, and ML-DSA-44 is for cases where the larger sets are not feasible. The suites are also published as a CycloneDX 1.7 CBOM (Annex C.3) | Which suite a trust service uses, which its record states |
| Regulation (EU) 910/2014 as amended by Regulation (EU) 2024/1183, and its implementing acts | Qualified trust services, qualified certificates and qualified timestamps, with reference standards set by implementing acts | Supervision and trusted lists |
| Root program policies (Chrome, Mozilla, Apple, Microsoft) | The algorithms each program accepts. Context for the root program readiness policy | The programs' decisions |
| CNSA 2.0 profile for certificates and CRLs (Internet-Draft, sent to the RFC Editor in November 2026) | The certificate profile for US national security systems | — |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2 |
| Records cite each other by link and digest, and are joined, not merged. | Publication 2 |
| A system record cites the product records of its components and lists every interface of each. | Publication 2, position 37 |
| The baseline defines `credentialLifetime` and `integrityProtection` at MAY. | Publication 2, positions 27 and 47 |
| The change core requires the update verification algorithm and asks whether it can be replaced. | Publication 2, position 46 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| A CA hierarchy is a system, and the system record states which CA certifies which. | 4, 8.3 |
| A system record may cite deployment records, so that an operator can describe a CA hierarchy it runs. System Disclosure P2 would then require every interface of each cited deployment record to be listed, as it does for a cited product record. The alternative is to describe a hierarchy as a set of deployment records that each cite their certifying CA. The working group decided on 12 December 2026 to allow a system record to cite deployment records, because a system is made of deployed instances. | 4, 8.3 |
| A CA Product profile extends PQC Migration Extended, and a CA Deployment profile extends Deployment Disclosure. Together they require each CA key's algorithm with its parameter set, the key types certified, the validity of the CA certificate and where the key is held. | 8.2 |
| Root programs and trust lists are context, not records. | 3, 4 |
| A requirements check, such as against the Baseline Requirements, is a policy. | 9 |
| A code signing service and the devices that verify it are described by matching facts. | 3, 8.4 |

### 12.3 Open work

1.  Choose the open-source CA for the first worked example (10.1) and build its record.

2.  Draft the CA Product and CA Deployment profiles (8.2) and the hierarchy system profile (8.3) as rules files.

3.  Draft the hierarchy order policy together with the HSM and key management document.

4.  Add the Baseline Requirements, the S/MIME and Code Signing Baseline Requirements and the ETSI trust service standards to the regulatory sufficiency register.

5.  Propose ACME, SCEP, CMP, OCSP and TSP for the list of protocol names in Publication 2, Annex C.2.

6.  Ask PKI Consortium members who operate CAs and trust services to review the draft.

7.  Add the trust context that a CA serves (private, S/MIME, qualified trust service or publicly trusted TLS) to the proposed CA profiles (8.2). Raised in issue #120.

8.  Decide whether a timestamp authority's record states the hash it uses in ESSCertIDv2 (RFC 5816). How long timestamps must stay verifiable stays in the relying party's data register (R2-40). Raised in issue #120.

Annex A. PKI terms and methodology terms
----------------------------------------

| PKI term | Methodology term |
|---|---|
| Certificate authority, timestamp authority | A product as built, or a deployment as run |
| Trust service | A service |
| Hierarchy | A system |
| CA key | A key held in a storage interface, citing its HSM |
| Certificate profile | Facts on the storage interface of the CA key that signs it |
| Certificate policy, certification practice statement | Context, by pointer |
| Key ceremony, key rollover | A new configured record |
| Cross-certificate | A further entry in the proposed `certifiedBy` list on the storage interface of the subject CA's key |
| Root store, trusted list | Context for the root program readiness policy |

Sources: [RFC 9881](https://www.rfc-editor.org/info/rfc9881); [SLH-DSA in X.509 (RFC 9909)](https://www.rfc-editor.org/info/rfc9909); [ML-KEM in X.509 (RFC 9935)](https://www.rfc-editor.org/info/rfc9935); [Composite ML-DSA for X.509 (RFC 10073)](https://www.rfc-editor.org/info/rfc10073); [ML-DSA in CMS (RFC 9882)](https://www.rfc-editor.org/info/rfc9882); [SLH-DSA in CMS (RFC 9814)](https://www.rfc-editor.org/info/rfc9814); [ML-KEM in CMS (RFC 9936)](https://www.rfc-editor.org/info/rfc9936); [Composite ML-DSA in CMS (RFC 10082)](https://www.rfc-editor.org/info/rfc10082); [Time-Stamp Protocol (RFC 3161)](https://www.rfc-editor.org/info/rfc3161); [ESSCertIDv2 update (RFC 5816)](https://www.rfc-editor.org/info/rfc5816); [Related certificates (RFC 9763)](https://www.rfc-editor.org/info/rfc9763); [CA/Browser Forum ballot SMC013](https://cabforum.org/2025/07/02/ballot-smc-013/); [CA/Browser Forum Server Certificate Working Group minutes, 21 May 2026](https://cabforum.org/2026/05/21/2026-05-21-minutes-of-the-server-certificate-working-group/); [Chrome, Cultivating a robust and efficient quantum-safe HTTPS](https://blog.google/security/cultivating-a-robust-and-efficient-quantum-safe-https/); [Regulation (EU) 2024/1183](https://eur-lex.europa.eu/eli/reg/2024/1183/oj); [Commission Implementing Regulation (EU) 2025/1567](https://eur-lex.europa.eu/eli/reg_impl/2025/1567/oj); [ETSI EN 319 411-1](https://cabforum.org/uploads/en_31941101v010202p.pdf); [ETSI TS 119 312 V2.2.1](https://www.etsi.org/deliver/etsi_ts/119300_119399/119312/02.02.01_60/ts_119312v020201p.pdf).
