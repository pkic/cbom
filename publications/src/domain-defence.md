CBOM Profiles — Application domain: Defence and national security
=================================================================

Working Draft 0.1 · Dec 12, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of products and systems bought for defence and national security: commercial products used in national security systems, the systems that defence contractors deliver and operate, long-lived platforms, and the links between allied nations. It is written for readers outside the working group: product vendors who sell into defence, defence contractors and integrators, acquisition and programme offices, certification bodies, and the national authorities that set cryptographic requirements.

The draft uses only public standards and public policy. It describes what a buyer can ask a supplier to disclose and how a record can say what it cannot disclose. It says nothing about any specific system.

Defence is a domain of its own for five reasons:

-   Procurement gates are fixed. In the United States, new acquisitions for national security systems must use the CNSA 2.0 algorithms from 1 January 2027, unless otherwise noted. NSA treats waivers narrowly: the 2024 update to CNSSP 15 revoked earlier waivers, and NSA has stated that it will not waive some requirements. A buyer has to check a supplier's product against the suite before it buys.

-   Products are certified. A commercial product used in a national security system is evaluated against a protection profile, and changing its cryptography can trigger a new evaluation. The certification impact of a change is part of the decision.

-   Platforms stay in service for decades. Aircraft, ships, vehicles, satellites and radios outlive several generations of cryptography. Whether the algorithm that verifies their software updates can be replaced decides whether they can be updated or must wait for a refit.

-   Much cannot be published. Some cryptography is classified, and some facts about a system are sensitive in themselves. A CBOM in defence is often shared only with a named buyer, and some interfaces can be described only as withheld.

-   Departments have ordered inventories. The US Department of War (Department of Defense; "Department of War" is a secondary title authorised by Executive Order 14347 of September 2025) ordered an inventory of all cryptography in all its systems in November 2025, including operational technology. Its Post Quantum Cryptography Strategy (dated April 2026 and published in June 2026) requires every DoW system to support post-quantum cryptography, or be phased out, by 31 December 2030, and to use it by 31 December 2031 unless otherwise noted. National security systems must support CNSA 2.0.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **commercial products used in national security systems**: network devices, VPN gateways and clients, TLS servers and applications, operating systems, and cryptographic modules;

-   **systems delivered by defence contractors**: the system records an integrator writes for a programme, and the contractor's own systems where a contract requires disclosure;

-   **long-lived platforms**, described at the level of their interfaces and update paths, as any embedded system is;

-   **coalition links**, where products from different nations must agree on an algorithm suite.

Government-designed cryptography with classified algorithms is out of scope. A record can show that such an interface exists and mark its algorithm facts as withheld, but the methodology does not describe its content. Under Release 1, such a record does not conform to any profile that requires the algorithms on that interface, because the algorithm rules cannot be withheld and no derived profile can make them withholdable. How such an interface is recorded is settled in 12.2. Weapons, their performance and their operational use are out of scope entirely.

The readers are:

| Reader | What they decide |
|---|---|
| Product vendors | What to disclose, to whom, and in which variant |
| Defence contractors and integrators | How a system's components meet the buyer's suite, and which must change |
| Acquisition and programme offices | Whether a product passes the procurement gate, and when a platform must be updated or refitted |
| Certification bodies | Whether a product's disclosed cryptography matches its evaluated configuration |
| National authorities and alliance bodies | Whether products and systems can follow their timelines, and where coalition links are blocked |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar products can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm meets a national suite, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. For a VPN gateway, the interfaces include the IPsec tunnel, the management interface, the channel that delivers firmware updates, and the store that holds the device's keys. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library that implements them.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to defence.

3. What is different about cryptography in defence
--------------------------------------------------

**The suite is set by the buyer.** CNSA 2.0 names the algorithms for US national security systems: ML-KEM-1024 for key establishment, ML-DSA-87 for signatures, LMS or XMSS for firmware and software signing, AES-256 and SHA-384 or SHA-512. Other nations and alliances set their own suites. A CBOM states which algorithms a product supports and uses. A policy written from the suite compares them with the suite and the dates. The CBOM never states that a product "meets CNSA 2.0", because that is a judgement.

**Certification constrains change.** A product validated against a protection profile is fielded in its evaluated configuration. A change to its cryptography can need a new evaluation. The change core records what a planned change triggers (`certificationImpact`) and under which scheme (`impactedCertification`). In the CycloneDX 2.0 draft that Release 1 pins, `certifications[]` records certifications natively (Publication 2, 12).

**The update path decides the fleet.** For a platform in service for thirty years, the most important cryptographic fact is the algorithm that verifies its software updates and whether that algorithm can be replaced. The change core requires the algorithm (`updateVerificationAlgorithm`, `change-core#I19`, MUST) and asks whether it can be replaced (`verifierReplaceable`, `change-core#I20`, SHOULD), as Publication 2, position 46 sets out. CNSA 2.0 asks for quantum-resistant firmware signing first, so this fact comes first in defence.

**Disclosure is restricted by default.** A vendor shares a full record with a named buyer under contract, and may publish a public variant with less in it. Release 1 already defines public and restricted variants, and requires that the two say the same about what both contain. A record states `withheld` for a fact it cannot disclose, and a profile decides whether that is allowed. A derived profile can only remove withholdability, never add it (Publication 2, 6.8), and in the baseline only the library (`interface-disclosure#I9`) can be withheld. The audience of a restricted record is outside the CBOM.

**Coalition links cross trust domains.** A link between two nations' systems works only if both ends support a common algorithm. PQC Migration Extended records the kind of trust anchor under which a signature is accepted (`trustDomain`: public, private or scheme-administered) and who must be able to verify it (`verifierPopulation`). Neither attribute names the nations involved. Which national, alliance or coalition PKI an interface trusts is stated by `trustAnchorRef`, where the producer can disclose it, because the attribute names a trust anchor, not a nation. The edge posture policy compares the two ends of one connection, which it matches through `connectsTo`, a Deployment Disclosure attribute that names the peer interface (Publication 2, 10.4). Coalition comparison therefore needs a deployment record at each end. Where one nation does not share its record, the other nation's record states `peer-not-recorded`, and a policy can then compare only what the recorded end can offer with the other nation's published suite policy.

4. Defence in the methodology's terms
-------------------------------------

| Defence term | Methodology term |
|---|---|
| A commercial product, such as a VPN gateway | A product record, written by the vendor |
| The evaluated configuration | The product's certification in `certifications[]` (or `productCertificationScheme`), `validatedModeAvailability` for each purpose, and a `configuration-guidance` pointer to the evaluated configuration guide. Release 1 has no vendor-written record of the evaluated configuration |
| A product as fielded in one programme | Deployment records, written by the programme or integrator |
| A system or platform as delivered | A system record, citing the product records it is built from |
| A restricted disclosure to a buyer | The restricted variant of a record |
| A classified interface | An interface whose algorithm facts are marked `withheld`. The shared record does not conform to a profile that requires the algorithms on that interface; the restricted record carries them (12.2) |
| A coalition link | Two deployment records, one for each end, matched through `connectsTo` and compared by the edge posture policy |

5. Protocols and their cryptography
-----------------------------------

| Protocol or use | CNSA 2.0 position | What a record states |
|---|---|---|
| IPsec with IKEv2 | CNSA 1.0 key exchange (ECDH P-384, or 3072-bit or 4096-bit MODP) in IKE_SA_INIT, followed by exactly one ML-KEM-1024 exchange in IKE_INTERMEDIATE (RFC 9370, RFC 9242); ML-DSA-87 authentication; AES-256-GCM for ESP (draft-guthrie-cnsa2-ipsec-profile) | The key exchange and authentication in use and supported, per tunnel interface. Release 1's `keyExchange` holds one value for each interface. The two sequential exchanges are named as one combination, in the order they run, the way hybrid TLS groups are named: for example `ECDH-P384+ML-KEM-1024` (question register, R2-42) |
| TLS 1.3 | The same algorithms, under the CNSA 2.0 TLS profile (draft-becker-cnsa2-tls-profile): TLS 1.3 only; pure ML-KEM-1024; no hybrid groups in the profile | The groups and signature algorithms in use and supported |
| SSH | The same algorithms, under the CNSA 2.0 SSH profile (draft-becker-cnsa2-ssh-profile) | As for TLS |
| MACsec | GCM-AES-256 (or GCM-AES-XPN-256). The MKA connectivity association key (CAK) is either pre-shared or derived from 802.1X EAP authentication | The cipher suite and the source of the CAK, for example through `keysStoredIn`, which accepts `out-of-band` for a key provisioned outside any record |
| X.509 certificates and CRLs | The CNSA 2.0 profile for certificates and CRLs (draft-jenkins-cnsa2-pkix-profile) is an Independent Submission Internet-Draft with Informational status, in the RFC Editor queue (December 2026). Like the TLS, SSH and IPsec profiles, it is not an IETF standard | The certificate signature algorithm on each interface that authenticates with certificates |
| Firmware and software signing | LMS or XMSS preferred now; ML-DSA allowed. Single-tree LMS or XMSS only (HSS and XMSS^MT excluded; LMS with SHA-256/192 preferred); HashML-DSA and SLH-DSA excluded; signing keys in CMVP-validated hardware | `updateVerificationAlgorithm` and `verifierReplaceable` on each update interface |

The working group's regulation register (Publication 3, 16.4) already holds two CNSA 2.0 questions: the transition dates by category of technology, and the algorithm that verifies updates. The change core now requires the algorithm that verifies updates (Publication 2, position 46: `change-core#I19` `updateVerificationAlgorithm`, MUST; `change-core#I20` `verifierReplaceable`, SHOULD). The verdict for the second question therefore depends on which profile the question names: it is Sufficient if the question names the change core, and Deeper profile if it names a profile that does not require the algorithm.

6. Defence use cases
--------------------

| Use case | Decision | Records read |
|---|---|---|
| Procurement gate | Whether a product supports the required suite, or a committed update to it, before it is bought | The vendor's product record, restricted variant |
| Departmental inventory | Which systems use which cryptography, and which must move first | Deployment and system records, written by programmes and integrators |
| Update or refit | For each platform type, whether its software and keys can move to the suite in service, or only at a refit | Product records of the platform's components, with their update paths |
| Coalition interoperability | Whether a link between two nations' systems can move to a common post-quantum algorithm, and which end blocks it | Each end's deployment record, with `connectsTo` naming the peer interface, as far as each nation shares it |

7. Records across the life of a defence product
-----------------------------------------------

A vendor publishes a product record for each release, and writes a restricted variant for buyers. The record names the certifications the release holds. When the vendor plans a change of algorithm, the change core facts say what the change triggers in certification.

A programme or integrator writes a configured record of the product as fielded, and a system record of the system it delivers. The system record cites each product record by link and digest. It can cite a restricted variant only where the reader holds it. Where it does not, the reader sees that a citation exists but cannot follow it.

When a platform is updated, a new product record of each changed component is written, and the system record is reissued to cite them. When a platform cannot be updated, its records stay unchanged until the refit. The update verifier facts, read together with whether the trust anchors can be replaced (`keyReplaceable`), show which case applies.

8. Profiles defence relies on
-----------------------------

### 8.1 Release 1 profiles

-   **Procurement.** What a buyer asks of a product before it buys.

-   **Change core and PQC Migration Extended.** These are separate branches of the baseline, and a profile extends only one of them (Publication 3, 16.2). The change core records capability per purpose, what blocks it, the update path including the update verifier (`change-core#I19`, `change-core#I20`), and certification impact (`pqc-migration#I17`, `pqc-migration#I18`, which the change core shares with PQC Migration). PQC Migration Extended records capability per purpose, certification impact, module validation, product certification and the kind of trust anchor for signatures, but not the update verifier.

-   **Deployment Disclosure and System Disclosure.** For products as fielded and systems as delivered.

-   **Service Disclosure, Restricted.** The model for a restricted variant.

### 8.2 National security procurement profile (proposed)

A profile for national security procurement would extend the change core, as the substation component profile (`pqc-migration-ot`) does, so that it inherits the update verifier rules and the capability group. It would raise some inherited rules, which keep their identifiers, and add the facts it needs from PQC Migration Extended and Procurement as new rules:

| Rule (draft, accepted 12 December 2026) | Requirement | Level |
|---|---|---|
| `change-core#I20` | `verifierReplaceable` on every interface that delivers updates, raised from SHOULD | MUST |
| `pqc-migration#I17`, `pqc-migration#I18` | `certificationImpact` and `impactedCertification`, raised from SHOULD | MUST |
| NS1 (new) | `moduleValidationScheme` for the module that implements each interface, which may be `none` | MUST |
| NS2 (new) | `productCertificationScheme`, which may be `none` | MUST |
| NS3 (new) | Each algorithm named with its parameter set, such as ML-KEM-1024 or ML-DSA-87 | MUST |
| NS4 (new) | Procurement's coverage and storage requirements: coverage of all external interfaces, and a storage interface or a stated absence | MUST |

The inherited capability group already requires a capability entry for each of the seven cryptographic purposes, so the profile does not restate it.

NS3 matters because a suite names parameter sets. A record that says ML-KEM without the parameter set cannot be checked against CNSA 2.0, which requires ML-KEM-1024. For example, the widely deployed hybrid group X25519MLKEM768 does not meet the CNSA 2.0 TLS profile.

### 8.3 Restricted variants

Release 1 already allows any record, including a product record, to be published as a public and a restricted variant (Publication 2, chapter 11). Both variants are extracted from one inventory, and neither is derived from the other (Publication 2, 11.4). What defence lacks is a restricted profile for product records: only Service Disclosure has one. That profile would derive from the public profile it restricts, such as the national security procurement profile (8.2), and remove withholdability from the rules a buyer needs (Publication 2, 11.3, position 23).

9. Policies in defence
----------------------

-   **National suite (proposed).** A mechanical policy written from CNSA 2.0, or from another nation's suite, would list the allowed algorithms and parameter sets per purpose, with the dates from the source. It reads the same facts as the algorithm-transition policy, but compares them with a suite rather than a schedule. CNSA 2.0 dates depend on the category of equipment, such as networking equipment or operating systems. No CBOM attribute states the category, so it is an input to the policy, recorded in the result. The CNSA 2.0 policy starts as `illustrative` and can become `reference` when each rule is traced to CNSSP 15 and the CNSA 2.0 FAQ; only NSA could endorse it (Publication 2, position 45). One policy per suite lets the same record be evaluated against several nations' suites. For a coalition link, the edge posture method compares the two ends against a target that both nations' suites allow.

-   **Update or refit.** A policy reading the update verifier facts across a platform's components would report, for each platform type, whether it can move in service or only at a refit. The policy reads `verifierReplaceable`, `keyReplaceable` and `updateAuthority` for each component that the system record lists, because a replaceable verifier with a fixed trust anchor still blocks the move. The value `bootloader-update` counts as a refit, because a bootloader update on a platform needs depot conditions (12.2).

-   **Algorithm transition and readiness gap** apply as in the other domains.

10. Worked examples
-------------------

### 10.1 An open-source IPsec implementation (proposed first)

An open-source IPsec and IKEv2 implementation with ML-KEM support, described from its public source, would show what a product record says about a CNSA 2.0 tunnel: the key establishment groups supported, whether ML-KEM-1024 is available, how signatures are configured, and whether the record can be checked against a national suite policy. The candidate is strongSwan. strongSwan has supported ML-KEM-1024 and RFC 9370 multiple key exchanges since version 6.0. ML-DSA authentication is in development in strongSwan, and the announcement of version 6.1.0 (September 2026) does not list it. The record would therefore state the signature purpose as planned or not yet capable, with what blocks it, which shows how a record states a blocked purpose.

### 10.2 An illustrative network device with a restricted variant (proposed)

An illustrative network device would be described twice: a public record that states its interfaces and a restricted record that adds its algorithms, its certification, whether each capability is available in validated mode, and a pointer to its evaluated configuration guide. The example would show how the two variants relate, and what a reader without the restricted record can and cannot conclude.

11. Standards and policy
------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| CNSSP 15 and the CNSA 2.0 FAQ | The algorithms for national security systems and the dates, including CNSA 2.0 in new acquisitions from 1 January 2027 and quantum-resistant firmware signing first. Equipment that cannot support CNSA 2.0 is to be phased out by 31 December 2030, and CNSA 2.0 is mandated from 31 December 2031, unless otherwise noted. The transition timeline by category of equipment is the schedule data for a suite policy. Product records supply the algorithms in use and supported, and the update verifier | Waivers and the programme's acceptance of a vendor's commitment |
| NIAP protection profiles and the Commercial Solutions for Classified programme | The evaluated functions of a product, which protection profiles are updating for CNSA 2.0 | The evaluation itself |
| US Department of War CIO memorandum, Preparing for Migration to Post-Quantum Cryptography (18 November 2025) | An inventory of all cryptography in all systems, including operational technology. The memorandum lists national security and other systems, business systems, mobile, IoT and unmanned systems, regardless of classification. It also requires PSK-based quantum-resistance solutions to be phased out by 31 December 2030, and symmetric-key solutions by the same date, or by 31 December 2031 for solutions registered with NSA's CSfC programme. Deployment and system records are a machine-readable form of that inventory, and they can show where PSK is used | Migration leads, approvals and governance |
| US Department of War Post-Quantum Cryptography Strategy (dated April 2026, published June 2026) | Every DoW system must support post-quantum cryptography, or be phased out, by 31 December 2030, and must use it by 31 December 2031 unless otherwise noted. National security systems must support CNSA 2.0. Records show which systems can meet these dates | Prioritisation and funding |
| NATO Quantum Technology Strategy (2023) and Quantum Technology Roadmap (approved July 2026) | The public summary (September 2026) commits to adopting and implementing post-quantum cryptography standards, updating the action plan on the quantum threat to cryptography in 2027, and an industry readiness study in Q2 2027. Coalition records supply the facts for interoperability | NATO's own cryptographic programmes |
| UK NCSC, Timelines for migration to post-quantum cryptography | Discovery and a migration plan by 2028, priority migrations by 2031, and completion by 2035. This is general guidance for all UK organisations, not a requirement specific to national security systems. Records are the output of discovery | The organisation's plan |
| NIS2 and the Cyber Resilience Act | The Cyber Resilience Act does not apply to products developed or modified exclusively for national security or defence, or designed specifically to process classified information (Art. 2(7)). Commercial products also sold on the open market stay in scope, and the CRA questions in the regulation register apply to them. NIS2 does not apply to public administration entities that carry out activities in defence and national security (Art. 2(7)). Member States may exempt specific other entities from some obligations for those activities (Art. 2(8)). Other entities, including defence contractors, are in scope where their sector and size bring them in | — |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2, position 18 |
| A profile sets a floor, never a maximum, and a record may be published in public and restricted variants. | Publication 2, positions 22 and 23 |
| A withheld fact is a disclosure state, distinct from unknown and from silence. | Publication 2, position 4 |
| The change core requires the update verification algorithm and asks whether it can be replaced. | Publication 2, position 46 |
| PQC Migration Extended asks for the kind of trust anchor for signatures (`trustDomain`). | Publication 2, position 8 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| Each national or alliance suite is a separate policy (applying position 18). | 3, 9 |
| A national security procurement profile extends the change core and requires parameter sets, module validation, product certification and the update verifier's replaceability. | 8.2 |
| A restricted profile for product records derives from the public profile it restricts and removes withholdability from the rules a buyer needs. | 8.3 |
| The working group settled this on 12 December 2026, using what Release 1 already has. The shared record declares the interface and its protocol and marks the algorithm facts `withheld`. It does not conform to a profile that requires those facts, and it does not need to: the restricted record, held by the authority, carries the facts and is evaluated against the restricted profile (8.3). Where even the existence of the interface is classified, the interface is left out of the shared record, which states `coverage` as `partial` and says in its description that classified interfaces are omitted. | 1, 4, 8.3 |
| Two sequential key exchanges on one interface, such as an ECDH exchange followed by an ML-KEM exchange in IKEv2 (RFC 9370), are named as one combination in the order they run, for example `ECDH-P384+ML-KEM-1024`. | 4 |
| A replaceable verifier that can change only through a bootloader update (`bootloader-update`) counts as a refit, not as an update in service, because a bootloader update on a platform needs depot conditions. | 9 |
| A coalition link is read from each nation's deployment record of its end. | 3, 6 |

### 12.3 Open work

1.  Build the IPsec product record (10.1) and draft a CNSA 2.0 suite policy.

2.  Draft the national security procurement profile (8.2) as a rules file.

3.  Propose the restricted profile for product records (8.3) to the question register.

4.  Add the Department of War memorandum and strategy, the NATO roadmap and the NCSC timelines to the reference register, and check them against the regulation register (Publication 3, 16.4).

5.  Ask a vendor that sells into defence to review the draft.

Annex A. Defence terms and methodology terms
--------------------------------------------

| Defence term | Methodology term |
|---|---|
| National security system | The context of a system record; not a subject type |
| Commercial product, component | A product |
| Programme, platform, mission system | A system |
| Evaluated configuration | A certification, validated-mode availability and a pointer to the evaluated configuration guide; not a configured record |
| Suite, algorithm requirement | A policy |
| Waiver | Outside the CBOM |
| Restricted disclosure | A restricted variant |
| Classified interface | An interface with withheld algorithm facts in the shared record, and the facts themselves in the restricted record (12.2) |
| Refit, midlife upgrade | New product records and a reissued system record |

Sources: [NSA, CNSA 2.0 FAQ](https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0_FAQ_.PDF); [NIAP protection profiles](https://www.niap-ccevs.org/); [CNSA 2.0 profile for certificates and CRLs](https://datatracker.ietf.org/doc/draft-jenkins-cnsa2-pkix-profile/); [DoW CIO, Preparing for Migration to Post Quantum Cryptography](https://dodcio.defense.gov/Portals/0/Documents/Library/PreparingForMigrationPQC.pdf); [DoW PQC Strategy](https://dodcio.defense.gov/Portals/0/Documents/Library/DoW-PQC-Strategy.pdf); [NATO Quantum Technology Roadmap](https://nato.int/en/about-us/official-texts-and-resources/official-texts/2026/09/29/quantum-technology-roadmap); [NCSC, Timelines for migration to post-quantum cryptography](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines).
