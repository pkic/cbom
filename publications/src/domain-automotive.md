CBOM Profiles — Application domain: Automotive
==============================================

Working Draft 0.1 · Nov 26, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of road vehicles and the infrastructure around them: electronic control units (ECUs) and in-vehicle networks, over-the-air updates, vehicle-to-everything communication, electric vehicle charging, and the back-end services that manage vehicles. It is written for readers outside the working group: vehicle manufacturers, suppliers of ECUs and software, charging operators, type-approval authorities and technical services.

Automotive is a domain of its own for four reasons:

-   A vehicle stays on the road for fifteen years or more. Its cryptography is fixed at design, years before the vehicle is sold, so a vehicle designed today will still be verifying signatures well into the 2040s.

-   Many ECUs have tight limits on memory, processing and bus bandwidth. Post-quantum signatures and keys are much larger than the ones they replace, so these limits decide what can move. The domain is close to operational technology and to IoT Device Estate in this respect.

-   Several large PKIs serve the sector: the credential systems for vehicle-to-everything communication, the charging PKIs (several V2G root PKIs, linked by cross-certification), and the manufacturers' own PKIs for updates and diagnostics. Each has many verifiers that must all accept a new algorithm before signers can use it.

-   Type approval already requires a cybersecurity management system and a software update management system. A CBOM can serve as evidence in processes that exist.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **the vehicle**: ECUs, in-vehicle networks, gateways and telematics units;

-   **updates**: over-the-air and in-workshop software updates;

-   **vehicle-to-everything communication** between vehicles, roadside units and back ends;

-   **electric vehicle charging**, including Plug and Charge, both the vehicle's end and the charging station's end;

-   **back-end services**: telematics, remote functions and fleet management.

Charging is included here, although it also sits at the edge of operational technology. A charging session is a conversation between a vehicle and a station, and the vehicle's end cannot be described without the station's. The charging station's own grid side, its link to the grid operator, stays with the operational technology document.

The readers are:

| Reader | What they decide |
|---|---|
| Vehicle manufacturers | Which ECUs and links can move on the current platform, and which wait for the next |
| ECU and software suppliers | What to disclose about an ECU or a software stack |
| Charging operators and station manufacturers | When stations can accept new certificates and algorithms |
| Operators of sector PKIs | When every verifier can accept signatures under a new algorithm |
| Type-approval authorities and technical services | Whether the evidence for a cybersecurity or update management system covers cryptography |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar ECUs can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. For an ECU, the interfaces include each in-vehicle bus it talks on, its diagnostic access, the channel that delivers its updates, and the store where it keeps its keys. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library or hardware that implements them.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to vehicles.

3. What is different about cryptography in automotive
------------------------------------------------------

**Lifetimes are long and fixed early.** A platform's cryptography is chosen years before production starts, and the vehicles built on it stay in service for fifteen years or more. A manufacturer therefore reads the transition dates of NIST IR 8547 and, in Europe, the NIS Cooperation Group's post-quantum roadmap against the last day a vehicle will be in service, not the day it is sold. CNSA 2.0 applies to US national security systems, so it is relevant only to vehicles procured for national security use.

**ECUs are constrained.** A small ECU may have too little memory to hold a post-quantum public key, too little processing to verify a post-quantum signature in the time allowed, or a bus too narrow to carry one. CAN frames, for example, carry a few bytes, and message authentication on them uses truncated symmetric tags for that reason. IoT Device Estate records these as hard limits of the device model, so that a policy can tell an ECU that will never move from one that needs only a software update.

**Update signing is the root of trust.** The algorithm an ECU uses to verify its updates decides whether anything else on it can migrate. Release 1 records whether this verifier can be replaced with `verifierReplaceable`, which has three values. With `in-field`, an ordinary update can replace the verifier and its trust anchor, so the ECU can move to post-quantum signatures in service. With `bootloader-update`, the verifier sits in a flash bootloader that can be replaced only by updating the bootloader itself. In this case the move is possible, but a failed bootloader update can leave the ECU unusable, so manufacturers may restrict it to workshop conditions or rely on a memory design that keeps a second copy of the bootloader. With `not-replaceable`, the verifier is fixed, for example in boot ROM, and the ECU stays on its algorithm until it is replaced. Publication 2, position 46, places the update verification facts in the change core: `change-core#I19` requires the algorithm (`updateVerificationAlgorithm`, MUST) and `change-core#I20` asks whether it can be replaced (`verifierReplaceable`, SHOULD). Every device profile therefore records them in the same way.

**Symmetric cryptography carries most of the in-vehicle traffic.** Message authentication between ECUs is usually symmetric, so it is not exposed to a quantum computer at the key sizes in use. What may be exposed is how the symmetric keys are distributed, and the signatures on updates and diagnostics. Key distribution is sometimes symmetric, as with the key-update protocol of the Secure Hardware Extension (SHE), which uses AES only, and sometimes asymmetric, through a key-master ECU or a back end. A record that lists only the bus authentication misses the exposure.

**Several PKIs, each with many verifiers.** Each sector PKI can move to a new algorithm only when enough verifiers accept it, and its verifiers are in vehicles and stations that change slowly. The decision is the PKI operator's, but the facts are in each participant's records.

4. Automotive in the methodology's terms
-----------------------------------------

| Automotive term | Record | Written by |
|---|---|---|
| An ECU model and software release | Product record, under IoT Device Estate | The supplier |
| A vehicle platform | System record, citing the records of its ECUs | The manufacturer |
| A vehicle in service | Deployment record of a deployed device, where needed | The manufacturer or fleet operator |
| A charging station model | Product record | The station manufacturer |
| A charging network | Deployment record of the operator's stations, citing the station product records. A central system (CSMS) that a provider offers to other operators as a managed service has a service record | The charging operator, or the CSMS provider |
| A sector PKI | Deployment record of what the operator runs, or a service record where the PKI is offered as a managed service. Each participant records its own end, as for a payment scheme | The PKI operator and each participant |
| A telematics back end | Service record | The manufacturer or its provider |

5. Protocols and their cryptography
-----------------------------------

| Protocol or mechanism | Where | Governing specification | Cryptography | Quantum exposure |
|---|---|---|---|---|
| Secure Onboard Communication (SecOC) | Between ECUs on CAN, CAN FD and automotive Ethernet | AUTOSAR SecOC | Usually truncated symmetric message authentication codes, often AES-CMAC, with freshness values. SecOC also allows an asymmetric authenticator (a signature), which cannot be truncated and is rare on CAN | Not exposed, if keys are 128 bits or more. Key distribution may be exposed |
| TLS and IPsec | Telematics unit to back end | IETF | Key exchange, certificates and symmetric ciphers | Key exchange and certificates exposed |
| Vehicle-to-everything messages | Vehicle to vehicle and to roadside units | IEEE 1609.2 and ETSI TS 103 097, with the US Security Credential Management System and the EU C-ITS Credential Management System | ECDSA signatures on broadcast messages, with short-lived pseudonym certificates; ECIES encryption, for example when certificates are provisioned | Signatures and encryption exposed |
| ISO 15118 charging communication | Vehicle to charging station | ISO 15118-2 and ISO 15118-20 | TLS with certificates from the charging PKIs; Plug and Charge contract certificates. ISO 15118-2 makes TLS mandatory only for Plug and Charge, so sessions that use external identification means (EIM) may run without it. ISO 15118-20 requires TLS for every session | Key exchange and signatures exposed |
| Software updates | Back end to vehicle, and inside the vehicle | UN Regulation No. 156, ISO 24089, and often the Uptane Standard | Signatures on update metadata and images, verified in the vehicle | The verifier is exposed if it is RSA or ECDSA |
| Diagnostic authentication | Workshop tool to ECU | ISO 14229-1:2020 (UDS) Authentication service 0x29, or the manufacturer's own scheme | Challenge and response, often with certificates | Depends on the scheme |
| Key stores | In the ECU, often a hardware security module or secure element | — | Key wrapping and storage | Symmetric keys and, on connected ECUs such as telematics, V2X and charging units, asymmetric identity keys for TLS, V2X and Plug and Charge |

The EU makes ISO 15118-20 a legal requirement for charging stations. Under Commission Delegated Regulation (EU) 2025/656, which amends the Alternative Fuels Infrastructure Regulation (AFIR), every public or private Mode 3 and Mode 4 charging point that is installed or renovated from 1 January 2027 must support ISO 15118-20. From that date, charging points that offer Plug and Charge must support both ISO 15118-2 and ISO 15118-20. The obligation falls on the charging station, not on the vehicle, but it means that the TLS and certificate handling of ISO 15118-20 will be present at every new charging point that a vehicle meets.

This draft proposes five protocol names for the working group's list in Publication 2, Annex C.2: `SecOC`, `IEEE 1609.2`, `ISO 15118-2`, `ISO 15118-20` and `Uptane`. They are written as their specifications write them, as the names on the list are. Until a name is added, a record states `other` with a pointer to the specification. `IEEE 1609.2` names the security layer of vehicle-to-everything messages. `ISO 15118-2` and `ISO 15118-20` name the application protocol, which runs over TLS, and the TLS channel is itself an interface with `protocol` = `TLS`. The CycloneDX cryptography registry covers algorithms and curves only, so it does not apply to protocol names.

6. Automotive use cases
-----------------------

| Use case | Who decides, and what | Profile |
|---|---|---|
| ECU procurement | A manufacturer: whether a supplier's disclosure is complete enough to compare ECUs | Procurement (Release 1), with IoT Device Estate, once the ECU is implemented (7) |
| Type approval | A manufacturer: what evidence to supply for its cybersecurity and update management systems, and a technical service: whether it covers cryptography | System Disclosure for the platform, with the ECU records |
| Platform migration | A manufacturer: which ECUs and links can move on the current platform, and which wait for the next | IoT Device Estate, read over the platform's system record |
| Fleet migration in service | A manufacturer: which vehicles can be updated over the air to new algorithms | IoT Device Estate, with deployment records where needed |
| PKI migration | A PKI operator: when enough verifiers accept new signatures for signers to use them | Each participant's records, read by a readiness policy (9) |
| Charging interoperability | A charging operator: whether its stations and the vehicles that use them can move together | Product records of stations, with the vehicle's records |

7. Records across the life of a vehicle
---------------------------------------

**Platform design.** The manufacturer chooses the cryptography of the platform. At this stage its choices are requirements, which belong in the manufacturer's technical specification or tender, and a later record can point to them as context. Release 1 does not accept a record at the `intended` stage (Publication 2, position 33), and a system record records what a design configures as delivered (Publication 2, 5.6). The first system record is therefore the one for the production release.

**ECU sourcing.** At nomination, years before start of production, the ECU does not yet exist as built, and Procurement accepts only a product at `implemented` (Publication 2, 6.8). The manufacturer therefore states its cryptographic requirements in the request for quotation, and the supplier answers with a design document, which a later record can point to as context. From the B-sample or C-sample onwards, and at production release, each supplier writes a product record at `implemented` for its ECU and software release, and the manufacturer evaluates it under Procurement and IoT Device Estate.

**Type approval.** The manufacturer supplies its cybersecurity and update management evidence. The platform's system record, with its ECU records, shows the cryptography that evidence relies on.

**Production.** The system record is fixed for each production release of the platform. Vehicles usually do not need records of their own, because the platform's record describes them.

**Updates in service.** Each update produces new product records for the ECUs it changes, and a new system record for the platform. A vehicle that has not received an update is described by the earlier record, which is why a fleet migration may need deployment records of which vehicles run which release. One record for each vehicle is impractical at fleet scale. The working group decided on 12 December 2026 that one deployment record may describe all the vehicles that run the same software configuration, with its description naming the configuration by its RXSWIN (question register, R2-41). This is close to the reserved subject type `estate-subset` (Publication 2, Annex C.2), so the decision will be revisited when that type is defined, and the automotive records will then move to it.

**End of support.** When the manufacturer stops offering updates for a platform, the record says so with `updateSupportStatus` = `ended` (IoT Device Estate). From then on, the vehicles keep their algorithms for the rest of their lives.

8. Profiles automotive relies on
--------------------------------

### 8.1 ECU extension of IoT Device Estate (proposed, for the future devices document)

An ECU is a device model, so IoT Device Estate applies. The extension would add the facts that decide whether an ECU can move:

-   **bus limits**: IoT Device Estate already records the largest frame the device's link allows, in bytes (`resourceLimits`, `iot-device#P1`), and `integrationConstraints` with the category `performance` can record the effect of verification time. The extension would add only what these do not cover: one limit for each bus, where an ECU has several, and a verification-time budget, such as a start-up or wake-up deadline;

-   **signature verification limits**: the largest public key and signature the ECU can hold and verify, and in how much time;

-   **the update verification algorithm**, and whether it can be replaced in service. The change core requires the algorithm (`change-core#I19`) and asks whether it can be replaced (`change-core#I20`), as Publication 2, position 46, states, so the extension cites those rules rather than repeating them.

The extension belongs in the future devices document, beside the medical device, payment card and terminal extensions. This draft states what automotive needs from it.

### 8.2 System Disclosure for a vehicle platform

A vehicle platform is a system of ECUs and links, so System Disclosure applies without change. The system record cites each ECU's product record and lists every interface of each ECU, with `designUse` (Publication 2, position 37). For each SecOC interface in use, `keysProvidedBy` names the component that provides its keys, such as a key-master ECU, whose own key-distribution interface and algorithm then appear in the record.

### 8.3 The change core

The change core already records whether a change can be made, who can make it and what approval it triggers. The change core accepts products and managed services, not systems, so a platform's system record cannot carry these facts. On each ECU's product record, `certificationImpact` (I17) records whether enabling a planned change would trigger a re-test or re-certification, and `impactedCertification` (I18) names the certification, for example UN Regulation No. 155 or No. 156 type approval. Type approval is granted for a vehicle type, so the consequence for the vehicle type is decided outside the CBOM, in the impact assessment that the manufacturer's update management system carries out under UN Regulation No. 156. That assessment identifies type-approval-relevant software by its RX software identification number (RXSWIN).

9. Policies in automotive
-------------------------

**Algorithm transition against service life.** The NIST IR 8547 schedule, read against the last day the platform's vehicles will be in service. An ECU whose algorithm will be disallowed before the end of service, and whose verifier cannot be replaced, is flagged. The schedule is `mechanical`; the expected service life is an input that the manufacturer supplies.

**PKI readiness.** The policy extends the readiness-gap method of Publication 2, 10.4, over the participants of a sector PKI. It selects their interfaces by `verifierPopulation` = `scheme-members` and `trustDomain` = `scheme-administered`, and places each participant in the method's classes: whether it can verify the new algorithm (`capable`), whether its configuration allows it (`capable-not-enabled` where it does not), and whether it does (`enabled-not-negotiated` where it is allowed but not yet used). The result says when signers can start using it. The shape is the same as the scheme-readiness policy of the financial services document and the exchange-readiness policy of the healthcare document, and the three should be written once.

10. Worked examples
-------------------

### 10.1 An open-source charging stack: EVerest (proposed first)

**EVerest**, the open-source charging station software, is the proposed first example. It implements ISO 15118 with TLS and the charging PKIs, its source is public, and a charging station shows both sides of the domain: the vehicle-facing interface under ISO 15118 and the back-end interface to the charging network. It is also the place where automotive meets operational technology.

### 10.2 Uptane (proposed)

An **Uptane** example would show the update path: the metadata roles, the signature algorithms each role uses, and where the verifier sits in the vehicle. It would follow the metadata model of the Uptane Standard, version 2.1.0, and use a maintained client, chosen after its status has been checked. The Python reference implementation documents testing only on Python 2.7, 3.5 and 3.6, which are no longer supported, so it may not reflect the current Standard. It is the example that tests the update verification facts of 8.1.

### 10.3 An illustrative ECU (proposed)

An illustrative gateway ECU with SecOC on CAN FD, a telematics link with TLS, and a boot-ROM verifier that cannot be replaced (`verifierReplaceable` = `not-replaceable`). It would show an ECU whose bus traffic is fine, whose telematics can move by update, and whose update signing cannot move at all.

11. Standards and regulation
----------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| UN Regulation No. 155, cybersecurity and cybersecurity management system | In the EU, mandatory for new vehicle types since 6 July 2022, and for all new vehicles since 7 July 2024. Other contracting parties set their own dates. A platform's system record evidences the cryptography behind the mitigations | The management system and the risk assessment |
| UN Regulation No. 156, software update and update management system | In the EU, mandatory for new vehicle types since 7 July 2024, and for all new complete vehicles from 7 July 2026; completed (multi-stage) vehicles follow from 7 July 2029. Other contracting parties set their own dates. A record of the update interface states how updates are signed and verified | The update management processes |
| ISO/SAE 21434:2021 (a second edition is in preparation) | The engineering standard used to meet UN Regulation No. 155. A product record evidences the cryptographic outcome of its activities | The processes themselves |
| ISO 24089:2023, with Amendment 1:2024 | The engineering standard used to meet UN Regulation No. 156. The update interface's record supplies the cryptographic facts | The processes themselves |
| EU Cyber Resilience Act | Vehicles type-approved under Regulation (EU) 2019/2144 are excluded (Article 2(2)(c)), and products within the scope of Regulation (EU) No 168/2013 (two- and three-wheel vehicles and quadricycles) are excluded by Delegated Regulation (EU) 2025/1535, adopted under Article 2(5), except pedal-operated L1e vehicles. Charging equipment is not a vehicle, so the CRA applies to it, and the register's CRA questions apply to charging stations | The conformity assessment |
| IEEE 1609.2, ETSI TS 103 097 and the credential management systems | The algorithms of each participant's end of the vehicle-to-everything PKI | The PKI's certificate policy |
| ISO 15118 | The algorithms and certificates on the charging interface | The charging PKIs' certificate policies |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2, position 18 |
| Records cite each other by link and digest, and are joined, not merged. | Publication 2, position 3 |
| The baseline does not accept the `intended` stage. | Publication 2, position 33 |
| A system record lists every interface of the product records it cites, with whether the design uses it and the component that provides its keys. | Publication 2, position 37 |
| The change core and PQC Migration share `certificationImpact` (I17) and `impactedCertification` (I18). | Publication 2, position 42 |
| The change core requires the update verification algorithm (`change-core#I19`, MUST) and asks whether it can be replaced (`change-core#I20`, SHOULD). | Publication 2, position 46 |
| The baseline defines `integrityProtection` on storage interfaces (`interface-disclosure#I15`, MAY). | Publication 2, position 47 |
| Each document declares its subject type, so a CBOM can describe a device model or a deployed device. | Publication 3, position 28 |
| An IoT profile extends the change core and is not a depth of the PQC migration family. | Publication 3, position 30 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| An ECU is a device model under IoT Device Estate, with an ECU extension in the future devices document. | 4, 8.1 |
| A vehicle platform is a system record citing the records of its ECUs. Vehicles in service need records of their own only for fleet migration. | 4, 7 |
| Charging is part of this document. The charging station's grid side stays with the operational technology document. | 1 |
| A sector PKI is read through each participant's own records, as a payment scheme is. | 4, 9 |
| The update verification algorithm, and whether it can be replaced, is the first fact to establish for every ECU. | 3, 8.1 |

### 12.3 Open work

1.  Build the EVerest product record from its source.

2.  Send the needs in 8.1 to the future devices document.

3.  Add UN Regulations No. 155 and No. 156, ISO/SAE 21434, ISO 24089 and the CRA questions for charging equipment to the regulatory sufficiency register.

4.  Propose the protocol names in chapter 5 for addition to the protocol list in Publication 2, Annex C.2.

5.  Write the readiness policy once, for payment schemes, health information exchanges and sector PKIs.

Annex A. Automotive terms and methodology terms
-----------------------------------------------

| Automotive term | Methodology term |
|---|---|
| ECU | A product, a device model under IoT Device Estate |
| Vehicle platform, E/E architecture | A system record |
| Vehicle | A deployed device, where a record is needed |
| In-vehicle bus (CAN, CAN FD, automotive Ethernet) | An interface of each ECU on the bus, listed in the platform's system record with `designUse` and, where in use, `keysProvidedBy` |
| Over-the-air update | A new product record; `updateMechanism` and `updateAuthority` on the update interface |
| Secure boot, boot ROM verifier | Not the update verification facts, which cover the check of an update before it is installed (8.1; Publication 2, position 46). Secure boot checks the image at every start, and it may use a different algorithm from the update check. It can be recorded on the storage interface that holds the image, with `integrityProtection` (`interface-disclosure#I15`; Publication 2, position 47). Whether the boot verifier can be replaced is not covered, and is a need for the devices document |
| Pseudonym certificate | A certificate on the vehicle-to-everything interface |
| Plug and Charge contract certificate | A certificate on the charging interface |
| Type approval | Not a record. On an ECU's product record, `certificationImpact` and `impactedCertification` record whether a change would trigger re-certification under it |
