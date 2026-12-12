CBOM Profiles — Application domain: Telecommunications
======================================================

Working Draft 0.2 · Dec 12, 2026 · \@Mike

Purpose and sources
-------------------

This document would cover telecommunications networks across all four use-case groups, for readers outside the working group: operators, network equipment vendors, regulators and enterprise customers of critical communications. It follows the shape of the OT domain document. Profiles written for telecom live here. Profiles that serve every sector stay in Release 1.

The main source is the existing telecom paper, *CBOM for Telecommunications* v1.0, a draft of the GSMA Post-Quantum Telco Network Taskforce (PQTN), not yet dated. It already sets out the network domains in scope, a use-case-led approach, the operator use cases and procurement. This document would take that material, tie each use case to a profile and a decision, and add worked examples.

Telecom is the second domain because it tests the methodology in a different way from OT. Its interfaces are defined by standards bodies as reference points, its products are increasingly software run by the operator, and its estates are very large and multi-vendor.

This is a working draft. Every chapter is drafted. Chapter 5 and Annex A give the cryptography each specification defines and its post-quantum status as of December 2026, against 3GPP Release 20 and TR 33.703 V20.1.0.

Chapters
--------

### 1. Scope and readers

This document covers public mobile networks. Their domains are radio access, the core, transport and interconnect, operations and management, and the platform beneath them (the telecom paper, section 2). A private 5G network is in scope where an operator runs it. The industrial systems it connects belong to the OT domain document.

This draft describes the 5G standalone core, the 5G radio, transport, O-RAN and SIM. It does not yet describe the 4G core and 5G non-standalone deployments, Diameter, GTP and SS7 interconnect, IMS and VoLTE, untrusted non-3GPP access through an ePDG or N3IWF, or lawful interception handover; these are open work for the next draft. Fixed and optical networks are out of scope for this version.

It is written for operator security, PQC migration and procurement teams, for network equipment vendors, for regulators, and for enterprise customers of critical communications services, such as public safety agencies.

The main source is the telecom paper, *CBOM for Telecommunications* v1.0, a GSMA PQTN draft. That paper makes the case for profiles and names the use cases. This document ties each use case to a profile published in Release 1 or drafted here, and adds worked examples.

### 2. CBOM profiles in brief

A CBOM profile is a set of rules for one kind of reader. It says which facts a record must state and which it may withhold. A required fact reported as unknown fails. A tool evaluates a record against a profile and gives a verdict: conforms or does not conform, with the rules that failed.

A verdict says the record is complete enough for its reader. It does not say the cryptography is good. That judgement belongs to a policy, which reads a conforming record and reports, for example, which algorithms are deprecated after a given date.

The unit of a record is the interface: a place where the subject uses cryptography with something else, such as N32-c on a SEPP. Each interface states its protocol, key exchange, encryption and authentication, and the library and provider behind them.

Four kinds of record matter in telecom. A vendor writes a product record for a network function release. An operator writes a deployment record for what it runs. An operator or integrator writes a system record for a service, citing the product records it is built from. A provider writes a service record for a managed platform or service that it runs for the operator. Publication 1 defines them; Publication 2 sets out the profiles.

### 3. What is different about cryptography in telecom

-   Interfaces are defined by standards bodies as reference points, with their security set by 3GPP, the O-RAN ALLIANCE, GSMA or ETSI. The telecom paper treats a reference point as a cryptographic dependency of the network function.

-   Network functions are increasingly cloud-native software that the operator runs on its own platform, so the vendor's product record and the operator's deployment record split differently from OT.

-   Estates are very large and multi-vendor, so comparability between vendors matters more than detail from one.

-   Some cryptography is fixed when it is issued and lasts longer than the network configuration around it: subscriber credentials on SIM cards and eUICC certificates, and the algorithms on deployed devices.

-   Roaming and interconnect cross operator boundaries, so two operators each hold one end of a connection.

Most of what a telecom consumer needs is already in the Release 1 baseline: the protocol, key exchange, encryption and authentication of every interface, and the library and provider behind them. Telecom adds three things. It names the reference point an interface implements. It splits the vendor's record from the operator's for software the operator runs. And some of its records span an operator boundary.

### 4. The telecom system in the methodology's terms

| Telecom term                                                                                 | Record                                    | Written by                    | Subject type and stage                                                                                                 |
|-----------------------------------------|-------------------|---------------|-------------------------|
| A network function release                                                                   | Product record                            | The vendor                    | `product`, `implemented`                                           |
| A deployed network function, cluster or site                                                 | Deployment record                         | The operator                  | `deployment`, `configured` or `observed` |
| A service carried across network functions, such as mission-critical push-to-talk or roaming | System record, citing the product records | The operator or an integrator | `system`, `configured`                                             |
| A managed platform or service from a provider                                                | Service record                            | The provider                  | `service`, `configured` or `observed`    |

A reference point is an interface of the network function that implements it. The interface carries the protocol name and, in the proposed network function profile, the reference point and the specification that profiles it (8.1). N32 on a SEPP is one interface; each service-based interface the function exposes is another.

Interconnect between operators is a connection read from both ends. Each operator's record holds its own end, and the edge-posture policy reads the two records together. Neither operator describes the other's end.

A cloud-native network function splits three ways. The vendor's product record states what the function implements and supports. The operator's deployment record states what is configured. The platform beneath, such as the container platform, the service mesh and the HSM, has its own record. Release 1 has no separate platform record type. A platform that the operator runs is described in a deployment record of the platform product, a managed telco cloud in the provider's service record, and the vendor's platform release in a product record. Where a service mesh terminates TLS on the function's behalf, the interface belongs to the mesh, and the deployment record says so. Release 1 records it: each interface of a deployment record names what terminates its cryptography with `terminatedBy` (8.4).

### 5. Protocols and their cryptography

Telecom cryptography is mostly fixed by specification. A vendor implements what 3GPP, the O-RAN ALLIANCE or GSMA profile, and an operator configures within it. For each protocol below, a record states the values in use; the specification sets what values are allowed. Annex A gives one row per reference point.

| Protocol                                      | Where                                    | Specification                                                  | Cryptography it defines                                                                                                                                     |
|-----------------|--------------------|------------------|---------------------------------------------|
| TLS and OAuth 2.0 on service-based interfaces | Between network functions in the 5G core | TS 33.501 clause 13.1; TS 33.210 clause 6.2 (TLS profile); TS 33.310 (certificates) | TLS 1.2 and TLS 1.3 are both mandatory to support (TS 33.210 V19 and V20). TR 33.703 recommends that normative work allow TLS 1.3 to be enforced, and it strongly discourages TLS 1.2. Mutually authenticated TLS is mandatory to support. Inside its own network (PLMN), the operator may use NDS/IP or physical protection instead of TLS, and a deployment record states which of the two the operator uses. OAuth 2.0 access tokens are protected with JWS, by a digital signature or by a MAC (TS 33.501 clause 13.4.1) |
| N32-c                                         | Between SEPPs of roaming partners        | TS 33.501                                                      | TLS between the SEPPs                                                                                                                                       |
| N32-f with PRINS                              | Between SEPPs, through IPX providers     | TS 33.501                                                      | Application-layer protection with JWE and JWS, keys derived from the N32-c session                                                                          |
| Subscriber identity concealment (SUCI)        | Device to home network                   | TS 33.501                                                      | ECIES with X25519 or P-256 under the home network's public key                                                                                              |
| 5G AKA and EAP-AKA'                           | Device, serving network and home network | TS 33.501, TS 35.205 to 35.208, TS 35.231, TS 35.234 to 35.236 | Symmetric algorithms (MILENAGE, MILENAGE-256 or TUAK) on the long-term subscriber key                                                                       |
| Air interface                                 | Device to base station                   | TS 33.501, TS 35.240 to 35.248                                 | 128-bit SNOW 3G, AES and ZUC algorithms (128-NEA1 to 3, 128-NIA1 to 3). ETSI SAGE has published 256-bit algorithm sets in TS 35.240 to 35.248: 256-NEA4, NIA4 and NCA4 (SNOW 5G), 256-NEA5, NIA5 and NCA5 (AES-256), and 256-NEA6, NIA6 and NCA6 (ZUC-256). The algorithm specifications are Release 20 (for example TS 35.240 V20.1.0, September 2026). As of TS 33.501 V20.3.0, the algorithms are not yet in its algorithm annex |
| NDS/IP                                        | Between network elements on transport    | TS 33.210, TS 33.310                                           | IPsec with IKEv2 and certificates from the operator's PKI                                                                                                   |
| MACsec                                        | Transport links                          | IEEE 802.1AE                                                   | AES-GCM with keys from MKA                                                                                                                                  |
| O-RAN management and fronthaul                | O-RU, O-DU, O-CU and the RIC             | O-RAN ALLIANCE security specifications, including the O-RAN Security Protocols Specification (ETSI TS 104 107 V9.0.0) | Open Fronthaul M-plane: NETCONF over SSH or TLS, with mutual authentication mandatory. O1: NETCONF over TLS, with mutual authentication. A1: mutual TLS. E2: IPsec. Open Fronthaul C-, U- and S-planes: MACsec is optional, so these planes often run with no cryptography |
| SIM over-the-air                              | Operator to SIM                          | ETSI TS 102 225 and 102 226                                    | Symmetric keys on the card                                                                                                                                  |
| Remote SIM provisioning                       | Provisioning server to eSIM              | GSMA SGP.22 and SGP.32                                         | ECDSA and ECDH with P-256 or brainpool curves, with SM curves as an option                                                                                  |
| Signed software packages                      | Vendor to operator                       | Vendor practice; ETSI GS NFV-SOL 004, clause 5, for package signing (V5.1.1, the Release 5 version, 2024; Release 4 ends at V4.4.1) | Code signing by the vendor                                                                                                                                  |

For most of these, the post-quantum question is not whether the library can do it. OpenSSL 3.5 and OpenSSH 9.9 already offer hybrid key exchange. The question is whether the specification names a post-quantum option, and whether the peer, often another operator, can use it. A record shows the first by the library and capability attributes. The second needs the specification, which is why this document proposes naming it on the interface (8.1).

Reference points such as N32-c, N32-f and the SBI go in the `referencePoint` vocabulary of the network function profile (8.1), not in the protocol list. Release 1 names protocols from the working group's list in Publication 2, Annex C.2. A record names a protocol that is not on the list, such as PRINS, SCP80, SCP81 or NETCONF, as `other` with a pointer to its specification. A derived profile may not add values to the `protocol` vocabulary (Publication 2, 7.3), so this document will propose these protocols for the list through the question register, as a change to Publication 2, Annex C.2. The remote SIM provisioning interfaces of SGP.22, such as ES8+ and ES9+, are GSMA interface names, so they belong in the `referencePoint` vocabulary, not in the protocol list. 5G AKA and EAP-AKA' are authentication procedures carried inside NAS and over service-based interfaces, not protocols in the methodology's sense; how a record states them is open work.

### 6. Telecom use cases

Each use case names its reader, the decision the reader makes, and the profile that serves it. Sources: sections 3.2 to 3.4 of the telecom paper and the working group's use-case register.

| Use case                                      | Who decides, and what                                                                                               | Profile                                                                                                                                                                               |
|---------------------|-------------------------------------------|------------------------------------|
| Procurement of network functions              | Operator procurement: whether a tender's disclosure is complete enough to compare and to hold the vendor to         | Procurement (Release 1); a telecom procurement profile is proposed (8.3)                                                                                                              |
| Supply-chain transparency                     | A vendor: how to disclose once to every operator                                                                    | The interface disclosure baseline. A restricted variant of the baseline is proposed, on the pattern of Service Disclosure (Publication 2, 11.3)                                       |
| Vulnerability response                        | A SOC or CSIRT: which network functions and services a published advisory reaches                                   | The baseline, through I9 with R2 and R3, read with the service assurance record. A restricted vulnerability-response profile is described in Publication 3 (16.3) and not yet written |
| PQC migration of the core and interconnect    | A migration lead: which service-based interfaces, N32 links and transport paths to migrate, in what order           | PQC Migration and PQC Migration Extended (Release 1)                                                                                                                                  |
| SIM and eSIM estates                          | The owner of a subscriber credential estate: which credentials can be renewed over the air and which need new cards | Proposed; follows the IoT Device Estate profile (decision 4)                                                                                                                          |
| O-RAN components                              | RAN engineering: whether to onboard an O-RU, O-DU, O-CU or RIC application                                          | The baseline; the network function profile is drafted (8.1)                                                                                                                           |
| Deployed estate and change impact             | An operator: which weakness affects each deployed function, and what changes between vendor releases                | Deployment Disclosure (Release 1) for the deployed estate. Change impact between vendor releases compares two product records against the baseline                                    |
| Service assurance for critical communications | An assurance team: which customer services a weakness or a change reaches                                           | Service assurance, drafted (8.2)                                                                                                                                                      |
| Regulatory reporting                          | A regulator: whether an operator's position meets NIS2 and national telecom security law                            | No profile. Release 1 handles regulation through the regulation register and its coverage matrix (Publication 3, 16.4), which includes NIS2 and its Implementing Regulation (EU) 2024/2690. For point 9.2 of its Annex, the register cites Interface Disclosure and Deployment Disclosure for 9.2(a) (partial), Interface Disclosure and the change core for 9.2(b) (a deeper profile is needed), and PQC Migration Extended, the change core, Interface Disclosure and IoT Device for 9.2(c) (partial). Point 9.3 is a judgement, for which it cites Interface Disclosure, and point 9.1 is out of scope |

### 7. Records across the life of a network function

| Stage           | Who writes                    | Record                                                                               | Who reads, and for what                                                      |
|-----------------------|-------------|------------------------|----------------------------------------|
| Vendor release  | The vendor                    | Product record, `implemented`                              | Operator procurement, against Procurement or the telecom procurement profile |
| Onboarding      | The operator                  | The vendor's record, evaluated                                                       | The operator's onboarding pipeline, before the function is admitted          |
| Deployment      | The operator                  | Deployment record, `configured`, citing the product record | Security operations, against Deployment Disclosure                           |
| Operation       | The operator                  | Deployment record, `observed`                              | The SOC, when an advisory is published                                       |
| Service design  | The operator or integrator    | System record, citing every product record                                           | Service assurance, against the service assurance profile                     |
| Upgrade         | The vendor, then the operator | A new product record; a new deployment record                                        | Change impact: the two product records compared, interface by interface      |
| Decommissioning | The operator                  | None new                                                                             | Retained records and claims, as Publication 3 sets out                       |

A system record cites each product record by digest. When the vendor issues a new release, the digest changes, and the service assurance record has to be written again. That is the point at which a service's dependence on a changed interface becomes visible.

### 8. Telecom profiles

Vulnerability response and PQC migration need nothing telecom-specific beyond the reference point, so the Release 1 profiles serve them. Two telecom profiles are drafted (8.1 and 8.2) and one is proposed (8.3). Chapter 6 proposes two more: a restricted variant of the baseline and a SIM estate profile. Each extends a Release 1 profile. Section 8.4 describes a Release 1 rule that telecom deployments use. The drafts are in the repository under drafts/telecom-network-function/ and drafts/telecom-service-assurance/.

#### 8.1 Network function product profile (drafted)

A product profile for a network function release, drafted as `telecom-network-function` v0.1-draft. It extends the interface disclosure baseline and adds two rules. Every interface states the reference point it implements (`referencePoint`, I1), from a vocabulary that starts with `n1`, `uu`, `n2`, `n3`, `n4`, `n9`, `n26`, `n32-c`, `n32-f`, `sbi`, `f1`, `e1`, `xn`, the O-RAN interfaces, `ota` and `rsp`, or `not-a-reference-point` for a key store. An SBI service name, such as `nudm`, may qualify `sbi`. NDS/IP is a security mechanism, not a reference point, so a record names the reference points that NDS/IP protects. The 4G interfaces are added when the scope of this document is extended to the 4G core (Chapter 1). Where an interface implements a reference point, it lists the specifications and clauses that profile its security (`governingSpecification`, I2). Each entry carries the specification number, the clause and the version, or at least the 3GPP release, for example "TS 33.210 V19.3.0 clause 6.2". One interface is often governed by several specifications: N32, for example, by TS 33.501 clause 13.2, TS 33.210 clause 6.2 and TS 33.310.

A generic profile is not enough because a reference point and its governing specification are telecom concepts, and an operator compares vendors by reference point. The draft extends the baseline, not the change core, because comparison is a disclosure need. A change-planning profile that extends the change core can follow, using the same two attributes.

#### 8.2 Service assurance (drafted)

The service assurance profile is drafted as a rules file. It extends System Disclosure from Release 1. A service assurance record therefore cites the product record of each network function by link and digest, states the usage of every interface of every cited product, and names the key provider of every interface in use. The evaluator checks that every interface of each cited record is listed, and reports each cited record's verdict beside the system record's.

The profile, telecom-service-assurance v0.1-draft, adds four telecom rules. Service levels, availability targets, customers and criticality stay in the operator's service model, which the record joins by service name.

| Rule | Requirement                                                                                                                                                                                                                                                   | Level              | Check                                     |
|--------|-----------------------------------------------------|---------------------|-------------------|
| P1   | `services`: the services the system delivers, as the operator's service model names them                                                                                                                                            | MUST               | present                                   |
| I1   | `carriesService` on each interface in use: the services that depend on it, from the record's `services`, or `none`                                                              | MUST, withholdable | the value comes from the list the record declares in `services` |
| I2   | `boundary` on each interface in use: `intra-plmn`, `inter-plmn`, `plmn-to-intermediary` or `plmn-to-npn`                                                                                                       | MUST               | vocabulary                                |
| I3   | `proxiedBy` where `boundary` is any value other than `intra-plmn`: the component that terminates or relays the connection, such as the SEPP, a security gateway or the interconnect provider | MUST, withholdable | the reference names a component of the same record |

The operator boundary is the telecom counterpart of an IEC 62443 conduit. Release 1 keeps such boundaries as sector rules (Publication 3, Step 2), so the rule lives here. It uses the attribute name `boundary`, as Publication 3 asks a new sector to do, because "operator boundary" is not a recognised 3GPP term. Its values are `intra-plmn`, `inter-plmn`, `plmn-to-intermediary` (an interconnect provider that relays the traffic, such as an IPX) and `plmn-to-npn` (a non-public network), as the question register proposes (R2-37). The key provider rule matters in telecom because N32 and service-based interface certificates come from the operator's PKI, not from the network function.

#### 8.3 Telecom procurement profile (proposed)

A procurement profile for network function tenders, extending Procurement. It would require the reference point and the governing specification on every interface (`referencePoint` and `governingSpecification`), so that tenders compare like with like. Procurement is a Disclosure profile with the orientation `inventory`, and requirement C12 forbids an inventory profile to require an attribute that looks forward to a future state (Publication 3, 13.2). The telecom procurement profile therefore cannot require the roadmap of each capability. A tender that needs the roadmap asks for a second document, written against PQC Migration or the change core. The working group confirmed this approach on 12 December 2026.

#### 8.4 Network function deployment (in Release 1)

A network function the operator runs needs no telecom deployment profile. The rule first drafted here is now in Release 1 (Publication 2, position 41). The baseline defines `terminatedBy` (I14), and Deployment Disclosure v0.3 requires it on every interface other than storage: `workload` where the network function does it itself; the bom-ref of the platform interface that does it for the workload, such as a service mesh sidecar or an ingress; `platform` on that platform interface; or `none` where no cryptography is applied anywhere on the path, as on Diameter or GTP without IPsec, or on unprotected fronthaul. The evaluator checks that a bom-ref names a component of the same record.

The rule settles the cloud-native case in chapter 4. Behind a mesh, the record lists two interfaces where there was one: the workload's, often plain HTTP inside the pod, and the mesh's, with the TLS that protects the traffic. Without the rule, the record would show either plain HTTP and nothing about the protection, or the mesh's TLS as if the network function did it.

The rule is not specific to telecom: the Keycloak records in Release 1 use it for the ingress in front of Keycloak's HTTP listener.

### 9. Policies in telecom

The algorithm transition policy applies to telecom records without change. The readiness-gap and edge-posture policies apply as Release 1 defines them, to product, configured and observed records, but not to a system record. Telecom also changes what the results of all three mean.

The algorithm transition policy reads the algorithms on each interface and says whether each is acceptable on a given date. In telecom, many of those algorithms are fixed by a specification. The policy already reports a value decided by the peer and a value not fixed by the product. A telecom reading adds a third case: a value fixed by the standard, which neither the vendor nor the operator can change alone.

The edge-posture policy reads both ends of a connection, matched by `connectsTo` on deployment interfaces. For interconnect, one end is in each operator's record, so each operator runs the policy with its partner's deployment record and points to it with `connectsTo`. A deployment record of a SEPP is sensitive, so operators would exchange it only under the roaming agreement, as a restricted variant; how they exchange it is open work. Where the partner shares no record, `connectsTo` is `peer-not-recorded`, and the partner's end cannot be assessed. N32-c is the first case: both SEPPs must offer the same hybrid group before either can use it.

The readiness-gap policy reads a product record, a configured record and an observed record together, matched by `correspondsTo` (Publication 2, 10.4). It does not read system records. A system record states design use, not configured or observed values, so the classes `capable-not-enabled` and `enabled-not-negotiated` cannot be computed from it. To report, for each service, the interfaces that could use post-quantum cryptography, those the configuration allows and those in use, the policy needs either deployment records for each network function in the service, or a change to the policy. This document will propose that change to the question register.

### 10. Worked examples

-   Drafted: a roaming interconnect, with an illustrative SEPP (10.1), in [`drafts/telecom-service-assurance/`](../../drafts/telecom-service-assurance/).

-   Drafted: the Open5GS SEPP at v2.8.0, written from its public source (10.2), and an operator's deployment of it behind a service mesh (10.3), in [`drafts/telecom-network-function/`](../../drafts/telecom-network-function/).

None of these has yet been reviewed.

#### 10.1 A roaming interconnect

The SEPP is the network function at N32, the interface between roaming partners. The example SEPP 5.1.0 is illustrative, not a real product. Its product record has five interfaces: N32-c over TLS 1.3, N32-f with PRINS and JWE keys derived from the N32-c session, the service-based interface to the operator's own network functions over TLS 1.3 with OAuth 2.0, management over NETCONF and SSH, and key storage. It is built on OpenSSL 3.5.4, OpenSSH 9.9p1 and an illustrative JOSE library.

The system record describes the operator's roaming interconnect. It delivers three services: inbound roaming, outbound roaming, and roaming for mission-critical users. All five SEPP interfaces are in use. N32-c, N32-f and the service-based interface carry all three services. Two interfaces cross the operator boundary: N32-c, terminated by the SEPP, and N32-f, relayed by the interconnect provider. The N32 and service-based interface certificates come from the operator's PKI, and the key-encryption key from the operator's HSM.

| Document                                       | Baseline v0.10 | System Disclosure | Service assurance |
|----------------------------------|-------------------|------------------------|-----------------------|
| SEPP product record                            | Conforms       | Not applicable    | Not applicable    |
| Roaming interconnect                           | Conforms       | Conforms          | Conforms          |
| N32-f without the services it carries          | Conforms       | Conforms          | Fails `telecom-service-assurance#I1` |
| N32-c without the component that terminates it | Conforms       | Conforms          | Fails `telecom-service-assurance#I3` |

The SEPP record fails the change core, as the public-source OT records do, because it states no capability per purpose and no update mechanism.

The record answers the question the telecom paper asks of a SEPP. Every service the interconnect delivers depends on N32-c, which uses X25519 alone. The libraries already support hybrid key exchange: X25519MLKEM768 in OpenSSL 3.5, and mlkem768x25519-sha256 in OpenSSH 9.9. The SEPP leaves it out. TS 33.210 does not yet name a post-quantum group for TLS 1.3, and it does not exclude one. TR 33.703 (V20.1.0, September 2026) concludes that normative work should consider RFC 9954, draft-ietf-tls-mlkem and draft-ietf-tls-ecdhe-mlkem. Enabling hybrid key exchange on N32-c is therefore a configuration agreed with each partner, and the operator's own policy must allow it. No software release is needed. The SEPP record states no `blockedBy` value, because it is not written for the change core. `standard` would be the wrong value: the blocker is the partner, not the specification. The question register proposes a value `counterparty` for this case (R2-36). The operator's own configuration is not a blocker of the product; it is deployment state, which the operator's deployment record states.

#### 10.2 The Open5GS SEPP

Open5GS is an open-source 5G core. Its SEPP record is written by the working group from the public source at the v2.8.0 tag (June 2026), not by the Open5GS maintainers. The library versions are those of the Ubuntu 24.04 packages: OpenSSL 3.0.13, nghttp2 1.59.0 and libcurl 8.5.0. The negotiated values are still to be confirmed on a build. The configuration shipped with the source (`configs/open5gs/sepp1.yaml.in`) is a sample for lab use; the record describes the defaults that a deployer starts from, not a production deployment.

The record has four interfaces: N32-c, N32-f, the service-based interface, and the PEM files that hold the keys and certificates. The source shows four things.

-   N32-c and N32-f both use TLS. PRINS is not implemented: the SEPP offers TLS as its only N32-f security capability.

-   When built with OpenSSL 3, the TLS server context sets the group list to P-256 only. The server negotiates ECDHE on P-256 whatever the client offers, and there is no setting to change it. The code is in the shared SBI library, so it applies to every Open5GS network function. The client side uses libcurl with OpenSSL's default groups.

-   The code allows TLS 1.0 to 1.3; OpenSSL 3 refuses 1.0 and 1.1 at its default security level. Client certificate verification is off unless the operator sets it, and the shipped configuration does not set it. N32-c therefore runs without client authentication by default, where TS 33.501 expects mutual TLS between SEPPs.

-   The shipped configuration runs the service-based interface over HTTP without TLS.

| Document                          | Baseline v0.10 | Network function |
|-------------------------------------------------|------------------------|---------------------------|
| Open5GS SEPP product record       | Conforms       | Conforms         |
| N32-c without its reference point | Conforms       | Fails `telecom-network-function#I1` |

Post-quantum key exchange on N32 is blocked in the product itself in the server role, because the server's group list is fixed in code. Linking OpenSSL 3.5 would not change that. The client side sets no groups, so with OpenSSL 3.5 it would offer X25519MLKEM768 by default, and it could negotiate hybrid key exchange with another vendor's SEPP acting as server. The record should therefore state the client and server roles as separate facts. This is the case the change core's blocker `product` describes, and it is visible only because the record reads the source.

#### 10.3 The SEPP behind a service mesh

An illustrative operator runs the Open5GS SEPP in Kubernetes with a service mesh. N32 is terminated by the SEPP. The service-based interface runs as plain HTTP inside the pod, and the mesh sidecar terminates mutual TLS with certificates from the mesh's own CA; Istio's built-in CA, for example, uses RSA 2048 by default. Those certificates do not follow the operator's SBA certificate profile in TS 33.310, which the record makes visible.

| Document                                         | Deployment Disclosure v0.3                                  |
|---------------------------------------------------------|-------------------------------------------|
| Deployment record                                | Conforms                                                    |
| The SBI without the component that terminates it | Fails `interface-disclosure#I14` |

### 11. Standards and regulation

A CBOM does not replace an assurance scheme or a regulator's assessment. It supplies the cryptographic facts they rest on, per interface, in a form a tool can read.

| Scheme or law                                               | What it asks for                                                                                                                                                                                           | What a CBOM can supply                                                                   | What it cannot                        |
|--------------------|-----------------------------------|----------------------------|-----------------|
| 3GPP TS 33.501, 33.210, 33.310                              | The security of each reference point                                                                                                                                                                       | The values a product implements and a deployment uses, to compare with the specification | Whether the specification is adequate |
| 3GPP SCAS and GSMA NESAS                                    | Security assurance of network equipment and of the vendor's development                                                                                                                                    | The product record as an input to the evaluation                                         | The evaluation result                 |
| GSMA PQ.03 v2.0 and PQ.05 v1.0                              | Post-quantum guidance for telecom use cases (PQ.03, *Post Quantum Cryptography – Guidelines for Telecom Use Cases*, version 2.0, 4 October 2024), and for 4G and 5G roaming, including N32 and the SEPP (PQ.05, *Quantum-safe Cryptography for 4G and 5G Roaming*, version 1.0, 26 June 2025) | The inventory and capability facts the guidance asks operators to gather                 | The migration decision                |
| O-RAN ALLIANCE security work                                | Security of open RAN interfaces                                                                                                                                                                            | Product records for O-RU, O-DU, O-CU and RIC applications                                | Assurance of the RAN as integrated    |
| NIS2, and the EU Coordinated Implementation Roadmap for PQC | Policies and procedures on cryptography (NIS2 Art. 21(2)(h)). The EU Coordinated Implementation Roadmap for PQC (23 June 2025) asks Member States to start the transition, including an inventory of cryptographic assets, by the end of 2026, and to transition high-risk use cases, including critical infrastructure, no later than the end of 2030. It is addressed to Member States, which pass it on to operators through national measures | The inventory, by function and by service                                                | The risk assessment                   |
| National telecom security laws                              | Operator duties on network security and supply chain                                                                                                                                                       | Evidence of what each vendor's function uses                                             | Compliance itself                     |
| EU 5G toolbox                                               | Supplier risk measures                                                                                                                                                                                     | Comparable records across vendors                                                        | Supplier risk profiles                |
| Cyber Resilience Act                                        | Security of products with digital elements, with an SBOM                                                                                                                                                   | The CBOM beside the SBOM the act already asks for                                        | Conformity assessment                 |

#### 11.1 The ATIS 3GPP-5G CBOM Profile

ATIS, the Alliance for Telecommunications Industry Solutions, publishes the [3GPP-5G CBOM Profile, version 1.0.0](https://github.com/atisorg/Telecom-CBOM-Profiles/tree/main/profiles/3gpp-5g/1.0.0), through its Quantum-Safe Communications and Infrastructure Initiative (QSCII). The profile is written for CycloneDX 1.7. It defines a property taxonomy, `atis:telecom5g`, and uses 3GPP TR 33.938 V19.2.0 as its cryptographic inventory baseline.

The ATIS profile sets out how to write a 5G CBOM. It names network functions and reference points, places them in CycloneDX, and states how each protocol or function in TR 33.938 is represented. It does not require any cryptographic fact to be present. In the terms of Publication 2, it is a modelling convention, not a disclosure profile. It agrees with Release 1 that a judgement stays out of the CBOM: version 1.0.0 removed its earlier PQC risk level because no assessment method stood behind it.

The two pieces of work fit together. An ATIS binding is a CycloneDX service that represents one reference point, and the dependency graph records the protocols beneath it. Publication 3 (14.3) places an interface in the same way. One record can therefore carry the ATIS binding properties and the baseline attributes on the same service, and a tool can evaluate it against both. Annex B maps the ATIS terms to the methodology terms.

Three differences need to be agreed before such a record is easy to write:

-   **Reference point names.** ATIS writes `N32-c` and names each service-based interface by its service, such as `Nausf_UEAuthentication`. The network function profile (8.1) writes `n32-c` and uses `sbi`, qualified by a service name such as `nudm`. One shared list of names would serve both.

-   **Lifecycle stages.** ATIS has two scopes, vendor and deployed. A deployed ATIS CBOM can hold configured values and observed values in one document. Release 1 keeps each stage in its own record and joins the records.

-   **The implementing library.** The baseline requires the library that implements each interface (`interface-disclosure#I9`). The ATIS profile has no property for it.

### 12. Positions and open work

#### 12.1 Release 1 positions this document starts from

| Position                                                                                                                                     | Ratified in           |
|------------------------------------------------------------------|----------------------------------|
| The vendor states the intrinsic data of an interface; the operator states the payload it conveys, in its own data register.                  | Publication 2, row 26 |
| A sector profile extends a Release 1 profile, directly or through another, and adds only rules specific to its sector.                       | Publication 3, row 27 |
| A system record cites its product records by link and digest, and their verdicts are reported beside its own.                                | Publication 2, row 37; Publication 3, row 32 |
| Boundaries inside a subject, such as zones and operator boundaries, stay sector rules.                                                       | Publication 3, row 21 |
| A public and a restricted variant of one record; the restricted profile derives from the public one by tightening.                           | Publication 2, row 23 |
| A deployment record names what terminates each interface's cryptography (interface-disclosure\#I14, required by Deployment Disclosure v0.3). | Publication 2, row 41 |

#### 12.2 Positions proposed in this document

| Position                                                                                                                                | Chapter    |
|-------------------------------------------------------------------------------|---------------------|
| A reference point is an attribute of an interface, naming the reference point and its governing specification beside the protocol name. | 4, 8.1     |
| Interconnect is read from both ends. Each operator describes its own end.                                                               | 4          |
| A network function the operator runs has a vendor product record and an operator deployment record. The platform beneath has its own.   | 4          |
| The service assurance profile records the operator boundary and the component that guards it.                                           | 8.2        |
| This document cites the telecom paper and does not replace it.                                                                             | Decision 1 |
| Behind a service mesh, the deployment record names the platform interface that terminates the network function's cryptography.          | 4, 8.4     |

#### 12.3 Open work

-   Review the service assurance profile and its record (8.2, 10).

-   Review the network function profile (8.1) and the Open5GS records (10.2, 10.3).

-   Build Open5GS v2.8.0 and confirm the library versions and negotiated values in its record, and ask the Open5GS maintainers to review it.

-   Use terminatedBy in the service assurance record where a mesh terminates a network function's SBI (8.2, 8.4).

-   Complete the reference point catalogue (Annex A). Check the post-quantum status against TR 33.703 itself, and confirm the SIM OTA key lengths. The O-RAN E2 requirement is resolved: E2 uses IPsec.

-   Approach GSMA PQTN to co-own this document (decision 6).

Annexes
-------

### A. Reference point catalogue

A first set of rows. Post-quantum status as of December 2026.

| Reference point            | Specification        | Cryptography                                 | Post-quantum status                                                                                                                           | In CycloneDX                                |
|-----------------|-----------------|-----------------|---------------------------------|-----------------|
| N32-c                      | TS 33.501            | TLS between SEPPs                            | Libraries offer hybrid key exchange. TS 33.210 does not yet name a post-quantum group for TLS 1.3, and it does not exclude one. TR 33.703 (V20.1.0) concludes that normative work should consider RFC 9954, draft-ietf-tls-mlkem and draft-ietf-tls-ecdhe-mlkem. Enabling hybrid key exchange is a configuration agreed with each partner | One interface of the SEPP, protocol TLS     |
| N32-f                      | TS 33.501            | PRINS: JWE and JWS, or TLS                   | With PRINS, depends on N32-c for its keys. With TLS, as N32-c                                                                                 | One interface of the SEPP                   |
| Service-based interfaces   | TS 33.501            | TLS and OAuth 2.0                            | As N32-c for TLS. The post-quantum status of the OAuth 2.0 access token depends on how the token is protected: a MAC-protected token (for example HS256) is not exposed to a quantum attack in the way a signed token is, and a signed token depends on ML-DSA for JOSE (RFC 9964) | One interface per exposed service           |
| SUCI                       | TS 33.501            | ECIES with X25519 or P-256                   | No post-quantum profile yet. TR 33.703 recommends at least one standalone and at least one hybrid post-quantum scheme for normative work; the algorithms are not yet selected. The null scheme remains allowed | An interface of the UDM and of the device   |
| N2, N3 and other transport | TS 33.210, TS 33.310 | IPsec with IKEv2; DTLS is also allowed on N2 | No post-quantum option yet. For IKEv2, TR 33.703 lists RFC 9242 (intermediate exchange), RFC 9370 (multiple key exchanges), RFC 7383 (fragmentation) and draft-ietf-ipsecme-ikev2-mlkem. The ML-KEM document is still an Internet-Draft | One interface per protected link            |
| O-RAN management plane     | O-RAN ALLIANCE       | NETCONF over SSH or TLS, with mutual authentication mandatory | Libraries offer hybrid key exchange                                                                                                           | One interface of the O-RU, O-DU or O-CU     |
| E2                         | O-RAN ALLIANCE       | IPsec                                        | O-RAN WG11 has post-quantum work items; no O-RAN specification yet names a post-quantum option                                                | One interface of the RIC and of the E2 node |
| SIM over-the-air           | ETSI TS 102 225      | Symmetric keys                               | Symmetric; key length to confirm                                                                                                              | An interface of the SIM product record      |
| Remote SIM provisioning    | GSMA SGP.22, SGP.32  | ECDSA and ECDH                               | None in SGP.22 or SGP.32 yet; GSMA PQTN is running a specification impact analysis across GSMA specifications, with a table of affected specifications promised before the end of 2026                            | An interface of the eUICC and of the server |

### B. Telecom terms and methodology terms

Rows that start with ATIS give the nearest methodology term for a term in the ATIS 3GPP-5G CBOM Profile (11.1).

| Telecom term                         | Methodology term                                    | Note                                                                                                              |
|-----------------------|-----------------------------|-----------------------------------------------|
| Network function                     | Subject of a product record                         | One record per release                                                                                            |
| Reference point                      | Interface                                           | The proposed attribute names it (8.1)                                                                             |
| PLMN                                 | One side of an operator boundary                    | `boundary` is `inter-plmn`, `plmn-to-intermediary` or `plmn-to-npn` where the connection leaves it |
| SEPP, security gateway, IPX provider | Target of `proxiedBy` | A component of the system record                                                                                  |
| Service                              | An entry in `services`    | Named as the operator's service model names it                                                                    |
| Network slice                        | None yet                                            | To decide: a service, or a coverage statement                                                                     |
| Telco cloud, NFVI                    | Subject of a deployment record of a platform product, or of a provider's service record for a managed telco cloud | Cited by the deployment record                                                                                    |
| ATIS binding                         | Interface                                           | A CycloneDX service that names one reference point in `atis:telecom5g:binding`. The network function profile names the reference point in `referencePoint` (8.1) |
| ATIS vendor CBOM                     | Product record, stage `implemented`                 | `atis:telecom5g:cbom.scope` is `vendor`. The ATIS `crypto.supported*` values correspond to the attributes with the `Supported` suffix |
| ATIS deployed CBOM                   | Deployment record, stage `configured` or `observed` | `atis:telecom5g:cbom.scope` is `deployed`. ATIS can combine both stages in one document; Release 1 keeps them in separate records |
| ATIS effective value                 | A value at the `observed` stage                     | The nearest match. ATIS also counts a value as effective when it is enforced, without an observation |

### C. Mapping from the telecom paper

| Paper section | Use case                            | Here                              |
|------------------|-------------------------------------------|---------------------------------------|
| 3.1.1         | PQC readiness                       | Chapter 6; PQC Migration          |
| 3.1.4         | Reference points as dependencies    | Chapters 4 and 8.1                |
| 3.2.1         | Supply-chain risk management        | Chapter 6; baseline               |
| 3.2.2         | Vulnerability management            | Chapter 6; the baseline (I9, R2, R3) |
| 3.2.3         | Regulatory and compliance reporting | Chapters 6 and 11                 |
| 3.2.4         | Service assurance                   | 8.2 and 10.1                      |
| 3.3           | Cloud-native function lifecycle     | Chapters 4 and 7                  |
| 3.3           | O-RAN governance                    | Chapter 6; 8.1                    |
| 3.3           | Infrastructure exposure             | Chapter 4: the platform's deployment or service record |
| 3.3           | Third-party change impact           | Chapter 7                         |
| 3.4           | Procurement                         | Chapter 6; 8.3                    |

### D. Example documents

In [`drafts/telecom-service-assurance/`](../../drafts/telecom-service-assurance/) in the repository: the service assurance profile, the SEPP 5.1.0 product record and its SBOM, the roaming interconnect system record, and its two non-conforming variants. In [`drafts/telecom-network-function/`](../../drafts/telecom-network-function/): the network function profile, the Open5GS SEPP v2.8.0 product record and its SBOM, the deployment record, and one non-conforming variant of each record.

Decisions
---------

1.  **Relation to the telecom paper.** Whether this document replaces the paper's use-case material, or the paper stays as a separate position paper that this document cites. Proposed: the paper stays, and Annex C maps its use cases to this document.

2.  **Reference points as an interface type.** Whether a reference point is a new value in the interface vocabulary, or an attribute that names the standard behind an existing interface type. Proposed: an attribute (8.1).

3.  **Product or deployment for cloud-native functions.** Where the vendor's record ends and the operator's begins when the operator runs the vendor's software on its own platform. Proposed: three records, for the vendor, the operator and the platform (4).

4.  **SIM and eSIM estates.** Whether they belong here or in a future IoT and devices domain document, since both deal with keys fixed at issue. Release 1 now has the IoT Device Estate profile for device models. Proposed: SIM estates stay here and follow IoT Device Estate, because a SIM or eSIM is a device model in a fleet (question register, R2-24). The subject of the IoT Device Estate record is the UICC or eUICC model, written by its manufacturer; the operator's profile on the card is described separately.

5.  **A real product.** Whether to build the first example on an open-source 5G core function. Decided: the Open5GS SEPP (10.2).

6.  **Ownership.** Whether to approach a telecom industry body to co-own the document.
