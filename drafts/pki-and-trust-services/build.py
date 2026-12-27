#!/usr/bin/env python3
"""Build the preliminary EJBCA Community Edition 9.6.3 product record.

Writes examples/cbom-ejbca-ce-9-6-3-product.cdx.json.

Draft only. The proposed CA Product profile (PKI and trust services draft, chapter 8.2)
has no rules file yet, so the record is not evaluated against a profile. It carries the
facts the working group chair asked the first worked example to state: the edition and
its limits, the software CA-key store, the composite algorithms, and the composite draft
the documentation cites next to the RFC the release produces.

Sources are public documentation and the project source, read on 2026-12-21 and
2026-12-24. The vendor has not reviewed the record. Facts absent from the sources are left out, not guessed.

Usage: python3 drafts/pki-and-trust-services/build.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "examples", "cbom-ejbca-ce-9-6-3-product.cdx.json")

SOURCES = [
    ("https://github.com/Keyfactor/ejbca-ce/releases/tag/r9.6.3",
     "EJBCA Community 9.6.3 release tag: release notes and the HSM Crypto Tokens notice."),
    ("https://docs.keyfactor.com/ejbca/latest/ejbca-community-9-6-release-notes",
     "EJBCA Community 9.6 Release Notes (September 2026): composite keys, draft version 13, HSM requirement."),
    ("https://docs.keyfactor.com/ejbca/9.6/post-quantum-cryptography-keys-and-signatures",
     "EJBCA 9.6, Post-Quantum Cryptography Keys and Signatures: algorithm lists and composite keys."),
    ("https://docs.keyfactor.com/ejbca/9.6/composite-certificates",
     "EJBCA 9.6, Issue Composite Certificates: composite key names, RSA-PSS note, CA and profile steps."),
    ("https://github.com/Keyfactor/ejbca-ce/blob/r9.6.3/README.md",
     "README at r9.6.3: Community Edition is not intended for production use; LGPL-licensed subset."),
    ("https://github.com/Keyfactor/ejbca-ce/blob/r9.6.3/lib/x509-common-util-5.11.1.jar",
     "Library shipped at r9.6.3: its AlgorithmConstants class names the twelve SLH-DSA parameter sets (read 2026-12-24)."),
]


def props(name, value):
    values = value if isinstance(value, list) else [value]
    return [{"name": "pkic:profile:" + name, "value": v} for v in values]


def record():
    subject = {
        "type": "application",
        "bom-ref": "app:ejbca-community",
        "name": "EJBCA Community Edition",
        "version": "9.6.3",
        "description": (
            "EJBCA Community Edition 9.6.3 (Keyfactor; GitHub release tag r9.6.3, released 15 September 2026). "
            "An LGPL-licensed subset of EJBCA Enterprise Edition (source headers: version 2.1 or any later version). The project states that Community Edition "
            "is not intended for production use, and as of EJBCA Community 9.6 the use of HSM Crypto Tokens "
            "requires EJBCA Enterprise Edition: the CA key is therefore held in a software crypto token. "
            "Written by the PKIC CBOM Profiles Working Group from public documentation and the public source, "
            "read on 2026-12-21; not reviewed by the vendor."
        ),
        "properties": [
            {"name": "pkic:profile:subjectType", "value": "product"},
            {"name": "pkic:profile:coverage", "value": "partial"},
            {"name": "pkic:profile:productCertificationScheme", "value": "none"},
        ],
        "identifiers": [
            {"party": "party:document-author", "identities": [
                {"scheme": "purl", "value": "pkg:github/keyfactor/ejbca-ce@r9.6.3"}
            ]}
        ],
        "parties": [
            {"bom-ref": "party:document-author", "roles": [{"role": "author"}],
             "organization": {"name": "PKI Consortium CBOM Profiles Working Group"}},
            {"bom-ref": "party:supplier", "roles": [{"role": "supplier"}],
             "organization": {"name": "Keyfactor (vendor of the product described)",
                              "url": [{"name": "website", "url": "https://www.keyfactor.com"}]}},
        ],
    }

    constraints = (
        "Post-Quantum Cryptography Keys and Signatures (EJBCA 9.6) lists ML-DSA-44, ML-DSA-65 and ML-DSA-87, "
        "Falcon-512 and Falcon-1024, LMS/HSS, and SLH-DSA as algorithms for CAs; the 9.6.2 page names only "
        "ML-DSA and SLH-DSA, and no LMS key could be made in the 9.6.3 image, so LMS/HSS is not listed as a "
        "key type here; ML-KEM-512 and ML-KEM-1024 "
        "as KEM keys for client certificates. Composite keys combine RSA, ECDSA or EdDSA with ML-DSA-44, "
        "ML-DSA-65 or ML-DSA-87. The Community 9.6 release notes cite version 13 of the IETF Composite "
        "ML-DSA draft, draft-ietf-lamps-pq-composite-sigs-13, and say the implementation is expected to "
        "comply with the final RFC. In CI the release produced RFC 10073 composite hierarchies "
        "MLDSA87-ECDSA-P384-SHA512 and MLDSA65-ECDSA-P384-SHA512 with their CRLs; those forms verify as "
        "RFC 10073 defines. Issue Composite Certificates names MLDSA87-RSA4096-PSS-SHA512 as an example, "
        "says composite key aliases end in -COMPOSITE, and that RSA-based composites use RSA-PSS padding. "
        "As of Community 9.6, HSM Crypto Tokens require EJBCA Enterprise Edition, so no CA key is held in an HSM."
    )

    key_types = [
        "ML-DSA-44", "ML-DSA-65", "ML-DSA-87",
        "Falcon-512", "Falcon-1024",
    ] + [f"SLH-DSA-{h}-{size}" for h in ("SHA2", "SHAKE")
         for size in ("128s", "128f", "192s", "192f", "256s", "256f")]

    ca_key_store = {
        "type": "service",
        "bom-ref": "sto:ca-key-store",
        "name": "Software crypto token holding the CA key (CA key store)",
        "description": (
            "The CA key is held in EJBCA's software crypto token; Community 9.6 does not allow HSM Crypto "
            "Tokens. The product issues pure ML-DSA certificates and composite ML-DSA certificates that pair "
            "a classical key (RSA, ECDSA or EdDSA) with ML-DSA-44, ML-DSA-65 or ML-DSA-87."
        ),
        "properties": (
            props("interfaceType", "storage")
            + props("executionEnvironment", "software")
            + props("moduleValidationScheme", "none")
            + props("keysStoredIn", "product-managed")
            + props("keyTypesSupported", key_types)
            + props("integrationConstraints", constraints)
        ),
    }

    return {
        "specFormat": "CycloneDX",
        "specVersion": "2.0",
        "$comment": (
            "DRAFT worked example for the PKI and trust services domain draft (chapter 10.1), preliminary "
            "because the proposed CA Product profile has no rules file yet. EJBCA Community Edition 9.6.3, "
            "written by the PKIC CBOM Profiles Working Group from public sources read on 2026-12-21; not "
            "reviewed by the vendor. Built by drafts/pki-and-trust-services/build.py."
        ),
        "serialNumber": "urn:uuid:5e1c0a77-0000-4000-8000-0000000e0b01",
        "version": 1,
        "metadata": {
            "timestamp": "2026-12-21T22:00:00Z",
            "lifecycles": [{"phase": "build"}],
            "supplier": {"name": "Keyfactor (vendor of the product described)"},
            "tools": {"components": [{
                "type": "application",
                "name": "Manual reading of public documentation and source",
                "version": "1.0",
                "description": "Pages and source listed in externalReferences.",
            }]},
        },
        "inventories": [{"bom-ref": "inventory:subject", "subject": subject,
                         "components": [ca_key_store]}],
        "dependencies": [],
        "compositions": [],
        "externalReferences": [
            {"type": "documentation", "url": url, "comment": note} for url, note in SOURCES
        ],
    }


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(record(), fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    print("wrote " + os.path.relpath(OUT, HERE))


if __name__ == "__main__":
    main()
