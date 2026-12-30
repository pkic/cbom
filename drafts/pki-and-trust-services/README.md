# Draft: EJBCA Community Edition 9.6.3 product record (preliminary)

The first worked example named in the PKI and trust services draft (chapter 10.1), for the proposed
CA Product profile (chapter 8.2). The chair of pkic/cbom#154 chose EJBCA Community 9.6.3 as the first
example and Dogtag as the second, subject to no objection by 8 January 2027.

**Status: preliminary draft only.** The proposed CA Product rules file (chapter 8.2) is not written yet
(open-work item 2), so the record is not evaluated against a profile and no verdict is claimed. It states
what the chair asked the record to carry: the edition and its limits, the software CA-key store, the
composite algorithms, and the draft the documentation cites next to the RFC the release produces.

The record is written by the PKIC CBOM Profiles Working Group from public documentation and the
project's public source, read on 21 December 2026. The vendor has not reviewed it. Every fact names
its source in the component's constraints or in the README; facts the sources do not state are left out
rather than guessed.

## Sources (read 2026-12-21)

| Source | What it states |
| --- | --- |
| `Keyfactor/ejbca-ce` tag `r9.6.3` release notes, 15 September 2026 (GitHub) | "ML-DSA Composite Certificate Support"; as of Community 9.6, "the use of HSM Crypto Tokens requires EJBCA Enterprise Edition" |
| `README.md` at tag `r9.6.3` | "EJBCA Community Edition is not intended for production use"; an LGPL-licensed subset of EJBCA Enterprise. The source headers say "version 2.1 of the License, or any later version" |
| EJBCA Release Notes, EJBCA Community 9.6 (September 2026) | Community edition; composite keys combine RSA, ECDSA or EdDSA with ML-DSA-44, ML-DSA-65 or ML-DSA-87; implementation is based on **version 13** of the IETF Composite ML-DSA draft (`draft-ietf-lamps-pq-composite-sigs-13`) and is expected to comply with the final RFC; HSM Crypto Tokens require Enterprise Edition since 9.6 |
| EJBCA 9.6, Post-Quantum Cryptography Keys and Signatures (the 9.6.2 page, read 2026-12-27, names only ML-DSA and SLH-DSA for a CA) | lists ML-DSA-44/65/87, Falcon-512/1024, LMS/HSS, SLH-DSA… as CA algorithms; ML-KEM-512 and ML-KEM-1024 as KEM keys for client certificates; composite keys as classical RSA/ECDSA/EdDSA plus ML-DSA-44/65/87 |
| EJBCA 9.6, Issue Composite Certificates | composite key aliases end in `-COMPOSITE`; RSA-based composite keys use RSA-PSS padding; example `MLDSA87-RSA4096-PSS-SHA512`; composite algorithm list selected when creating a CA and a certificate profile |
| `lib/x509-common-util-5.11.1.jar` at tag `r9.6.3` (read 2026-12-24) | its `AlgorithmConstants` class names the twelve SLH-DSA parameter sets of FIPS 205; the documentation gives them as the range "SLH-DSA-SHA2-128s…to SLH-DSA-SHAKE-256f" |
| CI of the testbed [`thedaemon-wizard/pqc-qkd-HybridNetwork`](https://github.com/thedaemon-wizard/pqc-qkd-HybridNetwork) (owner: thedaemon-wizard, Quantum Daemons; EJBCA Community Edition 9.6.3 container, 12 December and later) | made ML-DSA hierarchies and RFC 10073 composite hierarchies `MLDSA87-ECDSA-P384-SHA512` and `MLDSA65-ECDSA-P384-SHA512` with their CRLs, and `/ca`'s checks read them |

## What the record says

- Subject: EJBCA Community Edition 9.6.3, an application product; description states the edition limits
  (Community, not intended for production, no HSM-held CA key since 9.6).
- Coverage: `partial`, because only one interface is built so far.
- One interface in this preliminary record: the storage interface of the CA key, a software crypto
  token. `executionEnvironment: software`; `moduleValidationScheme: none`; `keysStoredIn: product-managed`.
  The chair notes this is the case TLSBR-6.2.7 in pkic/cbom#169 cannot pass.
- Algorithms on that interface: the documented CA algorithms and the composite forms, each SLH-DSA
  parameter set as its own value. The ML-KEM keys, which are for client certificates and not CA keys,
  are only in the constraint text until the CA Product rules exist. The 9.6
  documentation cites draft version 13; the release's CI output uses RFC 10073 composites, which
  verify as RFC 10073 defines. The record states both, and the constraint names them.
- The other CA product interfaces (certificate request endpoints, management, OCSP/CRL endpoints)
  are not built in this preliminary record; they follow when the CA Product profile rules and the
  other sources are gathered.

Run `python3 build.py` in this folder to regenerate `examples/cbom-ejbca-ce-9-6-3-product.cdx.json`.
