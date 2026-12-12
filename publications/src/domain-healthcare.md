CBOM Profiles — Application domain: Healthcare
==============================================

Working Draft 0.1 · Nov 26, 2026 · \@Mike

Purpose
-------

This draft covers the cryptography of healthcare: connected medical devices, hospital clinical systems, the exchange of health information between organisations, and the services that hold health records. It is written for readers outside the working group: medical device manufacturers, hospital clinical engineering and security teams, operators of health information exchanges, notified bodies and regulators.

Healthcare is a domain of its own for four reasons:

-   Medical devices stay in service for ten years or more. A manufacturer usually handles a change to a device's cryptography within its quality system, after a risk assessment, and needs a new submission to the regulator only in some cases. Even so, the manufacturer's validation effort, the device's hardware resources and the hospital's change windows limit how quickly a device can change. For each device model, a hospital usually chooses between updating it, replacing it, shielding it behind something else, or accepting the risk. That is the decision IoT Device Estate was written for.

-   Health data must stay confidential for decades. Harvest-now-decrypt-later is therefore a real concern for every interface that carries it, unlike payment data, which loses its value quickly.

-   The United States requires by law an SBOM in the premarket submission for a cyber device, and other regulators recommend one. A CBOM that cites its SBOM fits a process that exists.

-   Hospitals do not write the product records of their devices. They depend on what manufacturers disclose, and they buy devices through procurement.

This is a working draft. It sits outside Release 1 and starts from the positions that Release 1 ratified. Positions proposed here are listed in chapter 12.

1. Scope and readers
--------------------

The draft covers:

-   **connected medical devices**, such as imaging systems, infusion pumps, patient monitors, and implantable devices with their programmers;

-   **hospital clinical systems**, such as electronic health records, picture archiving and laboratory systems;

-   **health information exchange** between providers, payers and public health bodies;

-   **cloud services that hold health records**, as services the hospital does not run.

Genomic data platforms and research environments are out of scope for a first version. They will be considered when a member offers a worked example.

The readers are:

| Reader | What they decide |
|---|---|
| Medical device manufacturers | What to disclose about a device, and how |
| Hospital clinical engineering and security | Which devices to update, replace, shield or accept, and in which order |
| Health information exchange operators | When their participants can move to new algorithms |
| Notified bodies and regulators | Whether a submission's cryptographic documentation is complete |

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography that a product, service or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs, and two CBOMs of similar devices can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: the CBOM conforms or does not conform, and the verdict names any rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. For a medical device, the interfaces include the link to the hospital network, the link to the programmer or the companion app, the channel that delivers software updates, and the store where the device keeps patient data. For each interface, the CBOM records the protocol, the algorithms for each purpose and the library that implements them.

Records cite each other by link and digest. A reader joins them when reading and never merges them. A producer that does not want to disclose a fact can mark it as withheld, where the profile allows this, and the record can still conform.

PKI Consortium Publications 1 to 3 define all of this in full. This draft uses only what a reader needs to apply the method to healthcare.

3. What is different about cryptography in healthcare
------------------------------------------------------

**Devices live long and change slowly.** A medical device is often in service for more than a decade. A manufacturer usually handles a change to the device's cryptography within its quality system, after a risk assessment. In the United States, FDA says that a change made only to strengthen cybersecurity is likely not to need a new premarket submission. In the EU, MDCG 2020-3 Rev.1, which is written for legacy devices under Article 120 of the MDR, lists a security update as a non-significant change, provided that the device's risk/benefit ratio is not harmed. A new submission is needed only when a change could significantly affect safety or effectiveness, or, in the EU, when it is a significant change. The practical limits are usually the manufacturer's validation effort, the device's hardware resources and the hospital's change windows. IoT Device Estate records the hard limits of a device model, whether the manufacturer will still offer firmware, and whether the device's keys and update verifier can be replaced. The change core and the PQC migration profile record what enabling a planned capability would trigger in testing or certification, with `certificationImpact` and `impactedCertification` (I17 and I18).

**Health data stays sensitive for decades.** A patient record, an image or a genome stays sensitive for the patient's lifetime and often beyond. An adversary who records traffic today could read it once a quantum computer can break the key exchange that protected it. The interfaces that carry health data therefore come first, and a hospital needs to know how long the data on each interface must stay confidential. That lifetime is held in the operator's data register, which a deployment record points to (`data-register`). Release 1 defines this pointer (rule `deployment-disclosure#R3`, SHOULD, withholdable), and Publication 2, 11.6 recommends the fields that the register holds, including `confidentialityLifetime` in five bands.

**Some devices can never change.** A device whose only verifier is fixed in boot ROM (`verifierReplaceable` = `not-replaceable`) can never accept firmware signed with a new algorithm. Many devices instead have a ROM verifier that checks a second-stage bootloader, and the manufacturer can update that bootloader so that it verifies new algorithms (`bootloader-update`). Such a device can accept new firmware, although its chain of trust is still rooted in a classical signature. IoT Device Estate records the hard limits of a device model. The change core records the algorithm that verifies an update (`updateVerificationAlgorithm`, `change-core#I19`, MUST) and whether that algorithm can be replaced (`verifierReplaceable`, `change-core#I20`, SHOULD), as Publication 2 position 46 ratified. For a device that cannot replace its verifier, the choice is to shield it or to replace it.

**Clinical safety constrains timing.** A cryptographic change must not interrupt care. Whether old and new algorithms can run side by side (`transitionMode`) decides whether a hospital can move one device at a time, without a maintenance window across a ward.

**Hospitals rely on what manufacturers disclose.** A hospital cannot inspect most of its devices. It reads the manufacturer's product record and writes its own deployment record of what it has configured and observed. The hospital's record cites the manufacturer's.

4. Healthcare in the methodology's terms
-----------------------------------------

| Healthcare term | Record | Written by |
|---|---|---|
| A medical device model and software release | Product record, under IoT Device Estate | The manufacturer |
| A hospital's fleet of one model | Deployment records, citing the product record | The hospital |
| A clinical system as built in one hospital, such as a picture archive with its modalities | System record, citing the product records | The integrator or the hospital |
| A health information exchange | Each participant records its own end. The exchange operator records what it runs | Each party |
| A cloud health record service | Service record | The provider |

5. Protocols and their cryptography
-----------------------------------

| Protocol or mechanism | Where | Governing specification | Cryptography | Quantum exposure |
|---|---|---|---|---|
| DICOM (DIMSE) over TLS | Modality to archive, archive to viewer | DICOM PS3.15 secure transport connection profiles | A `TLS` interface, often with device certificates | Key exchange and certificates exposed |
| HL7 version 2 over MLLP | Between clinical systems | HL7 v2 MLLP; TLS per IHE ATNA or local policy | MLLP has no security of its own. Where TLS is applied, it is a `TLS` interface. Plaintext MLLP links are common, and such an interface declares `none` for every algorithm | Exposed where TLS is used; unprotected where it is not |
| HL7 FHIR with SMART on FHIR | Apps and systems to health record APIs | HL7 FHIR, SMART App Launch | Separate interfaces: a `TLS` interface, and a token interface (`OAuth 2.0` or `OIDC`) whose tokens the authorisation server signs. Where a client authenticates with a signed JWT, that is a further interface | TLS and token signatures exposed |
| IHE ATNA (an integration profile, not a wire protocol) | Between systems that exchange records | IHE IT Infrastructure, Audit Trail and Node Authentication (ITI-19 and ITI-20) | Node authentication by mutually authenticated TLS (ITI-19), recorded as a `TLS` interface. Audit records are sent by syslog over TLS or UDP, or as a FHIR feed (ITI-20), and each transport is an interface of its own. A node's ATNA support is a conformance claim, not a protocol | Exposed |
| Device programming links | Programmer or app to implant or wearable | The manufacturer's specification, sometimes Bluetooth Low Energy | Often proprietary, sometimes symmetric only | Depends on the device |
| Software update channel | Manufacturer to device | The manufacturer's specification | A signature over the update, verified on the device | If the verifier uses a classical signature (RSA, ECDSA or EdDSA), updates can be forged once a quantum computer exists. This is not a harvest-now-decrypt-later exposure, but a device shipped today may still be in service then |
| Stored patient data | On the device or in the archive | — | Disk or record encryption | Symmetric bulk encryption is not exposed. Key wrapping or key transport with RSA or ECC, and signatures on stored records, are exposed. See `keyWrapping` |

Release 1 records each layer of cryptography as a separate interface (Publication 2, 5.2), and names protocols from the working group's list in Publication 2, Annex C.2 (Publication 3, 14.6). `TLS`, `OAuth 2.0` and `OIDC` are already on the list. This draft proposes adding `DICOM`, `HL7v2` and `FHIR` to the list as application-layer protocol names that run over `TLS`. Until they are added, a record states `other` for these protocols, with a pointer to the protocol's specification. An audit transport such as syslog is also recorded as `other`, with a pointer to its specification. The CycloneDX cryptography registry covers algorithms and curves only, so it is not used for protocol names.

6. Healthcare use cases
-----------------------

| Use case | Who decides, and what | Profile |
|---|---|---|
| Device procurement | A hospital: whether a manufacturer's disclosure is complete enough to compare devices | Procurement (Release 1), with IoT Device Estate |
| Premarket submission | A manufacturer: what cryptographic documentation to submit, and a reviewer: whether it is complete | IoT Device Estate, with the medical device extension (8.1) |
| Fleet migration | A hospital: for each device model, whether to update, replace, shield or accept | IoT Device Estate |
| Health record protection | A records owner: which stores and links to protect first, given how long the data must stay confidential | Deployment Disclosure, read with the data register |
| Vulnerability response | A hospital: which devices an advisory about a library reaches | IoT Device Estate, through I9 with R2 and R3. The baseline lets a producer withhold I9, but IoT Device Estate does not. In the United States, the device's SBOM under section 524B supplies the same join |
| Exchange readiness | A health information exchange: when every participant can move to new algorithms | Each participant's records, read by a readiness policy (9) |

7. Records across the life of a medical device
-----------------------------------------------

**Design and submission.** The manufacturer writes a product record for each device model and software release, and relates it to its SBOM as Publication 3, 15.5 recommends. In the United States the SBOM is already part of the premarket submission for a cyber device. The CBOM can travel with it.

**Approval and deployment.** The hospital reads the product record when it buys the device. When the device is installed, the hospital writes a deployment record of what it has configured: the certificates loaded, the network it sits on, and which interfaces are enabled.

**Updates and re-approval.** A software update produces a new product record. `certificationImpact` does not describe an update that has already been made. The earlier record states it for a planned capability, and it says what enabling that capability would trigger in testing or certification.

**End of support.** When the manufacturer stops offering software for the model, the product record says so: IoT Device Estate records `updateSupportStatus` with the value `ended`. From then on, the hospital's only choices are to shield the device or replace it.

**Decommissioning.** The hospital's last deployment record states that the device's keys and stored data have been destroyed.

8. Profiles healthcare relies on
--------------------------------

### 8.1 Medical device extension of IoT Device Estate (proposed, for the future devices document)

A medical device is a device model in a fleet, so IoT Device Estate applies (question register, R2-24). The extension would add three facts:

-   **the regulatory approval** of the device. A 510(k) number identifies a clearance, not a device model, and many devices have no 510(k) number or no notified-body certificate. The extension would therefore identify the device model by its UDI-DI. FDA's GUDID holds the UDI-DI in the United States, and the Basic UDI-DI is the main key in the EU's EUDAMED database. Publication 2 position 49 already accepts a manufacturer part number with the manufacturer's name where a product has no package URL. A derived profile cannot add another accepted identifier, so the question register proposes that baseline P3 also accepts a UDI-DI with the manufacturer's name (R2-39). Approval references (510(k), PMA, De Novo or a notified-body certificate) would be optional. A medical device approval is a regulatory approval, not a security certification, so it does not belong in `productCertificationScheme` (question register, R2-35). The device is identified by its UDI-DI, and an approval reference, where one exists, is a pointer the record may carry. Whether a cryptographic change needs a new submission is not a new fact: the extension would reuse `certificationImpact` and `impactedCertification` (`change-core#I17` and `change-core#I18`), raise I17 to MUST as the substation component profile does, and define how FDA and EU change routes map to the values `none`, `retest` and `recertification`;

-   **the support end date**, after which the manufacturer offers no software. Release 1 records end of support as `updateSupportStatus`, a commitment class (`supported`, `limited`, `ended` or `never-offered`), and deliberately not as a date. The extension would keep that class, and would point to the manufacturer's published end-of-support date outside the record, in the way that `roadmapRef` keeps dates out of the CBOM. The working group confirmed this approach on 12 December 2026, because a published date can change while the pointer stays valid. The FDA premarket guidance supports it: in its version of 3 February 2026, which aligned the June 2025 text with the new quality management system regulation without changing its cybersecurity expectations, it recommends that labelling gives end-of-support information where it is known or anticipated;

-   **the clinical safety constraint** on changing cryptography in service, such as whether the device must be taken out of use to be updated.

The extension would also raise `verifierReplaceable` (`change-core#I20`) from SHOULD to MUST, as the substation component profile does, with the values `in-field`, `bootloader-update` and `not-replaceable`.

The extension belongs in the future devices document, beside the payment card and terminal extensions, and this draft states what healthcare needs from it.

### 8.2 Release 1 profiles

Procurement, Deployment Disclosure, System Disclosure and Service Disclosure apply without change.

### 8.3 Data lifetime

How long the data on each interface must stay confidential is the operator's fact, held in its data register. A healthcare policy needs it to rank interfaces. Release 1 defines how a deployment record points to the register (`data-register`, rule `deployment-disclosure#R3`), and Publication 2, 11.6 recommends the fields that the register holds. A healthcare policy reads two of them: `confidentialityLifetime`, in five bands, and `exposure`. Most clinical data falls in the top two bands, which are over 15 years and indefinite.

9. Policies in healthcare
-------------------------

**Algorithm transition, weighted by data lifetime.** The NIST IR 8547 schedule, or for EU hospitals the NIS Cooperation Group's post-quantum roadmap, read together with how long each interface's data must stay confidential (`confidentialityLifetime` in the data register). An interface that carries data needing protection beyond the expected arrival of a quantum computer is ranked before one that does not. The schedule is `mechanical`; the weighting by lifetime is `interpretive`, because the expected arrival date is a judgement.

**Fleet readiness.** For each device model, whether it can move (product record), whether the manufacturer still supports it (IoT Device Estate), and whether the hospital has moved it (deployment record). The result sorts the fleet into update, replace, shield and accept.

**Exchange readiness.** For each participant of a health information exchange, whether it can use the new algorithms, whether its configuration allows them, and whether it uses them. This is the same shape as the scheme-readiness policy of the financial services document, and the two should be written once.

10. Worked examples
-------------------

### 10.1 An open-source DICOM toolkit (proposed first)

**DCMTK**, the open-source DICOM toolkit, is a good first example. It implements DICOM network communication with TLS through OpenSSL, it is used in many imaging products, and its source is public. The record would show a DICOM TLS interface whose key exchange and certificate algorithms depend on the OpenSSL version and configuration underneath.

### 10.2 An open-source FHIR server (proposed)

**HAPI FHIR** would show a FHIR API protected by OAuth 2.0 and OpenID Connect, where the signature algorithm of the tokens matters as much as TLS. HAPI FHIR has no built-in authorisation server, so its own record would show the token interface as `deployment-defined` or `peer-defined`. To show the token side, the example would pair HAPI FHIR with a record of an authorisation server, such as the Keycloak records that Release 1 already contains, and join the two in a system or deployment record.

### 10.3 An illustrative infusion pump (proposed)

An illustrative device-model record, with a verifier fixed in boot ROM (`verifierReplaceable` = `not-replaceable`) and ended support (`updateSupportStatus` = `ended`), to show a device that can only be shielded or replaced.

11. Standards and regulation
----------------------------

| Source | What it asks for that a CBOM can supply | What stays outside the CBOM |
|---|---|---|
| US Federal Food, Drug, and Cosmetic Act, section 524B | For premarket submissions made on or after 29 March 2023, a submission for a cyber device must include a plan to monitor, identify and address postmarket vulnerabilities; processes that provide a reasonable assurance that the device and related systems are cybersecure; and an SBOM. A CBOM that cites the SBOM adds the cryptography per interface | The manufacturer's processes and the regulator's assessment |
| FDA guidance on cybersecurity in medical devices | The guidance "Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions", issued on 3 February 2026 to replace the version of 27 June 2025, describes the documentation FDA expects, including encryption, authentication, firmware signing and key management. A product record supplies the facts for each interface | The threat model and the risk assessment |
| EU Medical Device Regulation and In Vitro Diagnostic Regulation, with MDCG 2019-16 | IT security requirements across the device's lifecycle. For products that are medical devices or IVDs, the Cyber Resilience Act does not apply (Article 2(2)(a) and (b)), and the MDR and IVDR govern. Health software that is not a medical device falls under the CRA, and EHR systems also fall under the EHDS Regulation | The conformity assessment |
| IEC 81001-5-1 | Security activities across the lifecycle of health software. A product record evidences the cryptographic outcome | The processes themselves |
| HIPAA Security Rule, proposed update of 6 January 2025 | The proposal would require an inventory of technology assets that handle electronic protected health information (ePHI), and encryption at rest and in transit. It is not final. Final action was projected for July 2027 in the Unified Agenda, as reported in July 2026. Deployment records would supply the cryptographic part of the inventory | The rest of the inventory, such as owners and network maps |
| NIS2, through national transposition | Healthcare providers are covered entities (Annex I). Manufacturers of medical devices and IVDs are also covered (Annex II, point 5(a)), as are manufacturers of devices on the public health emergency critical devices list (Annex I). The cryptography policy questions of the regulatory sufficiency register apply | The entity's policy and procedures |
| European Health Data Space Regulation, Regulation (EU) 2025/327 | Requirements on the security of electronic health record systems. The regulation entered into force on 26 March 2025. Cross-border exchange applies from March 2029 for patient summaries and ePrescriptions, and from March 2031 for medical images, laboratory results and hospital discharge reports. To be mapped in the regulatory sufficiency register | — |

12. Positions and open work
---------------------------

### 12.1 Release 1 positions this draft starts from

| Position | Ratified in |
|---|---|
| Facts go in the CBOM, and judgements go in a versioned policy. | Publication 2, position 18 |
| Records cite each other by link and digest, and are joined, not merged. | Publication 2, position 3 |
| Each document declares its subject type, so a CBOM can describe a device model or a deployed device. | Publication 3, position 28 |
| An IoT profile extends the change core and is not a depth of the PQC migration family. | Publication 3, position 30 |
| The operator's data register holds what data each interface carries, linked by a context pointer. | Publication 2, positions 26 and 28 |

### 12.2 Positions proposed in this draft

| Position | Chapter |
|---|---|
| A medical device is a device model under IoT Device Estate, with a medical device extension in the future devices document. | 4, 8.1 |
| In healthcare, the interfaces that carry health data come first in a post-quantum migration, because the data must stay confidential for decades. | 3 |
| In a premarket submission, the CBOM and the SBOM are related as Publication 3, 15.5 recommends: in one unified document when one team produces both at build time; otherwise the CBOM cites the SBOM, or the SBOM points to the CBOM where the SBOM is in SPDX. | 7, 11 |
| A health information exchange is read through each participant's own records, as a payment scheme is. | 4, 9 |

### 12.3 Open work

1.  Build the DCMTK product record from its source.

2.  Send the needs in 8.1 to the future devices document.

3.  Add section 524B, the FDA guidance, the Medical Device Regulation, IEC 81001-5-1, the proposed HIPAA update and the EHDS Regulation to the regulatory sufficiency register.

4.  Propose the protocol names `DICOM`, `HL7v2` and `FHIR` (chapter 5) for addition to the protocol list in Publication 2, Annex C.2, under Publication 3, 14.6.

5.  Define how a healthcare policy reads the `confidentialityLifetime` and `exposure` fields of the data register, which a deployment record points to through `data-register`.

Annex A. Healthcare terms and methodology terms
-----------------------------------------------

| Healthcare term | Methodology term |
|---|---|
| Medical device, cyber device | A product, a device model under IoT Device Estate |
| Device fleet | Deployment records of one model |
| Modality, archive, viewer | Products in a system record |
| Premarket submission | Not a record. The CBOM travels with it |
| Software update, patch | A new product record; `updateMechanism` and `updateAuthority` on the update interface |
| End of support | `updateSupportStatus` with the value `ended`, in IoT Device Estate |
| Protected health information | Data carried by an interface, in the operator's data register |
