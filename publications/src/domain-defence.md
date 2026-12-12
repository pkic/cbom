CBOM Profiles — Application domain: Defence and national security
=================================================================

Working Draft 0.1 · Dec 12, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of products and systems bought for defence and national security: commercial products used in national security systems, the systems that defence contractors deliver and operate, long-lived platforms, and the links between allied nations. It is written for readers outside the working group: product vendors who sell into defence, defence contractors and integrators, acquisition and programme offices, certification bodies, and the national authorities that set cryptographic requirements.

The draft uses only public standards and public policy. It describes what a buyer can ask a supplier to disclose and how a record can say what it cannot disclose. It says nothing about any specific system.

Defence is a domain of its own for five reasons:

-   Procurement gates are fixed. In the United States, new acquisitions for national security systems must use the CNSA 2.0 algorithms from 1 January 2027, unless a profile, a capability package or a waiver says otherwise. A buyer has to check a supplier's product against the suite before it buys.

-   Products are certified. A commercial product used in a national security system is evaluated against a protection profile, and changing its cryptography can trigger a new evaluation. The certification impact of a change is part of the decision.

-   Platforms stay in service for decades. Aircraft, ships, vehicles, satellites and radios outlive several generations of cryptography. Whether the algorithm that verifies their software updates can be replaced decides whether they can be updated or must wait for a refit.

-   Much cannot be published. Some cryptography is classified, and some facts about a system are sensitive in themselves. A CBOM in defence is often shared only with a named buyer, and some interfaces can be described only as withheld.

-   Departments have ordered inventories. The US Department of War (Department of Defense) ordered an inventory of all cryptography in all its systems in November 2025, including operational technology. Its strategy of June 2026 targets quantum-resistant cryptography on high-impact systems by 2030 and across the force by 2031.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **commercial products used in national security systems**: network devices, VPN gateways and clients, TLS servers and applications, operating systems, and cryptographic modules;

-   **systems delivered by defence contractors**: the system records an integrator writes for a programme, and the contractor's own systems where a contract requires disclosure;

-   **long-lived platforms**, described at the level of their interfaces and update paths, as any embedded system is;

-   **coalition links**, where products from different nations must agree on an algorithm suite.

Government-designed cryptography with classified algorithms is out of scope. A record can show that such an interface exists and mark its facts as withheld, but the methodology does not describe its content. Weapons, their performance and their operational use are out of scope entirely.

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

**Certification constrains change.** A product validated against a protection profile is fielded in its evaluated configuration. A change to its cryptography can need a new evaluation. The change core records what a planned change triggers (`certificationImpact`) and under which scheme (`impactedCertification`). CycloneDX 2.0 records the certifications a product holds natively.

**The update path decides the fleet.** For a platform in service for thirty years, the most important cryptographic fact is the algorithm that verifies its software updates and whether that algorithm can be replaced. The change core requires the algorithm (`updateVerificationAlgorithm`) and asks whether it can be replaced (`verifierReplaceable`), following R2-30. CNSA 2.0 asks for quantum-resistant firmware signing first, so this fact comes first in defence.

**Disclosure is restricted by default.** A vendor shares a full record with a named buyer under contract, and may publish a public variant with less in it. Release 1 already defines public and restricted variants, and requires that the two say the same about what both contain. A record states `withheld` for a fact it cannot disclose, and a profile decides whether that is allowed. The audience of a restricted record is outside the CBOM.

**Coalition links cross trust domains.** A link between two nations' systems works only if both ends support a common algorithm. PQC Migration Extended records the trust domain in which a signature must be verified (`trustDomain`), and the edge posture policy compares the two ends of one connection. Across a coalition, the two ends are described in records that each nation shares with the other, if at all.

4. Defence in the methodology's terms
-------------------------------------

| Defence term | Methodology term |
|---|---|
| A commercial product, such as a VPN gateway | A product record, written by the vendor |
| The evaluated configuration | A configured record, or the product's certification in `certifications[]` |
| A product as fielded in one programme | Deployment records, written by the programme or integrator |
| A system or platform as delivered | A system record, citing the product records it is built from |
| A restricted disclosure to a buyer | The restricted variant of a record |
| A classified interface | An interface whose facts are marked `withheld` |
| A coalition link | Two records, one for each end, compared by the edge posture policy |

5. Protocols and their cryptography
-----------------------------------

| Protocol or use | CNSA 2.0 position | What a record states |
|---|---|---|
| IPsec with IKEv2 | ML-KEM-1024 for key establishment, ML-DSA-87 for authentication, AES-256 | The key exchange and authentication in use and supported, per tunnel interface |
| TLS 1.3 | The same algorithms, under a CNSA profile | The groups and signature algorithms in use and supported |
| SSH | The same algorithms, under a CNSA profile | As for TLS |
| MACsec | AES-256 with keys established under the suite | The cipher suite and how keys are established |
| X.509 certificates and CRLs | A CNSA 2.0 profile for certificates and CRLs is an Internet-Draft | The certificate signature algorithm on each interface that authenticates with certificates |
| Firmware and software signing | LMS or XMSS preferred now; ML-DSA allowed | `updateVerificationAlgorithm` and `verifierReplaceable` on each update interface |

The regulatory sufficiency register already holds two CNSA 2.0 questions: the transition dates by category of technology, and the algorithm that verifies updates. The second is now deeper-profile, because the change core requires the algorithm.

6. Defence use cases
--------------------

| Use case | Decision | Records read |
|---|---|---|
| Procurement gate | Whether a product supports the required suite, or a committed update to it, before it is bought | The vendor's product record, restricted variant |
| Departmental inventory | Which systems use which cryptography, and which must move first | Deployment and system records, written by programmes and integrators |
| Update or refit | For each platform type, whether its software and keys can move to the suite in service, or only at a refit | Product records of the platform's components, with their update paths |
| Coalition interoperability | Whether a link between two nations' systems can move to a common post-quantum algorithm, and which end blocks it | Each end's record, as far as each nation shares it |

7. Records across the life of a defence product
-----------------------------------------------

A vendor publishes a product record for each release, and writes a restricted variant for buyers. The record names the certifications the release holds. When the vendor plans a change of algorithm, the change core facts say what the change triggers in certification.

A programme or integrator writes a configured record of the product as fielded, and a system record of the system it delivers. The system record cites each product record by link and digest. It can cite a restricted variant only where the reader holds it. Where it does not, the reader sees that a citation exists but cannot follow it.

When a platform is updated, a new product record of each changed component is written, and the system record is reissued to cite them. When a platform cannot be updated, its records stay unchanged until the refit. The update verifier facts show which case applies.

8. Profiles defence relies on
-----------------------------

### 8.1 Release 1 profiles

-   **Procurement.** What a buyer asks of a product before it buys.

-   **Change core and PQC Migration Extended.** Capability per purpose, what blocks it, the update path including the update verifier (I19, I20), certification impact, and the trust domain of signatures.

-   **Deployment Disclosure and System Disclosure.** For products as fielded and systems as delivered.

-   **Service Disclosure, Restricted.** The model for a restricted variant.

### 8.2 National security procurement profile (proposed)

A profile for national security procurement would extend PQC Migration Extended and raise these rules:

| Rule (proposed) | Requirement | Level |
|---|---|---|
| NS1 | `verifierReplaceable` on every interface that delivers updates, raised from SHOULD | MUST |
| NS2 | `certificationImpact`, raised from SHOULD | MUST |
| NS3 | Every cryptographic purpose in scope, so that capability is stated for each | MUST |
| NS4 | The product's certifications, or a stated absence | MUST |
| NS5 | Each algorithm named with its parameter set, such as ML-KEM-1024 or ML-DSA-87 | MUST |

NS5 matters because a suite names parameter sets. A record that says ML-KEM without the parameter set cannot be checked against CNSA 2.0, which requires ML-KEM-1024.

### 8.3 Restricted variants

Release 1 defines public and restricted variants for services. Defence needs the same for products. A proposed rule would allow a product record to be published in two variants, each conforming to its own profile, with the restricted one citing the public one.

9. Policies in defence
----------------------

-   **National suite (proposed).** A mechanical policy written from CNSA 2.0, or from another nation's suite, would list the allowed algorithms and parameter sets per purpose, with the dates from the source. It reads the same facts as the algorithm-transition policy, but compares them with a suite rather than a schedule. One policy per suite lets the same record be evaluated against several nations' suites, which is the coalition question.

-   **Update or refit.** A policy reading the update verifier facts across a platform's components would report, for each platform type, whether it can move in service or only at a refit.

-   **Algorithm transition and readiness gap** apply as in the other domains.

10. Worked examples
-------------------

### 10.1 An open-source IPsec implementation (proposed first)

An open-source IPsec and IKEv2 implementation with ML-KEM support, described from its public source, would show what a product record says about a CNSA 2.0 tunnel: the key establishment groups supported, whether ML-KEM-1024 is available, how signatures are configured, and whether the record can be checked against a national suite policy. The candidate is strongSwan; its post-quantum support is to be confirmed against its source.

### 10.2 An illustrative network device with a restricted variant (proposed)

An illustrative network device would be described twice: a public record that states its interfaces and a restricted record that adds the algorithms in its evaluated configuration and its certification. The example would show how the two variants relate, and what a reader without the restricted record can and cannot conclude.

11. Standards and policy
------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| CNSSP 15 and the CNSA 2.0 FAQ (version 2.2, October 2026) | The algorithms for national security systems and the dates, including CNSA 2.0 in new acquisitions from 1 January 2027 and quantum-resistant firmware signing first. Product records supply the algorithms in use and supported, and the update verifier | Waivers and the programme's acceptance of a vendor's commitment |
| NIAP protection profiles and the Commercial Solutions for Classified programme | The evaluated functions of a product, which protection profiles are updating for CNSA 2.0 | The evaluation itself |
| US Department of War CIO memorandum, Preparing for Migration to Post-Quantum Cryptography (18 November 2025) | An inventory of all cryptography in all systems, including operational technology. Deployment and system records are a machine-readable form of that inventory | Migration leads, approvals and governance |
| US Department of War Post-Quantum Cryptography Strategy (June 2026) | Quantum-resistant cryptography on high-impact systems by 2030 and across the force by 2031. Records show which systems can meet these dates | Prioritisation and funding |
| NATO Quantum Technology Strategy (2023) and Quantum Technology Roadmap (approved July 2026) | A transition of NATO's cryptographic systems to quantum-safe cryptography, with an industry readiness study planned for 2027. Coalition records supply the facts for interoperability | NATO's own cryptographic programmes |
| UK NCSC, Timelines for migration to post-quantum cryptography | Discovery and a migration plan by 2028, priority migrations by 2031, and completion by 2035. Records are the output of discovery | The organisation's plan |
| NIS2 and the Cyber Resilience Act | Both largely exclude activities and products for defence and national security, so national rules apply instead | — |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2 |
| A profile sets a floor, never a maximum, and a record may be published in public and restricted variants. | Publication 2 |
| A withheld fact is a disclosure state, distinct from unknown and from silence. | Publication 2 |
| The change core requires the update verification algorithm and asks whether it can be replaced. | Publication 2, position 46 |
| PQC Migration Extended asks for the trust domain of signatures. | Publication 2 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| A CBOM never states that a product meets a national suite; a suite is a policy, one per nation or alliance. | 3, 9 |
| A national security procurement profile extends PQC Migration Extended and requires parameter sets, certifications and the update verifier's replaceability. | 8.2 |
| A product record may be published in public and restricted variants, as a service record may. | 8.3 |
| A classified interface appears in a record, with its facts withheld. | 1, 4 |
| A coalition link is read from each nation's record of its end. | 3, 6 |

### 12.3 Open work

1.  Build the IPsec product record (10.1) and draft a CNSA 2.0 suite policy.

2.  Draft the national security procurement profile (8.2) as a rules file.

3.  Propose the product restricted variant (8.3) to the question register.

4.  Add the Department of War memorandum and strategy, the NATO roadmap and the NCSC timelines to the reference register, and check them against the regulatory sufficiency register.

5.  Ask a vendor that sells into defence to review the draft.

Annex A. Defence terms and methodology terms
--------------------------------------------

| Defence term | Methodology term |
|---|---|
| National security system | The context of a system record; not a subject type |
| Commercial product, component | A product |
| Programme, platform, mission system | A system |
| Evaluated configuration | A configured record, or a certification |
| Suite, algorithm requirement | A policy |
| Waiver | Outside the CBOM |
| Restricted disclosure | A restricted variant |
| Classified interface | An interface with withheld facts |
| Refit, midlife upgrade | New product records and a reissued system record |

Sources: [NSA, CNSA 2.0 FAQ](https://media.defense.gov/2022/Sep/07/2003071836/-1/-1/0/CSI_CNSA_2.0_FAQ_.PDF); [NIAP protection profiles](https://www.niap-ccevs.org/); [CNSA 2.0 profile for certificates and CRLs](https://datatracker.ietf.org/doc/draft-jenkins-cnsa2-pkix-profile/); [DoW CIO, Preparing for Migration to Post Quantum Cryptography](https://dodcio.defense.gov/Portals/0/Documents/Library/PreparingForMigrationPQC.pdf); [DoW PQC Strategy](https://dowcio.war.gov/Portals/0/Documents/Library/DoW-PQC-Strategy.pdf); [NATO Quantum Technology Roadmap](https://nato.int/en/about-us/official-texts-and-resources/official-texts/2026/09/29/quantum-technology-roadmap); [NCSC, Timelines for migration to post-quantum cryptography](https://www.ncsc.gov.uk/guidance/pqc-migration-timelines).
