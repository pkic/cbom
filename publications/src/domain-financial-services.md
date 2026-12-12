CBOM Profiles — Application domain: Financial services
======================================================

Working Draft 0.1 · Nov 26, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of financial services: card payments, account-to-account payments, interbank messaging, market infrastructures and the banking services that customers use. It is written for readers outside the working group: payment security and key management teams, card scheme and payment system operators, HSM and terminal vendors, PCI assessors and internal auditors, and supervisors. It follows the shape of the OT, telecom and SaaS documents.

Financial services is a domain of its own for four reasons:

-   Most keys live in hardware security modules (HSMs), under key hierarchies. A record has to follow each working key up to the key that protects it.

-   Much of the cryptography is symmetric. Its quantum risk is low, but Triple DES is being retired at the same time as the post-quantum migration runs, so two migrations share one estate.

-   Payment schemes set the algorithms, the trust anchors and the dates. A bank cannot change its cryptography on its own, because its counterparties must change too.

-   Regulators and payment standards already ask for an inventory of cryptography. PCI DSS asks for one, and the DORA technical standards ask for a register of certificates and certificate-storing devices.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 13.

1. Scope and readers
--------------------

The draft covers:

-   **card payments**: issuing, acquiring, ATMs and points of sale;

-   **account-to-account and instant payments**, and **interbank messaging**;

-   **market infrastructures**, such as central securities depositories and central counterparties;

-   **online and open banking**;

-   behind all of these, **HSM estates**, **key management** and **long-term archives**.

Crypto-assets and distributed-ledger systems are out of scope. Their cryptography sits mainly in wallets, custody services and the signatures of a ledger, which raise questions that the rest of the domain does not. They will be considered for a later document when a member organisation that runs such a system offers to contribute a worked example.

The readers are:

| Reader | What they decide |
|---|---|
| Payment security and key management teams | Which keys and HSMs move first, and when |
| Card scheme and payment system operators | When every participant can move to a new trust anchor |
| HSM, terminal and card vendors | What to disclose about their products, and how |
| PCI assessors and internal audit | Whether the inventory and the annual review are complete |
| Supervisors | Whether a bank's migration is on track |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar products can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. An interface is a place where the subject uses cryptography with another party. In financial services, examples are a host command interface on an HSM, a TR-34 key exchange with a terminal, a TLS link to a payment network, and the store where an HSM keeps its key blocks. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library that implements them.

Four kinds of record matter here:

-   a **product record**, written by a vendor, for an HSM model, a payment switch or a terminal model;

-   a **deployment record**, written by the bank or processor, for what it has configured and observed;

-   a **service record**, written by a provider, for a managed HSM or payment processing service;

-   a **system record**, written by the operator of a system, for a payment scheme's own components.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to financial services.

3. What is different about cryptography in financial services
------------------------------------------------------------

**Keys live in HSMs, in hierarchies.** A payment HSM holds a master key. The master key protects key-encryption keys, also called zone master keys, which are exchanged with each counterparty. These in turn protect working keys, such as PIN encryption keys and card verification keys. Release 1 records only part of this chain. On each interface, `keysStoredIn` names the store that manages, delivers or holds its keys, and the store's `keyStoreLocation` is almost always `hsm`. Where the HSM has its own record, `keysStoredIn` points into it by BOM-Link. Where no record exists, the value is `out-of-band` (Publication 2, position 43). Release 1 has no attribute that links one key store to the store whose key protects it. The HSM Key Hierarchy draft proposes `protectedBy` for that link, but `protectedBy` is not part of Release 1.

**Most of the load is symmetric.** PIN blocks, message authentication codes, card session keys and key derivation for each transaction all use symmetric cryptography. A quantum computer does not break AES, so these mechanisms are not part of the post-quantum migration. Many of them still use Triple DES, which is being retired. Chapter 6 treats the two migrations together.

**Public-key cryptography sits in a few critical places.** Card authentication uses public keys certified by the scheme's certificate authority. Remote key loading and the electronic exchange of key-encryption keys with counterparties use RSA (TR-34) or elliptic-curve Diffie-Hellman. Many counterparties still exchange zone master keys manually, as key components held by separate custodians under dual control and split knowledge. A quantum computer cannot attack such a manual exchange, so the exposed interfaces are the electronic exchanges only. Cards also use public keys for confidentiality: offline enciphered PIN uses an RSA key on the card, and the EMV contactless kernel uses elliptic-curve cryptography to set up a secure channel. TLS protects links to networks, processors and open banking partners. These are the interfaces that a quantum computer would break.

**Key exchange is where harvest-now-decrypt-later matters.** Most transaction data is short-lived, but PINs stay valid for years, and every key and PIN block sent under a recovered key-encryption key is exposed. EMVCo has stated that chip authentication does not need long-term confidentiality, but that statement covers chip authentication only, not PINs or key transport. A key-encryption key is different. It is exchanged once and then protects every working key sent under it for years. An adversary that records a TR-34 or ECDH exchange today, and breaks it later, recovers every key that was later wrapped under the key it carried. The interfaces that carry key-encryption keys therefore come first in a payment estate's migration.

**Schemes set the rules.** The algorithms, the trust anchors and the dates are set by the card schemes, by EMVCo, by the PCI Security Standards Council and by payment system operators. An issuer or acquirer cannot move until the scheme and its counterparties can.

**Estates are long-lived and certified.** Cards stay in the field for three to five years, and terminals much longer. A change to an HSM or a terminal can trigger re-validation under FIPS 140-3, PCI PTS HSM or PCI PTS POI. The change core and the PQC migration profile record this with `certificationImpact` and `impactedCertification` (Publication 2, position 42).

**Inventories are already required.** PCI DSS 4.0.1 requires an inventory of the cipher suites and protocols in use (requirement 12.3.3), and an inventory of the trusted keys and certificates that protect card numbers in transit (requirement 4.2.1.1). The DORA technical standards require a register of certificates and certificate-storing devices (Delegated Regulation 2024/1774, Article 7(4)). Chapter 12 shows how far CBOMs answer these requirements.

4. The financial system in the methodology's terms
---------------------------------------------------

| Financial term | Record | Written by |
|---|---|---|
| An HSM model and firmware release | Product record | The vendor |
| An HSM partition or estate, as configured | Deployment record | The bank or processor |
| A payment switch or processing platform | Product record, then deployment record | The vendor, then the operator |
| A card product or a terminal model | Product record of a device model, under IoT Device Estate | The card or terminal vendor |
| A managed HSM or payment cryptography service | Service record | The provider |
| A card scheme or payment system | System record of what the scheme operator runs | The scheme operator |

**A scheme is a system, and its participants describe their own ends.** The scheme operator writes records only for what it runs: its certificate authority, its directory servers and its key distribution. Each issuer, acquirer and processor describes its own end of every connection to the scheme, in the same way that telecom operators each describe their own end of an interconnect. The model stays within two-party relationships (Publication 2, position 34). Whether every participant can move to a new trust anchor is a question for a policy that reads all the participants' records together (R2-26).

**A scheme's certificate authority is a scheme-administered trust anchor.** PQC Migration Extended already has the values for this, but they sit on different sides of the relationship (Publication 2, 7.4). `verifierPopulation` belongs on an interface that signs. In the scheme's record, the authority's signing interfaces state `verifierPopulation` `scheme-members`, because every terminal in the scheme must be able to verify what the authority signs. `trustDomain` belongs on an interface that accepts the other party's credentials. In each participant's record, the terminal and acquirer interfaces that accept issuer and card certificates state `trustDomain` `scheme-administered`, and can name the anchor in `trustAnchorRef`. PQC Migration Extended asks for both attributes at SHOULD, and only for the purposes `entity-authentication` and `non-repudiation`.

**The boundary between scheme and participant uses the telecom names.** Each interface that crosses it states `boundary`, and `proxiedBy` names the component that guards the crossing, such as a network access gateway (R2-25).

5. Protocols and their cryptography
-----------------------------------

| Mechanism | Where | Governing specification | Cryptography | Quantum exposure |
|---|---|---|---|---|
| EMV offline card authentication | Card to terminal | EMV specifications | RSA under scheme certificate authorities; for contact chip, elliptic-curve cryptography from EMV Specification Bulletin 243 (October 2021), which is to be incorporated in the EMV Contact Specification v4.4 | Public-key signatures: exposed |
| Offline enciphered PIN | Terminal to card | EMV Contact Specification, Book 2 | The terminal encrypts the PIN under an RSA key on the card (the ICC PIN encipherment key or the ICC key) | RSA used for confidentiality: exposed |
| EMV contactless kernel | Card to terminal | EMV Contactless Book C-8 (published 5 October 2022) | Elliptic-curve cryptography for card authentication and for a secure channel that protects privacy | Public-key authentication and confidentiality: exposed |
| EMV application cryptograms | Card to issuer | EMV specifications | Symmetric session keys, Triple DES or AES | Symmetric: not exposed to a quantum computer; Triple DES is being retired |
| PIN blocks and PIN translation | Terminal, acquirer, issuer | ISO 9564 | ISO formats 0, 1 and 3 with Triple DES for online PINs; format 2 for offline PIN sent to the card; format 4 with AES | Symmetric |
| Key derivation for each transaction (DUKPT) | Terminal to acquirer | ANSI X9.24-3 | Triple DES or AES | Symmetric |
| Key blocks | Between HSMs, and between parties | ANSI X9.143, which superseded TR-31; ISO 20038 | Key wrapped with its usage bound to it: under Triple DES or AES in X9.143, and under AES only in ISO 20038 | Symmetric |
| Exchange of key-encryption keys | Host to terminal, host to counterparty | TR-34, implementing ANSI X9.24-2; ECDH with a key derivation function | RSA; elliptic-curve Diffie-Hellman | Public-key: exposed, and the first priority (chapter 3) |
| Card and payment messaging | Between institutions | ISO 8583, ISO 20022 | Message authentication codes; TLS and PKI on interbank networks | MACs symmetric; TLS and PKI exposed |
| 3-D Secure 2 | Cardholder device, merchant, issuer | EMV 3-D Secure | JWE and JWS, with ECDH between the SDK and the issuer's access control server | Exposed |
| Open banking APIs | Bank to third party | National and regional open banking standards | Mutual TLS and signed tokens | Exposed |
| HSM management and key ceremonies | Operator to HSM | Vendor specifications; PKCS #11; KMIP | Vendor host command sets and management consoles; smart cards for key custodians | Depends on the vendor |

The protocol names this draft adds to the working group's list are `emv-offline-auth`, `iso9564-pin`, `dukpt`, `x9.143-keyblock`, `tr-34`, `iso8583`, `iso20022`, `emv-3ds` and `pkcs11`. They are proposed. Release 1 takes protocol names from the working group's list in Publication 2, Annex C.2, and none of these names is on that list yet. Until a name is added, a record states the protocol as `other`, with a pointer to the governing specification, and the name can be proposed for the list. The CycloneDX cryptography registry covers algorithms and curves only, so it does not decide protocol names.

6. Two migrations in one estate: Triple DES and post-quantum
-------------------------------------------------------------

Financial services is migrating its cryptography twice. The retirement of Triple DES is well under way. The post-quantum migration is starting. Both touch the same HSMs, the same key hierarchies and the same counterparties, so a bank that plans them separately does the expensive work twice.

### 6.1 Where each migration stands

**Triple DES.** NIST SP 800-131A Revision 2 disallowed encryption with three-key Triple DES after 2023. NIST had already disallowed encryption with two-key Triple DES after 2015. Revision 3 of SP 800-131A is still an initial public draft, published in October 2024. NIST rules do not govern payment networks directly, and Triple DES is still permitted for PIN processing under the PCI PIN Security Requirements, apart from the restrictions below. The final NIST IR 8547 also states that NIST's symmetric standards at the 112-bit security level will be disallowed in 2030. In payments, the PCI PIN Security Requirements disallowed fixed-key Triple DES PIN encryption from 1 January 2023, in terminals and between hosts. The same standard requires symmetric keys to be held and exchanged in key blocks, which bind each key to its permitted usage. Key blocks were required within service provider environments from June 2019, for external connections to associations and networks from 1 January 2023, and for merchant hosts, points of sale and ATMs from 1 January 2025. The dates for supporting ISO format 4 PIN blocks, the only ISO PIN block format that uses AES, were suspended in 2021 while the Council considers how to support the move from Triple DES to AES across the ecosystem.

**Post-quantum.** The final NIST IR 8547 deprecates quantum-vulnerable signature and key-establishment algorithms after 2030 and disallows them after 2035. EMVCo does not expect quantum computers to threaten EMV chip payments until at least 2040, and it considers the symmetric cryptography of online cryptograms resistant to quantum attacks. On 24 August 2026 EMVCo published a second security position statement on quantum computing and EMV chip cryptography. EMVCo's own summary of the statement says that harvest-now-decrypt-later does not apply to chip authentication, and that EMVCo is considering how to reduce the quantum risk to offline transactions. A published account of the statement adds that it sets no migration date. Instead it lists nine early-warning milestones, chosen to give at least ten years' notice, after which EMVCo would reassess its timeline, and it recommends hybrid ML-KEM key exchange for internet traffic. A third paper is to set out EMVCo's mitigation plan. The working group has not yet read the full text, so this draft relies on EMVCo's summary and that account. For a CBOM, the milestones matter more than the date: they are the events on which a payment policy's schedule would change. In January 2026 the G7 Cyber Expert Group published a non-binding roadmap for a coordinated transition across the financial sector.

### 6.2 One record for both

For public-key algorithms, the two migrations use the same attributes. A product record states the algorithms in use (`keyExchange`, `encryption`, `authentication`, `keyWrapping`) and the algorithms supported (`keyExchangeSupported` and the other `Supported` forms). A deployment record states what is configured and observed. Nothing in the record says which migration a value belongs to.

Release 1 covers the symmetric migration only in part. It has `Supported` forms for key exchange, authentication, protocol versions, key wrapping, key types and key store formats, but it has no `encryptionSupported`. It also has no attribute for a message authentication code (MAC) algorithm, because `authentication` (I5) is defined as a signature algorithm, and no attribute for a PIN block format. A record can therefore state that an interface encrypts PINs with Triple DES, but a product record cannot state that the interface could use AES for PIN encryption, AES-CMAC for MACs or ISO format 4 PIN blocks. Without these facts, a policy can report what the symmetric side uses, but not the path forward. The working group decided on 12 December 2026 that the financial services profile adds two pairs of attributes of its own, as HSM Product does for key blocks: `macAlgorithm` and `macAlgorithmsSupported` for message authentication codes, and `pinBlockFormats` and `pinBlockFormatsSupported` for ISO 9564 formats 0 to 4. These facts are needed in payments and in no other sector so far, so they stay in the sector profile. Whether Release 1 needs `encryptionSupported` follows from the key-strength argument in 6.3: the move from Triple DES to AES is a decision input, so a product record needs to state whether an interface can use AES. The working group will propose `encryptionSupported` to the question register on that basis. The AWS Payment Cryptography record (10.2) shows the gap today: its API calls are signed with Signature Version 4, which uses HMAC-SHA256, and that cannot be stated in `authentication`, which is defined as a signature algorithm.

The difference lies in the policy. The algorithm-transition policy takes a schedule as data. A financial services policy holds two schedules:

-   **the classical-strength schedule**: Triple DES and short RSA keys, with the dates set by NIST, PCI and the schemes (RSA is not a symmetric algorithm, so the schedule is named for the classical security strength it checks);

-   **the post-quantum schedule**: the NIST IR 8547 dates for quantum-vulnerable public-key algorithms.

Both schedules use the shared classification set, which already states the security strength and quantum vulnerability of each algorithm name. A bank evaluates its records once and gets both answers. Under Publication 2 position 48, a classification set gives no strength to a name that does not bind its key size, and the policy then reports the finding as indeterminate. Payments still use two-key Triple DES widely, so a record has to name the keying option of Triple DES (two-key or three-key) for the classical-strength schedule to give a result. An interface that fails only the classical-strength schedule, such as a PIN path that still uses Triple DES, needs a change of symmetric algorithm. An interface that fails only the post-quantum schedule, such as a TR-34 exchange, needs a new public-key mechanism.

### 6.3 Planning the two together

Four facts in a record help a bank combine the two migrations:

-   **`enablementMethod`** shows whether moving to AES or to a post-quantum mechanism needs a configuration change, a firmware update or new hardware. If both need the same firmware update, one change window serves both.

-   **`certificationImpact`** shows whether the change triggers re-validation of the HSM or terminal. Two migrations that each trigger a re-validation cost twice as much as one that combines them.

-   **`keysStoredIn`** links each interface to the store that manages, delivers or holds its keys. The link from a working-key store to the store of the key-encryption key that protects it is `protectedBy`, which the HSM Key Hierarchy draft proposes and which is not in Release 1. With that link, when a key-encryption key moves to a new exchange mechanism, every working key under it can be re-issued under AES at the same time. This analysis therefore needs the HSM Key Hierarchy depth, and Release 1 records alone do not support it.

-   **`transitionMode`** shows whether old and new algorithms can run side by side, which decides whether counterparties can move one at a time.

**Why the two migrations meet at key transport.** The strongest reason to plan the two migrations together comes from a rule the industry already follows, not from the quantum threat. The PCI PIN Security Requirements require a key that protects another key to be at least as strong as the key it protects. RSA-2048, which TR-34 remote key loading commonly uses, gives about 112 bits of security. That is enough to protect Triple DES keys, which also give 112 bits, but not AES-128 or AES-256 keys. A terminal estate that moves its working keys from Triple DES to AES must therefore move its key transport off RSA-2048 as well, to RSA-3072 or larger, to elliptic-curve key agreement, or to a post-quantum mechanism. If the estate moves to a post-quantum or hybrid mechanism at that point, one change to the key transport serves both migrations, and the estate avoids a second re-certification a few years later. A record shows where this applies: the key transport interface states its algorithm and key size (`keyExchange`), the working-key store states the key types it holds (`keyTypes`), and a policy that knows the strength of each algorithm from the classification set can report every interface where the transport key is weaker than the keys it carries. The exact requirement number and wording in the current PCI PIN Security Requirements are to be checked before publication (13.4).

### 6.4 What stays outside the record

The record does not say which migration comes first. That is the bank's decision, and the dates of the schemes and its counterparties constrain it. The record does not hold the keys either, and it does not record how many working keys sit under each key-encryption key. A bank that wants to size the work counts its keys in its key management system and joins that count to the record by interface.

7. Financial services use cases
-------------------------------

| Use case | Who decides, and what | Profile |
|---|---|---|
| Procurement of HSMs and payment platforms | A bank or processor: whether a tender's disclosure is complete enough to compare | Procurement (Release 1); HSM Product, in the HSMs and key management domain document (9.1) |
| Shared-trust network migration | A scheme operator: when every participant can move to a new trust anchor | The scheme profile (9.3) for the scheme's own components, the participants' own records, and the scheme-readiness policy (10.2) |
| Card estate migration | An issuer: which card products can carry new keys and which need reissue | IoT Device Estate, with the card extension in a future devices document (9.2) |
| Terminal estate migration | An acquirer: which terminals can be updated and which must be replaced | IoT Device Estate, with the terminal extension in a future devices document (9.2) |
| Key hierarchy migration | An HSM owner: which keys move first, and what each depends on | HSM Key Hierarchy, in the HSMs and key management domain document (9.1) |
| Vulnerability response | A security operations centre: which services an HSM or library advisory reaches | The baseline, through I9 with R2 and R3. A restricted vulnerability-response profile is not yet written |
| Annual review of cryptography | A bank: the cipher suites and protocols in use, reviewed against policy (PCI DSS 12.3.3) | Deployment Disclosure (Release 1), read by a policy |
| Third-party register | A bank: the cryptography of each ICT provider, beside what DORA asks for | Service Disclosure (Release 1) |
| Migration progress | A supervisor: whether a bank's migration is on track | Migration progress over time (Operation group) |
| Archive protection | A records owner: which archives to re-encrypt first | Stored data and archive protection (Change planning group) |

8. Records across the life of a payment product
------------------------------------------------

**An HSM.** The vendor writes a product record for each model and firmware release, with its validation under FIPS 140-3 and its PCI PTS HSM approval. The bank reads it at procurement. When the HSM is installed, the bank writes a deployment record of its partitions, its loaded keys and the interfaces it has enabled. Key ceremonies change the keys, but not the record, unless they change an algorithm or a store. A firmware update produces a new product record from the vendor, and a new deployment record from the bank when the update is applied. At decommissioning, the last deployment record states that the keys have been destroyed.

**A card.** The card vendor writes a product record for each card product, as a device model. The issuer reads it when it chooses a card product and again when it plans a reissue. A card stays in the field for three to five years, so a migration that cannot be done in the field happens at reissue.

**A terminal.** The terminal vendor writes a product record for each terminal model, with its PCI PTS POI approval and the date that approval expires. The acquirer reads it when it buys terminals and when it plans their replacement. Expiry of the approval does not by itself set the replacement date. The payment brands decide whether a device may still be bought and used after its approval expires, and the acquirer applies their rules. A migration that needs new hardware is cheapest when it is aligned with the replacement date that results.

**A managed payment cryptography service.** The provider writes a service record and states what triggers a new one. The bank reads it when it onboards, and again whenever the provider announces a change. The bank's own deployment record cites the service record and states which of the offered key types and exchange methods it actually uses.

9. Profiles financial services relies on
----------------------------------------

The HSM profiles and the card and terminal extensions serve every sector that uses HSMs and payment devices, so they are drafted elsewhere and not here: the HSM profiles in a domain document of their own, and the card and terminal extensions in a future devices document. This chapter states what financial services needs from each.

### 9.1 HSM Product and HSM Key Hierarchy (HSMs and key management domain document)

The HSM profile extends PQC Migration Extended, which already carries module validation and certification impact (Publication 2, position 42). Financial services needs it to state, for each firmware release:

-   the algorithms and key block formats the HSM supports;

-   its validation under FIPS 140-3 and its PCI PTS HSM approval, with the certificate and approval references;

-   whether a new algorithm arrives by firmware or needs new hardware (`enablementMethod`);

-   what re-validation a change triggers (`certificationImpact`).

The key hierarchy depth adds, for each key store, the store whose key protects it (`protectedBy`), up to the store that the hardware protects, with the key block format and wrapping algorithm at each level. Where a bank's records cite the HSM's own record, `keysStoredIn` names the key store by BOM-Link in that record. Where they do not, the value is `out-of-band`.

Both profiles are drafted in [`drafts/hsm-product/`](../../drafts/hsm-product/) for the HSMs and key management domain document, which is at Working Draft 0.1, with an illustrative payment HSM that conforms to both. They propose `keyBlockFormatsSupported`, because payment key blocks are not key store files and Release 1 has no attribute for them. They also need the PCI PTS HSM approval, which is a device approval and not a module validation. Release 1 already defines `productCertificationScheme` in PQC Migration Extended, but its vocabulary (`common-criteria`, `eucc`, `national-scheme` and `none`) has no PCI value, and a derived profile may not add a value to an inherited vocabulary. The working group settled this on 12 December 2026: HSM Product raises `productCertificationScheme` to MUST, a payment HSM states `none` there and gives the approval in `productCertificationRef`, and the question register proposes adding `pci-pts-hsm` to the vocabulary (R2-35).

### 9.2 Card and terminal extensions of IoT Device Estate (future devices document)

Cards and terminals are device models in a fleet, so IoT Device Estate applies to both (R2-24). Financial services needs the extensions to state:

-   the EMV kernel and specification version;

-   the PCI PTS POI approval and its expiry date, for terminals;

-   `keyReplaceable` (inherited from the change core), raised to MUST for cards and terminals, which states whether card keys and terminal keys can be replaced in the field.

### 9.3 Scheme profile (this document)

The scheme profile is the one profile that belongs here, because it describes something only payment schemes have. It extends System Disclosure and covers the components that the scheme operator runs:

-   its trust anchors, with `verifierPopulation` `scheme-members` raised on the certificate authority's signing interfaces (`trustDomain` `scheme-administered` belongs on the participants' accepting interfaces, in their own records);

-   the interfaces that depend on each trust anchor;

-   the boundary between the scheme and its participants, with `boundary` and `proxiedBy`.

Participants' records stay their own. The scheme record does not cite them, and the readiness of the scheme as a whole is computed by a policy (10.2).

10. Policies in financial services
----------------------------------

### 10.1 Algorithm transition with two schedules

This policy is the existing algorithm-transition policy with a second schedule added (chapter 6). The classical-strength schedule covers Triple DES and short RSA keys, with the dates set by NIST, PCI and the schemes. The post-quantum schedule covers quantum-vulnerable public-key algorithms, with the NIST IR 8547 dates. Both read the shared classification set. The policy is `mechanical`, because both schedules are dates and strengths taken from their sources. A `reference` version can hold only dates whose source text the working group can check, such as those of NIST SP 800-131A, NIST IR 8547, the PCI PIN Security Requirements and PCI DSS (Publication 2, position 45). Many scheme dates, such as card-brand mandates and the expiry dates of EMV certificate authority keys, are published only to members. Those dates stay in an `illustrative` or member-only layer of the policy.

### 10.2 Scheme readiness

This policy reads the scheme's record and the records of its participants. It finds the interfaces that depend on a scheme trust anchor from `trustDomain` `scheme-administered` and `trustAnchorRef` on the participants' accepting interfaces. For each participant and each such interface, it asks three questions:

1.  Could the participant use the new trust anchor? The product record's supported algorithms answer this.

2.  Does its configuration allow it? The deployment record's configured values answer this.

3.  Does it use the new trust anchor? The deployment record's observed values answer this.

The result lists the participants that block the scheme's move, and the reason for each. The policy belongs to the Operation group, and it is `interpretive`, because the scheme decides what counts as ready.

### 10.3 Record currency for third-party registers

This policy checks whether a bank holds its provider's current service record, by comparing the record it holds with the provider's change notices. The SaaS domain document proposes the same policy (chapter 9), and the two should be written once.

11. Worked examples
-------------------

### 11.1 A managed payment cryptography service

The first worked example is a service record for AWS Payment Cryptography, written from the provider's public documentation. It is chosen because the documentation states the key types, key exchange methods and storage protection in enough detail to write a record without the provider's help. The record has not been reviewed by the provider.

The record is built by [`build.py`](../../drafts/fs-payment-cryptography-service/build.py) and written to [`cbom-aws-payment-cryptography-service.cdx.json`](../../drafts/fs-payment-cryptography-service/examples/cbom-aws-payment-cryptography-service.cdx.json). Every value comes from a documentation page that the record names. A fact the pages do not state is marked `unknown`, and no value is guessed. The record therefore shows what a customer can learn about the service from public documentation alone.

| Interface | Type | What the documentation states |
|---|---|---|
| TLS on the API endpoints | Service | Clients must support TLS 1.2 or later. Hybrid post-quantum key exchange with ML-KEM is offered, and the client decides whether to use it |
| Control plane API | Management | Creating, importing, exporting and deleting keys. Every call is signed |
| Data plane API | Service | Payment operations, such as PIN translation, card verification values and EMV cryptograms. Every call is signed |
| Exchange of key-encryption keys with TR-34 | Interconnect | RSA with 2048, 3072 or 4096 bit keys. RSA wrap where a partner does not support TR-34 |
| Exchange of key-encryption keys with ECDH | Interconnect | NIST curves P-256, P-384 or P-521, with the key derivation function of NIST SP 800-56A or ANSI X9.63 |
| Exchange of working keys | Interconnect | TR-31 or ANSI X9.143 key blocks under a key-encryption key, with Triple DES or AES |
| Key storage | Storage | Key blocks protected by AES-256 main keys in HSMs that meet PCI PTS HSM. Each key is created in one Region. Exportable keys can be replicated to other Regions that the customer chooses (multi-Region keys), where the replicas are read-only copies of the primary key. Custody is provider-managed |

**Verdict.** The record does not conform to Service Disclosure. It passes 52 rule checks. Of the rest, 21 are facts that the documentation does not state, and one is a rule that the record cannot meet:

| What is missing | Rule | Interfaces |
|---|---|---|
| The implementing library or module | Baseline I9 | All seven |
| The authentication algorithm, for example of the server certificate, request signing and TR-34 | Baseline I5 | Five |
| The protocol version of the HTTP API, TR-34, the ECDH scheme and X9.143 | Baseline I2 | Five |
| The encryption algorithm, for example the TLS cipher suites and the wrapping used by TR-34 and ECDH | Baseline I4 | Three |
| The TLS key exchange groups | Baseline I3 | One |
| A cited record of what the service builds on | Service Disclosure P3 | The document |

**What the example shows.**

-   A customer can learn the shape of the service from public documentation: its interfaces, its key types, its methods for exchanging keys and how it stores them. It cannot learn the implementing modules, the authentication algorithms or the exact protocol versions. Those 21 facts are what a customer would ask the provider for, and they form the review request to the provider.

-   The quantum-exposed interfaces are the two that carry key-encryption keys, TR-34 and ECDH. Every working key that is exchanged later inherits their exposure (chapter 3). The API already offers hybrid post-quantum TLS, so the migration work for a customer lies mainly in the key exchange interfaces. On the API, the customer only needs to enable hybrid TLS in its SDK.

-   Working keys and storage are symmetric. Their migration concern is Triple DES, which the service still accepts for compatibility with counterparties (chapter 6).

-   Service Disclosure P3 assumes that a service can cite the product records of what it runs. A provider that runs its own platform on hardware whose vendor publishes no records cannot meet P3 honestly. The question register proposes that P3 accept a declared absence with a reason, in the same way as P2 (R2-29).

### 11.2 Examples proposed for later

-   An open-source payment switch, such as jPOS, written from its public source as a product record.

-   An illustrative EMV card product and a terminal model, as device-model records, once the devices document defines their extensions.

12. Standards, schemes and regulation
-------------------------------------

The working group's regulatory sufficiency register records, for each instrument, which questions a CBOM answers and which it does not ([coverage matrix](../../regulation/coverage.md)). Two financial instruments have been added to it:

| Instrument | Evidence question | Verdict | Why |
|---|---|---|---|
| PCI DSS 4.0.1, requirement 12.3.3 | Which protocols and cipher suites are in use, where, and for what purpose? | Partial | The baseline requires the protocols and algorithms of every interface, but the purpose of an interface (I12) is optional. A payment-environment profile could make it mandatory |
| PCI DSS 4.0.1, requirement 12.3.3 | Which protocols and cipher suites are losing their viability, and what is the plan? | Judgement | Viability is decided by a versioned policy, evaluated again at each annual review |
| PCI DSS 4.0.1, requirement 4.2.1.1 | Which keys and certificates are trusted to protect card numbers in transit? | Partial | A CBOM names the algorithms and stores, but individual keys and certificates stay outside it by design |
| DORA technical standards, Article 6(2) | How is data protected at rest, in transit, in use where necessary, on internal network connections and in traffic with external parties? | Partial | The baseline requires the algorithms and type of every interface, which covers data at rest, data in transit and network connections. It has no attribute for data in use or confidential computing, and the rules that Article 6(2) asks for rest on the entity's data classification, which a CBOM cannot supply |
| DORA technical standards, Article 6(4) | Can the cryptography be changed when developments in cryptanalysis require it? | Deeper profile | The change core has the facts; the baseline does not require them |
| DORA technical standards, Article 7(4) | Which certificates and certificate-storing devices support each critical or important function? | Partial | A CBOM names the certificate-storing devices, but not individual certificates or which functions are critical |
| DORA technical standards, Article 7(1) to (3) | Can keys be managed through their whole lifecycle, and replaced when lost or compromised? | Partial | A CBOM states what a product can do. The entity's procedures stay outside it |

The register's general instruments also apply: NIST IR 8547, NIS2 where it applies (DORA takes precedence for financial entities), and the Cyber Resilience Act for products such as HSMs and terminals.

Other sources this draft relies on:

-   **Card and payment security**: PCI PIN Security Requirements, PCI PTS POI, PCI PTS HSM and the EMV specifications.

-   **Key management**: ANSI X9.24 parts 1 to 3, ANSI X9.143, TR-34, ISO 9564, ISO 11568, ISO 13491 and ISO 20038.

-   **Messaging**: ISO 8583, ISO 20022 and the SWIFT Customer Security Programme.

-   **Post-quantum guidance for the sector**: the G7 Cyber Expert Group's roadmap of January 2026, FS-ISAC, the Europol Quantum Safe Financial Forum and the BIS Innovation Hub.

13. Positions and open work
---------------------------

### 13.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2, position 18 |
| Records cite each other by link and digest, and are joined, not merged. | Publication 2, positions 3 and 28 |
| The model is limited to two-party relationships. | Publication 2, position 34 |
| A sector profile extends a Release 1 profile, directly or through another, and adds only rules specific to its sector. | Publication 3, position 27 |
| Each document declares its subject type, so a CBOM can describe a device model or a deployed device. | Publication 3, position 28 |
| A policy takes its algorithm facts from a shared classification set, pinned by digest. | Publication 2, position 44 |

### 13.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| Crypto-assets and distributed-ledger systems are out of scope, until a member offers a worked example. | 1 |
| A payment scheme is a system. The scheme operator records what it runs, and each participant records its own end. | 4 |
| A scheme's certificate authority is a scheme-administered trust anchor, verified by the scheme's members. | 4, 9.3 |
| The interfaces that carry key-encryption keys come first in a payment estate's post-quantum migration, because every key sent under them inherits their exposure. | 3, 11.1 |
| The Triple DES retirement and the post-quantum migration are recorded with the same attributes, where Release 1 has them (6.2 names the symmetric facts it lacks). A policy with two schedules decides which migration an interface needs. | 6 |
| The HSM profiles are drafted in an HSMs and key management domain document, and the card and terminal extensions in a future devices document. Financial services states its needs and refers to them. | 9 |

### 13.3 Questions for the working group

-   Should the classical-strength schedule be published as part of the example algorithm-transition policy, or as a separate financial services policy?

-   Which body should be approached to co-own this document: X9, the European Payments Council or FS-ISAC?

### 13.4 Open work

1.  Send the AWS Payment Cryptography record (11.1) to the provider, with the 21 facts it could not take from the public documentation, and ask for a review.

2.  Settle R2-29, so that a service that has no records to cite can still conform.

3.  Add the classical-strength schedule to the algorithm-transition policy (10.1), with each date checked against its source.

4.  Write the scheme profile (9.3) and the scheme-readiness policy (10.2), with an illustrative scheme of three participants.

5.  Send the needs in 9.2 to the devices document. The HSM profiles drafted for the HSMs and key management domain document meet the needs in 9.1. The PCI PTS HSM approval is given in `productCertificationRef` until the scheme vocabulary gains the value `pci-pts-hsm` (question register, R2-35).

6.  Propose the protocol names in chapter 5 for the working group's protocol list in Publication 2, Annex C.2. Until they are added, records state `other` with a pointer to the governing specification.

7.  Check the key-strength requirement in 6.3 against the current PCI PIN Security Requirements, and cite its number and wording.

Annex A. Financial terms and methodology terms
----------------------------------------------

| Financial term | Methodology term |
|---|---|
| Hardware security module (HSM) | A product. Its key store is a storage interface with `keyStoreLocation` `hsm`. Interfaces whose key operations run in the HSM state `executionEnvironment` `hsm` |
| HSM partition | A deployment of the HSM, described by a deployment record |
| Host command interface | A management or service interface of the HSM |
| Key block (TR-31, X9.143, ISO 20038) | A key wrapped with its permitted usage bound to it, held on a storage interface or sent over an `interconnect` interface. On a storage interface, `keyWrapping` records the wrapping algorithm, for example AES-256 with key-block binding method D. The key block format goes in `keyBlockFormats` or `keyBlockFormatsSupported`, which the HSM drafts propose and which are not in Release 1. `keyStoreFormats` has no key-block value |
| Master key (local master key) | The key that protects a key store. Named by the store; its value is never recorded |
| Key-encryption key (zone master key) | A key delivered over an `interconnect` interface and held in a key store. `keysStoredIn` links an interface to the store that holds its keys. The link from a store of working keys to the store of the key-encryption key that protects it is `protectedBy`, which the HSM Key Hierarchy draft proposes and which is not in Release 1 |
| Working key (PIN, MAC or data key) | A key held in a key store under a key-encryption key |
| Key ceremony | A procedure. It changes keys, not the record, unless it changes an algorithm or a store |
| Scheme | A system, described by a system record of what the scheme operator runs |
| Issuer, acquirer, processor | Participants, each writing records of its own end |
| Remote key loading | An `interconnect` interface that transports keys between a host and a terminal |
