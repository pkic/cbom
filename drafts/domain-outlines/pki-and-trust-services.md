# CBOM Profiles — Application domain: PKI and trust services (Outline)

> This outline has been drafted as Working Draft 0.1, in [`publications/src/domain-pki-and-trust-services.md`](../../publications/src/domain-pki-and-trust-services.md). The outline is kept as a record of the plan.

Outline · 12 December 2026 · Mike

## Purpose and sources

The document would cover the cryptography of public key infrastructure and trust services: certificate authorities, qualified trust service providers, timestamping and validation services, code signing, and the certificate lifecycle management products that organisations use to run their own PKI. It is written for readers outside the working group: CA operators and trust service providers, vendors of PKI and certificate lifecycle products, relying parties and browser root programs, conformity assessment bodies and supervisory bodies.

PKI is a domain of its own for four reasons:

- It is the PKI Consortium's home ground. Most members build, run or audit these products and services, so the worked examples and the reviewers are close at hand.
- A CA key signs for the lifetime of everything below it. A root key stays in service for decades, and every certificate it issues inherits its algorithm. The algorithm of each level, and whether it can be replaced, decides the order of a migration.
- Trust is distributed through root stores and trust lists. A CA can move to a new algorithm only when relying parties' root stores and trust lists carry the new root or a cross-certificate.
- The rules are already audited. CA/Browser Forum requirements, ETSI EN 319 411 and eIDAS conformity assessment check what algorithms a CA may use. A CBOM supplies those facts in a form a tool can check.

Candidate sources, to confirm before drafting: the CA/Browser Forum Baseline Requirements and Code Signing Baseline Requirements; ETSI EN 319 401, 319 411-1 and -2 and 319 421; Regulation (EU) 910/2014 as amended by Regulation (EU) 2024/1183, and its implementing acts on qualified certificates, validation and timestamps; the IETF documents on ML-DSA and composite certificates for X.509; the CNSA 2.0 profile for certificates and CRLs; WebTrust for CAs; and the PKI Consortium's PQC Capabilities Matrix and PKI Maturity Model.

## Proposed chapters

### 1. Scope and readers
- Public and private CAs, from root to issuing CA.
- Qualified trust service providers: qualified certificates, timestamps, validation and preservation, remote signature creation devices.
- Code signing services and their timestamping.
- Certificate lifecycle management products, including the protocols they use (ACME, EST, SCEP, CMP).
- Out of scope for a first version: the identity systems that consume certificates, which the identity document covers, and HSMs, which the HSM document covers.

### 2. CBOM profiles in brief
- The same short primer as the other domain documents.

### 3. What is different about cryptography in PKI
- A hierarchy: each level's key signs the level below, so the migration order follows the hierarchy. The HSM document's `protectedBy` chain is the model for keys; the same idea applies to certificates.
- Long-lived roots, and the choice between a new post-quantum root, a composite root and cross-certification.
- Revocation and validation data that must stay verifiable for the archive period of signed documents.
- Code signing: a signature on software must verify for as long as the software is installed, which links to the update verifier (change core I19, I20).

### 4. PKI in the methodology's terms
- A CA product or a certificate lifecycle product: a product record.
- A CA as one operator runs it: deployment records; a trust service: a service record.
- A hierarchy: a system record that cites the records of each CA in it.
- A root program or trust list: context, not a record.

### 5. Protocols and their cryptography
- Certificate issuance and management protocols: ACME, EST, SCEP, CMP.
- Status and validation: OCSP, CRLs, validation services.
- Timestamping (RFC 3161) and long-term signature formats (CAdES, XAdES, PAdES).
- The post-quantum status of each: ML-DSA and composite signatures in X.509, and SLH-DSA for long-lived roots.

### 6. PKI use cases
- Hierarchy migration: which CA moves first, and what relying parties need.
- Procurement of a CA or certificate lifecycle product.
- Conformity assessment: whether a CA's disclosed algorithms match its policy and the requirements it is audited against.
- Code signing readiness: whether signed software will still verify.

### 7. Records across the life of a CA
- Key ceremonies, key rollover and new roots as new records.
- Cross-certificates as citations between records.

### 8. Profiles
- Release 1 profiles: the baseline, PQC Migration Extended, Deployment Disclosure, Service Disclosure and System Disclosure.
- A proposed CA profile: the signature algorithm of each CA key, its validity, where the key is held (citing an HSM record), and the certificate profiles issued.
- A proposed code signing extension, shared with the change core's update verifier.

### 9. Policies
- Algorithm transition per level of the hierarchy.
- Hierarchy order: when a level's algorithm is deprecated, the levels below it in the order they must move, as in the HSM document.
- A root program readiness policy: whether relying parties' root stores carry what a CA needs.

### 10. Worked examples
- An open-source CA (candidates: EJBCA Community, step-ca or Dogtag), described from its source.
- An illustrative two-level hierarchy as a system record, with an HSM record for the root key.

### 11. Standards and regulation
- A table in the shape of the other domain documents, from the candidate sources above.

### 12. Positions and open work
- Release 1 positions this document starts from, positions it proposes, and open work.

## Relationship to other documents

- The identity document covers the systems that consume certificates and credentials.
- The HSM and key management document covers where CA keys are held, and its `protectedBy` model is reused for hierarchies.
- The defence document covers the CNSA 2.0 profile for certificates.
