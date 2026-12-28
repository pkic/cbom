CBOM Profiles — Application domain: Operational technology
==========================================================

Working Draft 0.2 · Nov 17, 2026 · \@Mike

Purpose
-------

The four group documents each cover one kind of decision across all sectors. A domain document covers one application domain across all four groups. It collects what is specific to that domain in one place: the system model, the protocols, the constraints, the standards, and the profiles that apply at each stage of a system's life. Profiles written for this sector live here. Profiles that serve every sector stay in Release 1, and this document builds on them.

Operational technology is the first domain document, for three reasons. The substation work has already shown that OT needs facts other sectors do not, such as certification impact and whether a firmware verifier can be replaced. The supply chain has three producers, not one: the product supplier, the system integrator and the asset owner. And OT systems stay in service for decades, so the same system passes through procurement, change planning, operation and assurance during its life.

The domain document would follow the group documents' conventions. It sits outside Release 1, starts from the Release 1 positions, and is numbered on its own. A sector body could take it over.

![group documents and the OT domain document](media/ot/image1.png){width="6.0in" height="2.7410706474190727in"}

group documents and the OT domain document

The group documents hold the profile mechanics for each kind of decision. The OT document collects the OT use cases from all four, with the context they share.

1. Scope and readers
--------------------

*Outline.*

-   What counts as OT here: control systems, SCADA, distributed control, PLCs, IEDs, safety systems, and the networks between them.

-   Sectors. The first version covers electricity: generation, transmission and distribution substations, and the link to the control centre. Water and manufacturing follow once the electricity chapters have been reviewed.

-   Readers: asset owners, system integrators, product suppliers, certification bodies and national competent authorities.

2. CBOM profiles in brief
-------------------------

A cryptographic bill of materials (CBOM) lists the cryptography a product or system uses. It is usually written in CycloneDX. On its own, a CBOM does not say whether it contains what a reader needs. Two CBOMs of the same device can describe different things in different places.

A **profile** fixes that. It states, for one decision, which facts a CBOM must contain and how they are written. A tool can then check a CBOM against the profile and give a **verdict**: conforms or does not conform, with the rule that failed. A profile asks only for facts. Judgements, such as whether an algorithm is still acceptable, are made by a separate **policy**, which reads the facts and gives a dated result.

A CBOM describes its subject one **interface** at a time. An interface is a place where the subject uses cryptography with another party: a TLS session, a group key used to authenticate messages, a firmware update path. For each interface it records the protocol, the algorithms for each purpose, and the library that implements them. A profile for change planning also asks what the interface could support, what is in the way, and who can clear it.

Three kinds of record matter in OT:

-   a **product record**, written by the supplier of a device at one firmware version;

-   a **system record**, written by the integrator, which cites the product records and adds how they are put together;

-   a **deployment record**, written by the asset owner, which describes a site as configured or as observed.

Records cite each other by link and digest. They are joined when read, never merged.

PKI Consortium Publications 1 to 3 define all of this in full. This document uses only what an OT reader needs to apply it.

3. What is different about cryptography in OT
---------------------------------------------

Seven conditions shape how cryptography can be described and changed in OT. Each one has a consequence for what a profile asks for.

| Condition                                                | Consequence                                                                                                                                                                          |
|-----------------------------------------------|-----------------------------------------------------|
| Devices stay in the field for 20 to 30 years             | Trust-anchor lifetimes and refurbishment dates matter more than product release dates. A device can outlive an algorithm transition plan.                                            |
| Devices are certified per product version                | A change to cryptography can trigger re-testing or re-certification. The cost of a change includes that.                                                                             |
| Some traffic has hard real-time limits                   | Some algorithms cannot be used on some paths. GOOSE trip messages must arrive within 3 ms (IEC 61850-5, message type 1A, performance classes P2 and P3), and an ML-DSA-44 signature is 2,420 bytes. GOOSE is a layer-2 frame that is not fragmented, so that signature alone does not fit in the 1,500-byte payload of a standard Ethernet frame. |
| Integrity and authority matter more than confidentiality | Most control traffic needs to stay confidential only briefly. The quantum risk is forgery of firmware, configuration, commands or keys. Links that leave the site are the exception. Some data also stays sensitive for years: SCL configuration files, protection settings, network topology, and credentials carried in engineering sessions. |
| Change happens in planned outages                        | A capability that ships in a release is used only at the next outage or refurbishment.                                                                                               |
| Many devices can only be observed passively              | Active probing can disturb a process. Observed records rely on passive monitoring and inspection, which cannot see everything (8.5).                                                 |
| Many protocols have no cryptography                      | For those paths the decision is about the conduit that carries them, not the device.                                                                                                 |

In many systems the protected messages already use symmetric cryptography, and the asymmetric cryptography sits in how keys and trust are delivered. A substation shows this clearly:

![a substation · data plane and key plane](media/ot/image2.png){width="6.0in" height="3.276784776902887in"}

a substation · data plane and key plane

The messages under the 3 ms budget are not the migration target. Each asymmetric dependency sits where the keys or the trust come from, and most of those wait for a standard. Values are illustrative.

Two standards conditions decide much of this:

-   IEC 62351-3:2023 (edition 2.0) profiles TLS 1.2 and TLS 1.3 for protocols that run over TCP/IP, such as MMS and IEC 60870-5-104. DNP3 over TLS is also a user, but a device built to IEEE 1815-2012 follows edition 1 of the technical specification instead (chapter 5). Conformance with 62351-3 is claimed against the groups that the profile lists (5.2). The 2023 edition predates the standardised ML-KEM groups for TLS, so it is not expected to list any; this is to be confirmed against its Table 4. The parts of the standard that were read do not say whether a conformant device may offer other groups as well. If it may not, conformance itself blocks migration, even when the device's TLS library could do more.

-   GDOI, which IEC 62351-9:2023 profiles for group keys and which runs over IKEv1, has no post-quantum key exchange. The IETF has already replaced it: G-IKEv2 (RFC 9838, November 2025) obsoletes GDOI and works with multiple key exchanges in IKEv2 (RFC 9370) and with post-quantum preshared keys (RFC 8784). The IETF document that defines ML-KEM for IKEv2 has been approved and is in the RFC Editor queue. What is missing is the use of G-IKEv2 for IEC 62351: IEC 62351-9 does not yet profile it, no document was found that defines the IEC 62351 payloads of RFC 8052 for it (RFC 9838, section 7, expects separate documents, if needed), and no product was found that uses it for these group keys.

4. The OT system in the methodology's terms
-------------------------------------------

*Outline.*

-   How the IEC 62443 roles map to producers: product supplier to product record, system integrator to system record, asset owner to deployment record.

-   How zones and conduits map to interfaces. A conduit is an interface of the device that implements it.

-   A component, a system design, a site and a fleet, and which record describes each. A fleet is a set of records, not a record of its own.

-   The data plane and the key plane as separate interfaces.

5. Protocols and their cryptography
-----------------------------------

This chapter has entries for the protocols on the list below except IEC 60870-5-101, which is covered only in 12.1, and Annex A gives the same facts as a table. The entries are a working draft for the working group to review. A value taken from a source that was not read in full carries a mark (5.1).

-   The OT names on the working group's list of protocol names (Publication 2, C.2) are GOOSE, SV, R-GOOSE, R-SV, MMS, IEC 60870-5-104, IEC 60870-5-101, DNP3, Modbus/TCP, EtherNet/IP, OPC UA, PROFINET, GDOI, G-IKEv2, EST and PTP. The list holds the name; this document holds the detail.

### 5.1 How to read the entries

The entries below and the table in Annex A state the same facts. Each entry gives the cryptography the protocol defines, the standard that profiles it, whether a post-quantum option exists, and what blocks it. The enrolment protocols covered are EST, SCEP and CMP. The `protocol` values are those of Publication 2, C.2; CIP Security, Modbus/TCP Security, DNP3 over TLS and IEC 60870-5-104 over TLS use `TLS` or `DTLS` carrying the application protocol. Three things apply to every entry.

**Where a value comes from.** A value without a mark comes from a text that was read: an RFC, an IETF datatracker page, the IANA registry, an IEEE Standards Association page or an IEEE standard, a public specification, or a document of the body that owns the protocol. A mark shows every other case.

-   `[A]` marks a value taken from a public abstract, foreword, list of contents or preview of a standard whose body was not read. This covers IEC 62351-3, -4, -5, -6, -8 and -9, IEC TS 60870-5-7, IEC TR 61850-90-5, IEC PAS 61850-90-19 and IEC 62443-4-2. The number, edition and title of a cited standard carry no mark.

-   `[S1]` to `[S7]` mark a value taken from a secondary source. The sources are listed at the end of Annex A.

The marks let a reader who holds one of the unread texts close an item without re-reading the rest. The texts not read include the algorithm tables of the IEC 62351 parts, ODVA Volume 8, the PROFINET security profile and the draft IEEE P1815. Standards behind a licence are cited by clause and described in plain words, not quoted.

**What "resistant" means.** A primitive is called resistant where it is symmetric (HMAC, AES-GMAC, AES-GCM, AES key wrap), because Shor's algorithm does not break it. RSA, Diffie-Hellman, ECDH, DSA, ECDSA and EdDSA are quantum-vulnerable. This is general cryptographic knowledge and is not taken from the standards cited.

**How a protected variant is written.** A protocol of 5.2 or 5.3 that runs inside TLS or DTLS is written as `TLS` or `DTLS` carrying the application protocol, as the working group already writes MMS over TLS (10.2, 11.3). The TLS or DTLS session is an interface of type `service`. The application protocol is a second one, also of type `service`, only where it applies cryptography of its own or can also be reached without TLS or DTLS (Publication 2, 5.2). MMS with role tokens is an example of the first case (11.3), and IEC 60870-5-104 in the lib60870 record is an example of the second (12.1). Where the application protocol runs over the session, it depends on the session. The same rule applies to CIP Security, Modbus/TCP Security, DNP3 over TLS and IEC 60870-5-104 over TLS. Protection that is part of the application protocol is not a name of its own. DNP3 Secure Authentication version 5 (SAv5), the DNP3 Security Layer, the application-layer security of IEC 62351-4, and IEC 62351-5 and -6 are properties of the interface they protect. The Annex A column `protocol`, interface type gives the value for each variant.

### 5.2 Electricity protocols

**IEC 61850 MMS.** MMS (ISO 9506) carries the client-server services of IEC 61850-8-1 over TCP port 102 (IANA `iso-tsap`). Alone it defines no cryptography beyond an optional ACSE password, which is sent in clear (10.2). Two protections exist. IEC 62351-4 applies TLS to MMS (clause 6) and, as amended in 2020, refers to IEC 62351-3:2014 with Amendment 1:2018 `[A]`. IEC 62351-3:2023, the current TLS profile, covers TLS 1.2 and TLS 1.3 and recommends its own use over any earlier edition `[A]`. IANA registers TCP port 3782 as `iso-tp0s`, "Secure ISO TP0 port"; the entry does not name TLS or IEC 62351. IEC 62351-4:2018 with Amendment 1:2020 also defines security at the application layer, with its own association handshake, signed authentication values and optional encryption `[A]`. The algorithms listed for it in a review paper are RSA, secp256r1 and brainpoolP256r1 keys, sha256WithRSA and ecdsa-with-SHA256 signatures, AES-CBC and AES-128-GCM `[S1]`. The table on conformance to these algorithms (Table 13 of the 2018 text, Table 11 since Amendment 1) was not read. Both protections depend on RSA, Diffie-Hellman, ECDH or ECDSA. Neither IEC document, as far as the abstracts and contents lists show, has a post-quantum option `[A]`. The IETF has hybrid ML-KEM key agreement for TLS 1.3 (RFC 10024, August 2026) and ML-DSA in X.509 (RFC 9881); pure ML-KEM and ML-DSA for TLS 1.3 are in the RFC Editor queue. What can block them is the IEC profile: conformance with IEC 62351-3 is claimed against the groups and signature algorithms that the standard lists `[A]`. Its Table 4 was not read, and the parts that were read do not say whether a device may offer more than the standard lists (chapter 3). A passive observer sees the TLS handshake, and with TLS 1.3 not the certificate (8.5). In CycloneDX the TLS session is a `service` interface, and MMS is a second one in the cases that 5.1 names.

**IEC 62351-8 role tokens.** IEC 62351-8 defines the content, distribution and verification of access tokens that carry a user's role. The 2020 edition profiled four formats: an X.509 public key certificate, an X.509 attribute certificate, a JSON Web Token and a RADIUS token `[A]`. IEC 62351-8:2026 (edition 2.0, published 22 July 2026) replaced it, and the 2020 edition was withdrawn on the same day. The new edition leaves the mapping to protocols and data models to separate documents, such as IEC PAS 61850-90-19:2026 and IEC TS 60870-5-7:2025 `[A]`. How a token travels on MMS or on IEC 60870-5-104 was not read. A token signature grants authority, so a quantum-vulnerable signature is a forgery risk. Neither edition's public page mentions post-quantum algorithms `[A]`. The token is not a protocol: it is a property of the interface that carries it, such as the `MMS` interface.

**GOOSE and sampled values.** These are layer-2 Ethernet multicast frames, with a 3 ms budget for trip messages (chapter 3). Without IEC 62351-6 they carry no cryptography. With IEC 62351-6:2020 they carry a MAC in an extended PDU, and the standard allows encryption with AES-GCM but does not recommend it for 3 ms traffic (IEC 62351-6:2020, clause 4.1) `[A]`. The integrity protection is a MAC (HMAC-SHA256 or AES-GMAC). RFC 8052 (2.2.2) defines GDOI identifiers for HMAC-SHA256-128, HMAC-SHA256, AES-GMAC-128 and AES-GMAC-256, with the algorithms taken from IEC TR 61850-90-5; which one IEC 62351-6:2020 makes mandatory was not read. Secondary sources call HMAC-SHA256 and AES-GMAC the recommended MACs `[S2]` and name AES-GMAC-128 as the first recommendation `[S3]`. The data path uses only symmetric primitives, so it is not the migration target. The group key comes from GDOI under IEC 62351-9:2023, and that is where the quantum-vulnerable part sits. A passive observer sees that a MAC and a key identifier are present, and not the key. libIEC61850 v1.6.2 implements no IEC 62351-6 protection for layer-2 messages (10.2). A new part, IEC 62351-16, has been proposed, with MACsec profiles for layer-2 IEC 61850 protocols and MKA and GDOI for key management. It was presented to IEEE 802.1 in March 2025 as a proposal, not as a standard ([contribution](https://grouper.ieee.org/groups/802/1/files/public/docs2025/x-seewald-iec62351-0325-v01.pdf)).

**R-GOOSE and R-SV.** These are the routable forms, carried in UDP/IP multicast with the session protocol of IEC TR 61850-90-5:2012 `[A]`. The signature algorithms named in secondary sources are HMAC-SHA256 in 80, 128 and 256 bits, HMAC-SHA3, and AES-GMAC; encryption is AES-128-GCM or AES-256-GCM `[S1]` `[S4]`. The report makes authenticity and integrity mandatory and confidentiality optional `[S1]`. libIEC61850 starts a session with neither (10.2). Keys come from a key distribution centre through GDOI. Which document holds the routable services normatively after the 2020 amendments was not read. The post-quantum position is the same as for GOOSE: the data path is symmetric and the key plane is not. The names `R-GOOSE` and `R-SV` are already on the working group's list.

**IEC 60870-5-104.** Plain IEC 104 on TCP port 2404 (IANA `iec-104`) has no cryptography. Two protections exist, and they can be combined. IEC TS 60870-5-7:2025 takes IEC 62351-3:2023 as the transport profile (clause 6) `[A]`. IANA registers the secure port 19998 for IEC 104 over TCP; the entry does not name TLS. IEC 62351-5:2023 defines security at the application layer: Update Keys and Session Keys for each association, key wrap with AES key wrap (RFC 3394), a MAC (HMAC, RFC 2104) or an AEAD (RFC 5116) in a Secure Data ASDU, HKDF (RFC 5869), and curves from SEC 2 and RFC 7748 for the asymmetric Update Key method `[A]`. The 2023 edition removed the symmetric Update Key change, reviewed the asymmetric one and added authenticated encryption `[A]`. IEC TS 60870-5-7:2025 fixes the ASDU formats, selects options, and adds role-based access control after IEC 62351-8 `[A]`. It requires the mandatory MAC and encryption algorithms listed in IEC 62351-5:2023 and allows the optional ones; those lists, in clauses 9.2 and 9.3 of IEC 62351-5, were not read `[A]`. Neither document has a post-quantum option that the abstracts and contents lists show. The asymmetric Update Key method and TLS are quantum-vulnerable; the MAC, AEAD and key wrap are resistant. Whether the 2023 edition still allows pre-configured Update Keys without an asymmetric step was not read. A passive observer sees the Secure ASDU types and the association and session messages, and the payload only where no AEAD mode is used (structure from the contents list `[A]`; behaviour not read). lib60870 supports IEC 62351-3 TLS; application-layer authentication after the earlier IEC TS 60870-5-7:2013 is a commercial add-on (12.1).

**DNP3.** The standard is IEEE 1815-2012. IEEE SA lists it as Inactive-Reserved since 30 March 2023; the revision, IEEE P1815, is a draft with a project authorization approved on 11 June 2015. Plain DNP3 on port 20000 (IANA `dnp`) has no cryptography, and a passive observer sees no version on the wire (8.5). Three protections exist.

-   *DNP3 over TLS.* IEEE 1815-2012 7.8, from IEC/TS 62351-3 ed. 1; IEC 62351-3:2023 where the referencing document says so. Clause 7.8 takes its TLS requirements from edition 1 of the technical specification: TLS 1.0 or later is allowed, and support is required for a key-transport suite with RSA, for signing with RSA or DSS, and for RSA and Diffie-Hellman key exchange with a maximum key size of at least 1,024 bits. The clause sets no minimum key length. A device built to the 2012 edition is bound to these, not to IEC 62351-3:2023. IANA registers port 19999 as `dnp-sec`, "Distributed Network Protocol - Secure"; the entry names no mechanism. The DNP Users Group states that TLS does not reach serial devices.

-   *Secure Authentication version 5 (SAv5), IEEE 1815-2012 clause 7.* Challenge-response and aggressive-mode authentication of critical messages with a MAC, with symmetric Update Keys and Session Keys. The mandatory MACs are HMAC-SHA-1, which must be possible to disable, and HMAC-SHA-256, which is the default. AES-128 key wrap is mandatory (7.6.1.2.1). AES-GMAC and AES-256 key wrap are optional (7.6.2), but Key Change Method 4, which uses AES-256 key wrap with HMAC-SHA-256, is mandatory for any device that supports remote Update Key change (7.6.1.4.9). The asymmetric Update Key change methods (RSAES-OAEP with DSA, 1,024 to 3,072 bits, Table 7-16) are optional. SAv5 authenticates and does not encrypt. A passive observer sees the authentication challenge and reply messages `[S5]`. The core is symmetric; the optional asymmetric methods are quantum-vulnerable, and the 1,024-bit variant is also weak against classical attack. No post-quantum statement about SAv5 appears in the DNP Users Group documents read.

-   *The DNP3 Security Layer (DNP3-SL), formerly called SAv6.* A separate session layer between the application and transport layers. Every message is authenticated, with a MAC or, where the optional encryption is used, with an AEAD. DNP Users Group documents of 2022 and 2024 describe an association set up with ECDH, HKDF and X.509 identity certificates, which may be self-signed. It is in the draft IEEE P1815, which the DNP Users Group reports has completed a first ballot. The DNP Users Group states that "DNP3 is adding post-quantum crypto algorithms for DNP3-SL" (workshop, 18 November 2025). Its undated flyer on DNP3-SL (dnp.org, read 25 December 2026) says that post-quantum cryptography will be used for association establishment, and, among its design principles, names ML-KEM key establishment as an example of the standard methods and algorithms to be used as much as possible. The documents read name no parameter set and no post-quantum signature algorithm, and do not say whether ML-KEM is combined with ECDH. The curve and the AEAD are not named in any document read, and the draft was not read. Work on conformance test procedures was planned to start in 2026, and an interoperability demonstration is planned for autumn 2028 (slides, 18 November 2025).

In CycloneDX the protocol value is `DNP3` for plain DNP3, SAv5 and the Security Layer, with the variant stated as a property of the interface, and `TLS` carrying `DNP3` for DNP3 over TLS.

**IEEE 1588 and IEC 61850-9-3 PTP.** The IEC/IEEE 61850-9-3:2016 profile is built on IEEE 1588-2008 and has no security clause. A device on that profile states `protocolVersion` 2.0; IEEE 1588-2019 sets `versionPTP` 2 with `minorVersionPTP` 1, so 2.1 (7.5.4, 19.2). IEEE 1588-2019 adds an AUTHENTICATION TLV (16.14) that carries an integrity check value computed with a symmetric key. The standard says implementations should implement at least HMAC-SHA256-128 (16.14.3.9), a recommendation and not a requirement. Other algorithms are named by object identifier through a key management protocol, which the standard leaves out of scope (16.14.2). Its informative Annex P gives GDOI and TESLA as examples. IEC 62351-9:2023 added GDOI parameters for PTP (clause 8.5.8) `[A]`, and IEEE 1588d-2023 added informative GDOI guidance that reuses the RFC 8052 algorithm values. In its example, phase 1 uses IKEv1 with X.509 signatures. All of these protect the data path with symmetric cryptography. The question is the key plane, which is the GDOI question below. On the IETF side, `draft-ietf-ntp-nts-for-ptp` extends NTS key establishment (RFC 8915) to PTP and is an Internet-Draft. A passive observer sees that PTP runs (at layer 2 in the IEC/IEEE 61850-9-3 profile; on UDP 319 and 320, IANA `ptp-event` and `ptp-general`, where a profile uses UDP), and the AUTHENTICATION TLV and its value where it is used, but not the key. In CycloneDX, PTP is an interface of type `peer`.

**GDOI and G-IKEv2.** GDOI (RFC 6407) runs over IKEv1 (RFC 2409), which is deprecated and Historic (RFC 9395). Phase 1 is authenticated with the methods of IKEv1, which include preshared keys (RFC 6407, 7.1.1). Group keys are delivered with GROUPKEY-PULL and GROUPKEY-PUSH, and GROUPKEY-PUSH messages are signed with RSA, DSS or ECDSA (RFC 6407, 5.3.6). RFC 8052 adds the IEC 62351 payloads: protocol identifier 3, and for authentication HMAC-SHA256-128, HMAC-SHA256, AES-GMAC-128 and AES-GMAC-256, with AES-CBC and AES-GCM for encryption; the mandatory algorithms are deferred to IEC TR 61850-90-5. IEC 62351-9:2023 profiles GDOI, and its introduction says it will consider post-quantum cryptography to a certain extent and that no specific measures are provided at this time `[A]`. Its Annex B.11 is titled "Post-quantum computing cryptography", and its text was not read. The Phase 1 Diffie-Hellman exchange and the signatures are quantum-vulnerable; AES and the HMAC keys are not. Where Phase 1 uses a preshared key with enough entropy and quantum-resistant symmetric algorithms, the keys that it derives are believed to be secure against a quantum computer (RFC 8784, 1). Which authentication method IEC 62351-9 requires was not read. A passive observer sees IKE Phase 1 and the GDOI exchanges. A key server should listen on UDP 848 (IANA `gdoi`) for GROUPKEY-PULL and may use it for GROUPKEY-PUSH; with NAT traversal, UDP 4500 can be used (RFC 6407, 2.2). Main mode hides the identities, and the group keys travel only inside the protected exchanges.

RFC 9838 (G-IKEv2, November 2025) obsoletes RFC 6407 and builds on IKEv2. It works with multiple key exchanges (RFC 9370) and post-quantum preshared keys (RFC 8784). A group controller that cares about other data sent over the initial IKE SA must rely on an IKEv2 extension that protects the initial IKE SA against a quantum computer, such as RFC 9867 (RFC 9838, 6.2). ML-KEM for IKEv2 (`draft-ietf-ipsecme-ikev2-mlkem`) is in the RFC Editor queue. RFC 9838 (section 7) expects the IEC 62351 extensions to be redefined for G-IKEv2 "in separate documents, if needed"; none was found. IEC 62351-9 does not profile G-IKEv2 `[A]`, and no product was found that uses it for the group keys of IEC 62351. A passive observer sees IKE_SA_INIT, with the transforms and key exchanges offered. Of GSA_AUTH it sees the message header, which names the exchange type; the payloads inside are encrypted (RFC 7296, 3.1 and 3.14; RFC 9838, 2.3.1). The name `G-IKEv2` is on the working group's list as its own value: it has its own exchanges, and a policy would otherwise need a role to tell it from GDOI.

### 5.3 Industrial protocols

**Modbus/TCP and Modbus/TCP Security.** Plain Modbus/TCP on TCP port 502 (IANA `mbap`) has no cryptography, so the decision is the conduit that carries it. Modbus/TCP Security wraps the same messages in TLS on TCP port 802 (IANA `mbap-s`). The specification of the Modbus Organization is public (version 3.6, 30 July 2021, on modbus.org). It requires TLS 1.2 or better (R-32), with mutual authentication by X.509 certificates (R-02, R-03). For a device with an RSA key the minimum suite is TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256 (R-14). R-39 requires a key exchange based on RSA as specified by "the mandatory cipher suite", which it does not name. In the suite of R-14, RSA signs an ephemeral ECDH exchange; the suite that RFC 5246 makes mandatory where no profile says otherwise (section 9), TLS_RSA_WITH_AES_128_CBC_SHA, uses RSA key transport. The specification therefore does not settle whether RSA key transport is required as well. A key exchange based on ECC is recommended (R-40). Where encryption is not required, a suite with NULL encryption is to be chosen (R-49), and servers should be able to enable TLS_RSA_WITH_NULL_SHA256 (R-67). HMAC-SHA-1 and MD5 are not allowed, and HMAC-SHA-256 is required (R-50 to R-55). The role of the client is carried in a certificate extension with the object identifier 1.3.6.1.4.1.50316.802.1 (R-21), under the Modbus Organization's enterprise number 50316. The specification is based on TLS 1.2 (its section 6.2), its mandatory items are TLS 1.2 items, and it gives no TLS 1.3 profile. TLS 1.3, and with it the hybrid ML-KEM groups of RFC 10024, is therefore not excluded, but nothing in the specification shows how to use it. RSA and ECDSA certificates and ECDHE are quantum-vulnerable. A passive observer sees port 802, which suggests the secured variant but does not prove it (RFC 7605, 5), then what TLS 1.2 shows: version, cipher suite, key exchange and the certificates, with the role extension where the client certificate has one. With a NULL suite the application data is visible too. With TLS 1.3 the certificate and the role are hidden.

**OPC UA.** OPC UA Secure Conversation negotiates a security policy and a message security mode (None, Sign, SignAndEncrypt). The RSA policies (Basic256Sha256, Aes128_Sha256_RsaOaep, Aes256_Sha256_RsaPss) use RSA in the handshake. By the text of OPC 10000-2, forward secrecy comes with the elliptic-curve and Diffie-Hellman policies, so the RSA policies have none. The ECC policies use ephemeral ECDH with signatures; each policy fixes one curve for the ephemeral keys and lists the curves that its certificates may use (OPC 10000-6, 6.8.1). In the profile list the current ECC policies end in `_AesGcm` or `_ChaChaPoly`, and the eight other ECC policies are deprecated. Two further policies, RSA_DH_AesGcm and RSA_DH_ChaChaPoly, combine RSA certificates with a Diffie-Hellman key agreement in the group ffdhe3072, which gives forward secrecy (OPC 10000-6, 6.9). Policy None and the deprecated RSA policies (Basic128Rsa15, Basic256) expose a downgrade (OPC 10000-2, 4.3.17). The OPC Foundation's online profile list holds 28 security policies in the ClientServer folder of the UACore 1.05 profile group. None of them is an ML-KEM or ML-DSA policy, and no profile name or description in that group mentions post-quantum cryptography (read 25 December 2026). OPC 10000-2 (1.05.06) and 10000-6 (1.05.07) define none either. The blocker is the missing policy. HTTPS and WebSockets inherit TLS (IANA `opcua-tls`, 4843), and PubSub protects messages with symmetric keys from a Security Key Service; the clause texts for both were not read. A passive observer sees the UACP `ProtocolVersion`, then in OpenSecureChannel the policy URI, the sender's certificate and the thumbprint of the receiver's certificate (8.5). With the RSA_DH policies the rest of OpenSecureChannel is visible too, because it is signed and not encrypted; its nonces carry the Diffie-Hellman public values (OPC 10000-6, 6.9). The same holds for the ECC policies. Figure 13 of OPC 10000-6 (6.7.2.1) marks the body of these messages as plaintext for ECC and RSA-DH. This agrees with 6.8.1, which says that ECC supports only digital signatures and that the nonces carry the ephemeral public keys, and with the open62541 code, which signs the message and does not encrypt it `[S7]`. The text of 6.7.4 does not name this exception: it says in general that OpenSecureChannel messages are signed and encrypted when the mode is not None.

**EtherNet/IP and CIP Security.** Plain EtherNet/IP (TCP and UDP 44818, UDP 2222) has no cryptography. CIP Security (ODVA, The CIP Networks Library, Volume 8) protects it with TLS on TCP 2221 and DTLS on UDP 2221 (IANA `ethernet-ip-s`), with X.509 certificates or pre-shared keys. ODVA's subscriptions page lists Volume 8 at version 1.22 (read 21 December 2026). Edition 1.21 (April 2026) allows only TLS 1.2 and DTLS 1.2. The change list that covers 1.22, PUB00317 R24 rev 1, updated on 18 November 2026, names no change to this limit; it lists mandatory changes only. Volume 8 itself is sold by subscription and was not read, and neither were the suite tables. From the change lists: edition 1.13 (November 2021) requires GCM suites and makes RSA suites optional; edition 1.12 (April 2021) added a Constrained profile with two required PSK suites; edition 1.16 (April 2023) moved several required suites to recommended; edition 1.18 (November 2024, effective May 2026) requires three non-forward-secret PSK suites for the Constrained profile. The Constrained profile is DTLS with PSK, with the suites TLS_ECDHE_PSK_WITH_NULL_SHA256, _AES_128_GCM_SHA256 and _CHACHA20_POLY1305_SHA256 (ODVA conference paper, 2023). The change list for 1.22 also mentions a certificate suite, which constrained devices may stop supporting after commissioning. ODVA papers of 2018 and 2023 propose TLS 1.3 and DTLS 1.3; no public ODVA document read mentions post-quantum cryptography. Open-source code shows what implementers read from Volume 8: OpENer codes a set of required suites that predates edition 1.13, and the Wireshark dissector cites edition 1.18 `[S6]`. TLS 1.3 hybrids (RFC 10024) cannot apply while the specification limits devices to TLS 1.2 and DTLS 1.2, and a change needs a new edition, conformance testing and product updates. Certificates and ECDHE are quantum-vulnerable. In ECDHE_PSK the premaster secret joins the ECDH output and the PSK (RFC 5489, 2), so a session recorded with one of the encrypting ECDHE_PSK suites is exposed only if the ECDH is broken and the PSK is known. TLS_ECDHE_PSK_WITH_NULL_SHA256 does not encrypt (RFC 5489, 4.2), so its application data is visible to any observer. A passive observer sees port 2221 and the TLS 1.2 or DTLS 1.2 handshake.

**PROFINET.** PROFINET security has three classes. Class 1 adds read-only DCP settings and signed GSD files, and no protection of the protocol exchanges. Classes 2 and 3 add certificates for devices and operators with certificate management, and Class 3 adds optional confidentiality of cyclic data (profinet.com). IANA registered TCP and UDP 34965, `profinet-cm-sec`, "secure connection management and key provisioning", and UDP 34966, `profinet-rt-sec`, "secure real-time data transfer", on 10 March 2026. PI stated on 24 November 2025 that the Class 2 and 3 functions were being tested. The V2.5 security profile is dated July 2026 and is a member document, so its algorithms were not read; PI's public security page refers to AES-GCM as used for PROFINET security (profinet.com, read 25 December 2026). PI lists preparing for post-quantum cryptography among the activities of its PROFINET security working group, CB/PG 10, and names no algorithm and no date there (profibus.com, read 25 December 2026). A passive observer sees the secured ports; what the exchanges contain was not read.

### 5.4 Conduits, enrolment and signing

**IKEv2 and IPsec as a conduit.** IKEv2 (RFC 7296) with ESP protects a link that carries unprotected protocols. RFC 8247 makes Diffie-Hellman group 14 mandatory, and RSA signatures and preshared keys for authentication; the first two are quantum-vulnerable. RFC 8784 (preshared keys mixed into the key derivation) is available now and gives quantum resistance to the IPsec SAs and later IKE SAs, but not to the initial IKE SA. It does not replace the authentication method, but strengthens it with the additional secret (RFC 8784, 1). RFC 9370 adds up to seven further key exchanges in IKE_INTERMEDIATE (RFC 9242), where large key exchanges can use IKE fragmentation (RFC 7383). ML-KEM for IKEv2 (`draft-ietf-ipsecme-ikev2-mlkem`) and post-quantum authentication with ML-DSA and SLH-DSA (`draft-ietf-ipsecme-ikev2-pqc-auth`) are both in the RFC Editor queue. Certificate-based authentication therefore stays classical until the second becomes an RFC, and certificates with ML-DSA (RFC 9881) or SLH-DSA (RFC 9909) are needed. The blocker is gateway support. A passive observer sees IKE_SA_INIT, with the proposals and the key exchange chosen, and the USE_PPK notification where RFC 8784 is used; IKE_INTERMEDIATE and later messages are encrypted. In CycloneDX, `IKEv2` and `IPsec` are two interfaces of type `interconnect` where both are recorded.

**Certificate enrolment.** EST (RFC 7030) runs over HTTPS. SCEP (RFC 8894) is an Informational RFC with an RSA-oriented design: CMS messages over HTTP, AES128-CBC and SHA-256 required, and DES and MD5 not allowed. CMP (RFC 9810 and RFC 9811, with the Lightweight CMP Profile in RFC 9483) is the most flexible: it carries KEM-based message protection (RFC 9810, 5.1.3.4) and a hash field prepared for post-quantum algorithms. All three carry any algorithm, but their mandatory sets are classical (RFC 9481, 7.1 for CMP; RFC 8894 for SCEP; the TLS stack for EST). No RFC gives a post-quantum mandatory set for CMP, and none gives a post-quantum profile for EST or SCEP. What is missing is a profile that tells an OT device which algorithms to request and to accept.

**Post-quantum certificates and CMS.** The formats exist: ML-DSA in X.509 (RFC 9881), ML-KEM in X.509 (RFC 9935), SLH-DSA in X.509 (RFC 9909), HSS and XMSS in X.509 (RFC 9802), composite ML-DSA in X.509 (RFC 10073), ML-DSA in CMS (RFC 9882), SLH-DSA in CMS (RFC 9814), HSS and LMS in CMS (RFC 9708), composite ML-DSA in CMS (RFC 10082) and ML-KEM in CMS (RFC 9936). Certificate management over CMS is revised in RFC 10002. No OT protocol profile read says which of them to use.

**Firmware and update signing.** A firmware signature is not a protocol and has no `protocol` value. It is recorded with the update attributes of 8.2. Classical signatures (RSA, ECDSA) are quantum-vulnerable, and the verifier is often in ROM, which is why `verifierReplaceable` matters. IEC 62443-4-2:2019 has requirements for software integrity (CR 3.4), support for updates (CR 3.10), provisioning of the supplier's roots of trust (CR 3.12), integrity of the boot process (CR 3.14) and use of cryptography (CR 4.3); the titles were read, the requirement texts were not `[A]`. Post-quantum options exist now. LMS and HSS (RFC 8554) and XMSS and XMSS^MT (RFC 8391) are stateful, hash-based, Informational RFCs. NIST SP 800-208 approves those of their parameter sets that use SHA-256, which are all sets of RFC 8554 but not all of RFC 8391, and requires key and signature generation in hardware cryptographic modules (SP 800-208, sections 1, 4.1, 5.1 and 8.1). RFC 8554 states that reusing a secret-key state breaks security, so a signing process must never repeat a state. ML-DSA (FIPS 204) and SLH-DSA (FIPS 205) are stateless. The NSA's CNSA 2.0 advisory (PP-22-1338, version 1.0, September 2022, Table I) names LMS and XMSS for firmware and software signing, prefers CNSA 2.0 by 2025 and requires it exclusively by 2030. The CNSA 2.0 FAQ (version 2.2, October 2026, PP-26-3194) states that HSS and XMSS^MT are not allowed, that SLH-DSA is not approved for national security systems, and that ML-DSA may sign firmware.

### 5.5 Status of the IETF documents used

The status of each document below was read at the RFC Editor and the IETF datatracker on 21 December 2026, and for RFC 2409, 8221, 8247, 9395, 9708, 9814, 9851, 10073 and 10082 on 23 December 2026. All RFCs are Proposed Standard unless the table says otherwise.

| Document | Subject | Status |
|--------------------|----------------------------------|---------------------------|
| RFC 8052 | GDOI protocol support for IEC 62351 security services | June 2017 |
| RFC 6407 | GDOI | October 2011, obsoleted by RFC 9838 |
| RFC 9838 | G-IKEv2, group key management with IKEv2 | November 2025, obsoletes RFC 6407 |
| RFC 8784 | Preshared keys mixed into IKEv2 | June 2020 |
| RFC 9867 | Preshared keys in IKE_INTERMEDIATE and CREATE_CHILD_SA | November 2025 |
| RFC 9370 | Multiple key exchanges in IKEv2 | May 2023 |
| RFC 7296 | IKEv2 | October 2014, Internet Standard |
| RFC 8247, RFC 8221 | Algorithm requirements for IKEv2, and for ESP and AH | September 2017, October 2017; both updated by RFC 9395 |
| RFC 2409 | IKEv1 | November 1998, Historic |
| RFC 9395 | Deprecation of IKEv1 | April 2023 |
| RFC 8894 | SCEP | September 2020, Informational |
| RFC 9810, RFC 9811 | CMP and its HTTP transfer | July 2025; RFC 9810 obsoletes RFC 4210 and RFC 9480 |
| RFC 9481, RFC 9482, RFC 9483 | CMP algorithms; CoAP transfer for CMP; Lightweight CMP Profile | November 2023 |
| RFC 7030 | EST | October 2013, updated by RFC 8951, RFC 8996 and RFC 9908 |
| RFC 10002 | CMC | July 2026, obsoletes RFC 5272 and RFC 6402 |
| RFC 9881, RFC 9882 | ML-DSA in X.509 and in CMS | October 2025 |
| RFC 9935, RFC 9936 | ML-KEM in X.509 and in CMS | March 2026 |
| RFC 9909 | SLH-DSA in X.509 | December 2025 |
| RFC 9814 | SLH-DSA in CMS | July 2025 |
| RFC 9708 | HSS and LMS in CMS | January 2025, obsoletes RFC 8708 |
| RFC 10073, RFC 10082 | Composite ML-DSA in X.509 and in CMS | November 2026 |
| RFC 9802 | HSS and XMSS in X.509 | June 2025 |
| RFC 8554, RFC 8391 | LMS and HSS; XMSS | April 2019, May 2018, Informational |
| RFC 10024 | Hybrid ML-KEM key agreement for TLS 1.3 | August 2026 |
| RFC 9851 | Feature freeze of TLS 1.2. It does not apply to DTLS | July 2026 |
| `draft-ietf-tls-mlkem` -11 | Pure ML-KEM groups for TLS 1.3 | RFC Editor queue, intended Informational |
| `draft-ietf-tls-mldsa` -06 | ML-DSA in TLS 1.3 | RFC Editor queue, intended Informational |
| `draft-ietf-ipsecme-ikev2-mlkem` -09 | ML-KEM for IKEv2 | RFC Editor queue, intended Proposed Standard |
| `draft-ietf-ipsecme-ikev2-pqc-auth` -12 | Post-quantum authentication in IKEv2 | RFC Editor queue, intended Proposed Standard |
| `draft-ietf-ntp-nts-for-ptp` -04 | NTS for PTP | Internet-Draft, in the working group |

6. OT use cases
---------------

*Outline.* For each use case: the reader, the decision, and the profile that serves it.

-   Buying: OT procurement against IEC 62443-4-2; supplier disclosure to integrators.

-   Responding: vulnerability response for cryptographic libraries in embedded firmware.

-   Planning a change: substation migration (chapter 11); a plant cell using OPC UA; firmware and code signing for field devices; certificate estates; remote access into OT.

-   Running: the asset owner's site record built from passive monitoring; the integrator's as-built system record; what changed since the last report.

-   Showing compliance: NIS2 evidence for essential and important entities (the asset owner); CRA vulnerability handling and reporting for manufacturers (the product supplier), of which the reporting obligations (Article 14) have applied since 11 September 2026 and the vulnerability handling requirements (Article 13(8) and Annex I, Part II) apply from 11 December 2027 (Article 71(2)); IEC 62443 certification evidence; supervision by a national competent authority. Whether MZ Automation is a manufacturer or an open-source steward under the CRA is for the maintainer to state.

-   Which device profile applies. A component of an engineered system, such as a protection IED, follows the substation component profile, because certification impact and real-time limits decide its migration. A device model in a fleet, such as a water telemetry RTU, follows IoT Device Estate, because the decision is update, replace, shield or accept per model. A device may be evaluated against both.

7. Records across the life of an OT system
------------------------------------------

*Outline.*

-   Which record is produced and read at each stage: tender, factory and site acceptance, operation, change, and refurbishment.

-   Who writes each record, and which records it cites.

-   A diagram of the chain from product record to system record to site record.

8. OT profiles
--------------

The OT profiles build on two generic profiles. The interface disclosure baseline sets what every record must disclose. The change core adds what a change-planning reader needs: for each purpose, what an interface could support, what is in the way and who can clear it, and how updates reach the device. An OT profile extends one of them, directly or through another profile, and relaxes nothing, so a record that conforms to an OT profile also conforms to the generic one below it.

### 8.1 Three producers

The IED supplier describes one product at one firmware version. It does not know the site. The integrator knows which product interfaces are in use, how the system is split into zones, and which device carries each conduit. It does not see inside the products. The asset owner knows how many sites share a design and what it plans to do. No profile covers that.

![three producers · product records, system record, asset owner's register](media/ot/image3.png){width="6.0in" height="2.7410706474190727in"}

three producers · product records, system record, asset owner's register

### 8.2 Component profile: `pqc-migration-ot` v0.2 (in Release 1)

Release 1 publishes the component profile as an illustrative example profile, PQC Migration for substation components (Publication 2, 8.2 and Annex A), and this document applies it. It extends the change core. It raises two rules of the change core to MUST: certificationImpact, which the change core and PQC Migration share at SHOULD, and verifierReplaceable. It adds one rule of its own:

| Rule             | Requirement                                                                                                                                                                                                                                                                                 | Level  |
|------------------------|--------------------------------------------------------------|---------------|
| change-core\#I17 | `certificationImpact` on every interface except a peer interface: `none`, `retest`, `recertification`, or `not-applicable` where no capability is planned | MUST   |
| change-core\#I18 | `impactedCertification` where the impact is a re-test or a re-certification                                                                                                                                                                                         | SHOULD |
| pqc-migration-ot\#I3 | `keysStoredIn` on every service interface, naming the interface that delivers or holds its keys, or one of the values `none`, `out-of-band` and `product-managed` | MUST   |
| change-core\#I20 | `verifierReplaceable` on every interface that delivers updates: `in-field`, `bootloader-update` or `not-replaceable` | MUST   |

The change core already supplies the update path: `updateMechanism` for the product and each management interface, `updateAuthority` where an interface carries updates, `updateVerificationAlgorithm` where an interface delivers updates, and `keyReplaceable` on storage.

### 8.3 System profile: `ot-system`

There is one OT system profile, `ot-system`, not one for each sector. It extends System Disclosure, the generic system profile published in Release 1. The substation system is its first worked example (chapter 11), not a profile of its own. Earlier drafts called it `sas-system`.

Three reasons decide this. Only one clause of the substation rules was specific to substations: the naming of the GDOI key server. Written generally, the same rule covers GDOI, a DNP3 key distribution or an OPC UA certificate manager. A separate form for each sector would repeat the same rules for water and manufacturing, and each rule should have one home. And the sector detail already has a place: the protocol catalogue (Annex A) and the worked examples.

The profile's subject is one system design, not a site. A system record cites the product records and does not repeat them.

| Rule | Requirement                                                                                                                                                                                                   | Level  |
|-----------|------------------------------------------------------------------------|-----------------|
| S1   | Cite every product record by link and digest                                                                                                                                                                  | MUST   |
| S2   | State `designUse` for every interface of every cited product: `in-use`, `disabled` or `not-connected`     | MUST   |
| S3   | Declare the zones, and name every conduit that each path between zones crosses with `crossesConduit`, a list in which each entry names a component of the same record | MUST   |
| S4   | For every interface in use, name the system component that provides its keys or trust, or state `product` (held in the product alone) or `none` (no keys) | MUST   |
| S5   | State the target security level (SL-T, IEC 62443-3-2) of each zone and each conduit | MAY    |

IEC 62443-3-2 sets requirements for establishing a target security level for each zone and each conduit (its scope, read in the public preview), so S5 records one target level for each zone and each conduit, from `sl-t-0` to `sl-t-4`. In the draft rules file this is `targetLevels`, a list with one entry per zone or conduit, such as `station-bus=sl-t-2`. A target level is a fact of the design, so the record can state it. The achieved level (SL-A) is the result of an assessment, which is a judgement, so the record does not carry it and points to the assessment report instead. S5 is a MAY, because many systems in service have no target level on record. The working group settled this on 12 December 2026.

The verdict on a system record covers the integrator's own statements. Each product record's verdict is reported beside it, including a product that conforms to no profile.

Some attributes were considered and dropped. A separate attribute for the plane is not needed, because the data plane and the key plane are already separate interfaces. A timing class is an integration constraint. Latency budgets and compensating controls belong in the asset owner's register.

There is no object for a connection between devices. A conduit is an interface of the device that implements it: a firewall, a VPN router or a gateway.

`ot-system` is drafted as a rules file, now v0.2-draft. S1, S2 and S4 are not specific to OT. They are in System Disclosure v0.1, published in Release 1 (Publication 2, 8.2), which the telecom service-assurance profile also extends. `ot-system` extends it and keeps S3 and S5. System Disclosure extends the interface disclosure baseline v0.10 and narrows it to the subject type `system` and the stage `configured`. The methodology numbers rules by section, so the rules files use P and I numbers. Each rule names the S-rule it implements.

| Rule | Rules file               | Attribute                                                                                                                                                                                                         |
|--------|----------------------------------|----------------------------------------------------------|
| S1   | system-disclosure P1, I1 | the citations, each with its digest; `correspondsTo`                                                                                                                                    |
| S2   | system-disclosure P2, I2 | `designUse`; each interface of a cited record matched by a `correspondsTo`                                                                                        |
| S3   | ot-system P1, I1, I2, I3 | `zones` on the system; `zone` and `zonePath` on each interface; `crossesConduit`, a list, where the path crosses zones |
| S4   | system-disclosure I3     | `keysProvidedBy` on each interface in use                                                                                                                                                  |
| S5   | ot-system P2             | `targetLevels`, from `sl-t-0` to `sl-t-4`, one for each zone and conduit                                                               |

Writing the rules showed four things. Three of them led to new checks in the reference evaluator for Release 1.

-   S4 asks every interface in use where its keys or trust come from. `keysProvidedBy` names a component of the same record, or states `product` or `none`. The evaluator checks this with `refersToLocal`.

-   The methodology rejects attribute names that suggest a judgement, and `securityLevel` is one. `targetLevels` names a value set in the design: the target level of each zone and each conduit. The record does not carry the achieved level, as the S5 paragraph above explains.

-   S2 asks that every interface of every cited product is listed. The product rule `coversCitedInterfaces` reads each cited record and fails if one of its interfaces has no `correspondsTo` pointing at it. With `--cited-profile`, the evaluator also reports each cited record's verdict beside the system record's.

-   An interface's `zone` must be one of the system's `zones`, which `inSubjectList` checks. Each entry in `crossesConduit` must name a component of the same record, which `refersToLocal` checks.

The first system record is the reference substation (chapter 11). It cites two product records: the protection IED, and lib60870, which the substation gateway embeds (12.1). It lists their thirteen interfaces. Nine are in use. Sampled values and IEC 60870-5-101 are `not-connected`, and the design turns off the firmware update interface and IEC 60870-5-104 without TLS. Three paths cross from the station bus to the control centre, all through the substation gateway: certificate enrolment, remote engineering and IEC 60870-5-104 over TLS. GOOSE and the GDOI interface name the station server's group key server as their key provider. TLS, MMS, enrolment, engineering and the IEC 104 link name the enrolment service. The record conforms to the baseline, System Disclosure and `ot-system`. Two variants fail: one has no conduit on the enrolment path, and one has no key provider on GOOSE.

The gateway's supplier has published no record, so the integrator joins the gateway's interfaces to the record of the library it embeds. That gives the implementing library of the build that the record describes, Mbed TLS 3.6. The gateway's own build may use 2.28 (12.1). The join does not give the gateway's own update path or key storage. A record from the gateway's supplier would replace the join.

### 8.4 Proposed profiles

*Outline.*

-   OT procurement: procurement with IEC 62443-4-2 requirements added.

-   OT deployment: deployment disclosure for a site. Its rules would cover the site, such as interface usage and zones. It has no rule on observation methods (8.5).

### 8.5 Passive observation

An OT deployment profile has no rule of its own on observation methods. A site record uses `observationMethod`, which Deployment Disclosure already requires, and states `unknown` where the wire hides a value. Release 1 lists `observationMethod` in Publication 2, Annex C.1, and the Deployment Disclosure rules file gives it a controlled vocabulary: `active-probe`, `passive-sensor`, `endpoint-query`, `platform-query` and `inspection`. Annex C.2 lists the same values.

Two options were considered: a profile that accepts only `passive-sensor` and `inspection`, or no new rule. No new rule was chosen, for three reasons.

-   A profile states what a record must disclose, not how the operator works. Which methods are safe on a given network is the asset owner's operating rule. A rule in the profile would not stop a probe. It would only reject a record that was honest about one.

-   `observationMethod` is already required for every observed value. A reader can see how each value was obtained and weigh it.

-   What passive observation changes is what can be seen. The existing disclosure states already cover that.

| Path                            | Passive monitoring sees                                                                | It does not see                                        |
|------------------------|----------------------------------------------------|------------------------|
| TLS 1.2 (IEC 62351-3)           | Version, cipher suite, key exchange, certificates and their signature algorithms       | The certificate on resumed sessions and after renegotiation. Only the initial full handshake shows it, so a sensor installed after a long-lived association has started may never see it, and `observedAt` matters for this reason |
| TLS 1.3                         | Version, cipher suite, key exchange                                                    | The certificate and its signature, which are encrypted |
| GOOSE and SV with IEC 62351-6   | That the messages carry a MAC, and the key identifier                                  | The key, and where it came from                        |
| GOOSE and SV without protection | That they carry no cryptography                                                        | A protocol version. The frames that libIEC61850 v1.6.2 builds carry none; the IEC 61850 texts were not read for this |
| GDOI key distribution           | The IKE exchange and the proposals offered                                             | The group keys                                         |
| Modbus/TCP                      | That it carries no cryptography; function codes and unit identifiers. The MBAP protocol identifier is 0 for every Modbus message | A protocol version, because none is on the wire |
| DNP3, plain                        | That it carries no cryptography; the data link, transport and application headers | A protocol version, because none is on the wire |
| IEC 60870-5-104, plain              | That it carries no cryptography; APCI frame types and ASDUs                        | A protocol version, because none is on the wire |
| OPC UA, security policy None    | That the session is unprotected; the UACP `ProtocolVersion` in Hello and Acknowledge (0 in current releases) | —                                  |
| OPC UA, Basic256Sha256 | The UACP `ProtocolVersion`; in OpenSecureChannel, the `SecurityPolicyUri`, the sender's certificate and the thumbprint of the receiver's certificate | The `MessageSecurityMode`, because OpenSecureChannel is encrypted in Sign mode too (OPC 10000-6, 6.7.4). In SignAndEncrypt mode, also the content of later service messages; in Sign mode, later service messages are signed but not encrypted (OPC 10000-4, 7.20) |
| OPC UA, ECC and RSA_DH policies | As for Basic256Sha256, and the body of OpenSecureChannel, which is signed and not encrypted: the `MessageSecurityMode`, and the nonces with the ephemeral public keys (ECC) or the Diffie-Hellman public values (RSA_DH). Sources: OPC 10000-6, Figure 13 (6.7.2.1) for both; 6.9 for RSA_DH; 6.8.1 and the open62541 code `[S7]` for ECC (5.3) | In SignAndEncrypt mode, the content of later service messages; in Sign mode they are signed but not encrypted (OPC 10000-4, 7.20) |
| Modbus/TCP Security (TCP 802) | The port, which suggests the secured variant. Then what TLS 1.2 shows: version, cipher suite, key exchange and the certificates, with the role extension where the client certificate has one. With a NULL suite, also the application data | With TLS 1.3, the certificate and the role |
| CIP Security (TCP and UDP 2221) | The port, which suggests the secured variant. The TLS 1.2 or DTLS 1.2 handshake, which Volume 8 edition 1.21 requires: version, cipher suite, key exchange, and certificates where the suite uses them. With TLS_ECDHE_PSK_WITH_NULL_SHA256, also the application data | The certificate on resumed sessions, and the key of a pre-shared-key suite |
| IEC 60870-5-104 over TLS and DNP3 over TLS | The TLS handshake, as in the TLS rows. The registered secure ports 19998 and 19999 suggest the variant, but IANA does not name TLS for them, so a sensor reads TLS from the handshake | Anything inside the session |
| IEC 60870-5-104 with IEC 62351-5 | The Secure ASDU types and the association and session messages (from the contents list of IEC TS 60870-5-7:2025 `[A]`) | The keys, and the payload where an authenticated-encryption mode is used (the behaviour of the standard was not read) |
| DNP3 with Secure Authentication version 5 | The authentication challenge and reply messages `[S5]`. SAv5 does not encrypt, so the application data stays visible | A protocol version, because none is on the wire |

A passively observed TLS 1.3 interface whose ServerHello selects no preshared key (RFC 9846, 4.2.1) therefore has `authentication` stated as `unknown`. Its record fails the baseline's I5 and conforms to the entry profile, like the Keycloak record that was observed through `pg_stat_ssl` alone. The asset owner pairs it with a configured record read by inspection, and the readiness-gap policy reads both.

Where a protocol carries no version on the wire, an observed record states `protocolVersion` as `unknown`. This has a consequence. `protocolVersion` is rule I2 of both the entry profile, Interface Enumeration, and the baseline, and `unknown` fails a MUST rule (Publication 2, 6.6). A passively observed record of Modbus/TCP, DNP3 or IEC 60870-5-104 therefore conforms to no profile at all, unlike the TLS 1.3 record above. Release 1 has no literal for a version that is not on the wire, and the working group decided on 12 December 2026 not to add one: a literal for "not visible" would give the fact two meanings, "not visible" and "not known", which the methodology avoids, and `observationMethod` already tells the reader how the value was sought. Such an observed record is therefore paired with a configured record. The configured record states the edition of the standard that the device implements, for example IEC 60870-5-104:2006. An interface that carries no cryptography anywhere on its path states `terminatedBy` as `none`.

9. Policies in OT
-----------------

*Outline.*

-   How the algorithm-transition policy applies when a device outlives the transition dates.

-   Readiness gap for each communication path, not each interface.

-   Edge posture across a conduit, read from both ends.

-   Why forgery weighs more than harvest-now-decrypt-later for most OT traffic, and where links leaving the site are the exception.

10. Worked example: an open-source IEC 61850 stack
--------------------------------------------------

The first OT example with real values is [libIEC61850](https://github.com/mz-automation/libiec61850) v1.6.2, an open-source (GPLv3) IEC 61850 library from MZ Automation, built with Mbed TLS 3.6. Device makers embed it to give a product MMS, GOOSE and sampled values. The working group wrote the record from the project's public source. The maintainers have not reviewed it. Version 1.6.2.1, tagged on 24 September 2026, fixes an off-by-one error in the GOOSE receiver's length check (issue #603). Version 1.6.3, released on 16 December 2026, adds OpenSSL 3.5.7 as an optional TLS backend for MMS (10.4). The record describes v1.6.2.

### 10.1 Why a library first

Real values need a real product, and no IED supplier has offered one yet. An open-source stack has public source, so every value in the record can be checked. Many devices embed it, so its limits pass to them. And a library has no management interface of its own, so the record shows how a product states an absence instead of leaving it out.

### 10.2 The record

The record describes five interfaces at the stage `implemented`. Where the library leaves a value to the application or to the other endpoint, the record says so with a literal and points to where the application decides it.

| Interface                                                                 | Protocol                                | What the record states                                                                                                                                                                                                                                    | Source                                                                                                         |
|-----------------------|------------|----------------------------------------|-------------------------|
| `tls-mms`                                       | TLS 1.2 and 1.3 (IEC 62351-3/4)         | Key exchange and cipher are agreed with the peer (`peer-defined`). The cipher suites come from the library's own default list (10.4) and the key exchange groups from the Mbed TLS 3.6 defaults, none of which is post-quantum. The application supplies the certificate and key (`deployment-defined`). | `hal/tls/mbedtls3/tls_mbedtls.c`, `hal/inc/tls_config.h` |
| `svc-mms`                                       | MMS                                     | No cryptography. An optional ACSE password is sent in clear unless MMS runs over `tls-mms`.                                                                                                                                     | `src/mms/inc/iso_connection_parameters.h` (`ACSE_AUTH_PASSWORD`)                                                |
| `svc-goose`, `svc-sv` | GOOSE, sampled values (layer 2)         | No cryptography. The library implements no IEC 62351-6 protection for layer-2 messages.                                                                                                                                                                   | The v1.6.2 release source (inferred from the absence of such code)                                              |
| `svc-rsession`                                  | R-GOOSE and R-SV (labelled beta; built by default when Mbed TLS is present; no MAC and no encryption unless the application configures them) | HMAC-SHA256-128 or HMAC-SHA256-256 and, in session protocol version 2, GCM encryption, chosen by the application. The application provisions the keys; the library has no group key distribution.                                                         | `src/r_session/r_session.c`                                                        |

The R-session interface is present in a build with Mbed TLS unless both build options, `CONFIG_IEC61850_R_GOOSE` and `CONFIG_IEC61850_R_SMV`, are turned off. Both default to on. A new R-session starts with no encryption and no MAC. The record therefore states `defaultState` as `enabled` for `svc-rsession`, and its integration constraints say that a session has no MAC and no encryption until the application adds keys.

The record names Mbed TLS 3.6.0 as the implementing library of `tls-mms` and `svc-rsession`, and libIEC61850 itself for the other three. It states its management interface as absent (`not-applicable-to-subject`). It cites a companion SBOM, the project's GitHub security advisories and its security policy, and states that no vulnerability statements are published.

Where the library sets nothing in its own code, the record describes the Mbed TLS 3.6 stock defaults, because the library's own Mbed TLS configuration file, `hal/tls/mbedtls3/mbedtls_config.h`, is never used: `build_info.h` includes `"mbedtls_config.h"`, the compiler finds the stock file in the same directory first, and the library's file also contains an `#error` line. A reader should not assume that the library's file applies.

### 10.3 Verdicts

| Profile                                 | Verdict          | Why                                                                                                                                      |
|-------------------------|----------------------|-----------------------------------------------------|
| Interface Enumeration                   | Conforms         |                                                                                                                                          |
| Interface Disclosure Baseline           | Conforms         | P2 is met by the stated absence. R5 is met by the pointers to `tls_config.h` and the R-session source.        |
| Change core                             | Does not conform | No capability per purpose, enablement method or transition mode, and no update mechanism. Public source cannot state the maintainer's plans. |
| PQC Migration for substation components | Does not conform | The change core's failures, plus `certificationImpact`                                                         |

A record written from public source stops at the baseline. The change-planning facts come from the maintainer, or from the supplier of a device that embeds the library.

MMS, GOOSE and SV use no key at all. The record states their `keysStoredIn` as `none`, the literal PQC Migration Extended already accepts for an interface that uses no keys (`pqc-migration-extended#I8`, which accepts `none`, `out-of-band` and `product-managed`), and the component profile's rule `pqc-migration-ot#I3` accepts it. Publication 2, Annex C.1 lists these literals.

### 10.4 What a planner can already see

-   GOOSE and sampled values from this library carry no protection. For a device built on it, the first question for those paths is not migration but protection, and the answer is the conduit that carries them.

-   With Mbed TLS, post-quantum key exchange is blocked twice. Mbed TLS 3.6 has no post-quantum group. The Mbed TLS roadmap lists initial ML-DSA support for the second quarter of 2026 and lists ML-KEM support as future work with no date; post-quantum support in TLS and X.509 is not on the roadmap. And libIEC61850 integrates Mbed TLS 2.28 and 3.6, not 4.x. On this path the provider has to move first, then the library.

-   Version 1.6.3 opens a second path, for MMS only. It can be built with OpenSSL 3.5.7 instead of Mbed TLS (`WITH_OPENSSL`, off by default). The library's code for OpenSSL sets no key exchange groups, so OpenSSL's default list applies unless an OpenSSL configuration file sets another. The first group of the default list is `X25519MLKEM768`. That group needs TLS 1.3. If the application sets its own TLS 1.2 cipher suites and no maximum version, the library does not offer TLS 1.3. R-GOOSE and R-SV still need Mbed TLS, and a build with OpenSSL leaves them out. This was read in the source; it was not built or run. The points below describe builds with Mbed TLS.

-   The newest Mbed TLS branch that the library integrates is about to reach the end of its support. The Mbed TLS project maintains the 3.6 LTS branch until March 2027. Mbed TLS 4.1 LTS, released in March 2026, is maintained until March 2029, but libIEC61850 does not integrate any 4.x release. The record also names Mbed TLS 3.6.0, the version the README tells users to download, which predates many security fixes on the 3.6 branch; the record should state the patch version that was actually used.

-   The library's build instructions pin the first 3.6 release. The README in `third_party/mbedtls` downloads Mbed TLS v3.6.0, not the current patch of the 3.6 LTS branch, so a build that follows the instructions misses the later 3.6 fixes. The record names 3.6.0 for that reason.

-   The default maximum certificate size is 8,192 bytes, checked for each certificate the library receives. Mbed TLS 3.6 cannot parse an ML-DSA certificate, because the X.509 parser rejects the signature algorithm, so with Mbed TLS the limit is not reached today. A build of both libraries with Mbed TLS 3.6.0 and 3.6.8 confirmed this. For planning: an ML-DSA-87 public key and signature take 7,219 bytes, and a real ML-DSA-87 leaf is 7,731 bytes with one SAN and 8,166 bytes with a typical set of extensions. A composite ML-DSA-87 leaf with the same extensions exceeds the limit. The Certificate handshake message must also fit the 16,384-byte record buffer of the Mbed TLS default configuration, which the libraries use. A leaf and one ML-DSA-87 issuing CA fit; a second intermediate does not. Whether these sizes fit was tested with RSA certificates padded to the same sizes, because Mbed TLS cannot load the ML-DSA-87 ones.

-   Both libraries put `TLS_RSA_WITH_AES_128_CBC_SHA256` first in their default cipher suite list, and Mbed TLS follows the server's order. In a TLS 1.2 handshake, a default server whose RSA certificate permits key encipherment therefore picks RSA key transport whenever the client offers that suite, even when the client lists ECDHE suites first. Those sessions have no forward secrecy. With an ECDSA certificate, the only TLS 1.2 suite is `ECDHE-ECDSA-AES256-GCM-SHA384`. This is a finding for a configured record and a policy, not for migration.

-   The default minimum key length is 1,024 bits, and legacy renegotiation (without RFC 5746) is allowed by default. IEC 62351-3 expects secure renegotiation, so the finding is the legacy mode, not renegotiation itself. These are findings for a configured record and a policy, not for migration.

-   R-GOOSE keys come from the application. The key plane lives outside the library, which the record states with `keysStoredIn` set to `out-of-band`.

None of this needed the maintainer. What the record cannot show is whether the maintainer plans post-quantum support, and when.

### 10.5 Files and next records

The build script, the record and its SBOM are in the repository under [`drafts/ot-libiec61850/`](../../drafts/ot-libiec61850/). Both documents validate against the pinned CycloneDX 2.0 schema.

-   Ask MZ Automation to review the record and to supply the change-core facts. The request should also ask about the unreleased "L2 GOOSE security" code on the public branch `v1.6_develop_329_GOOSE_signatures`, and about plans to integrate Mbed TLS 4.x.

-   Done: a record for [lib60870](https://github.com/mz-automation/lib60870), the same maintainer's IEC 60870-5-104 library, which carries the control-centre link over IEC 62351-3 TLS (12.1).

Sources: the libIEC61850 [README](https://github.com/mz-automation/libiec61850/blob/v1.6.2/README.md), [CHANGELOG](https://github.com/mz-automation/libiec61850/blob/v1.6.2/CHANGELOG), [TLS integration](https://github.com/mz-automation/libiec61850/blob/v1.6.2/hal/tls/mbedtls3/tls_mbedtls.c) and [R-session source](https://github.com/mz-automation/libiec61850/tree/v1.6.2/src/r_session), and for v1.6.3 its [README](https://github.com/mz-automation/libiec61850/blob/v1.6.3/README.md), [CHANGELOG](https://github.com/mz-automation/libiec61850/blob/v1.6.3/CHANGELOG) and [OpenSSL integration](https://github.com/mz-automation/libiec61850/blob/v1.6.3/hal/tls/openssl/tls_openssl.c); the OpenSSL 3.5.7 [default group list](https://github.com/openssl/openssl/blob/openssl-3.5.7/ssl/t1_lib.c) (`TLS_DEFAULT_GROUP_LIST`); the Mbed TLS [roadmap](https://mbed-tls.readthedocs.io/en/latest/roadmap/), with the [mailing list, July 2026](https://lists-ec2.trustedfirmware.org/archives/list/mbed-tls@lists.trustedfirmware.org/thread/64SPHA7HRNLHFMIVFWET6YH6HQZK3ACY/) as supporting context, and the Mbed TLS [maintained branches](https://github.com/Mbed-TLS/mbedtls/blob/development/BRANCHES.md).

11. Worked example: a reference substation
------------------------------------------

### 11.1 The decision

A grid operator plans the post-quantum migration of one substation automation system: the station level, the bay level and the link to the control centre. For each communication path it chooses one of four actions:

-   migrate it in place, by configuration or firmware;

-   migrate only the key plane, where the messages are already protected with symmetric cryptography;

-   carry the path on a conduit, such as the protected WAN tunnel to the control centre;

-   replace the device at its next planned refurbishment.

The operator also needs to know whether any trust anchor will stay in service longer than its algorithm stays safe. The national competent authority under NIS2 uses the same facts in less detail.

The case was chosen because energy is the first sector listed in NIS2, protection traffic has hard real-time limits (chapter 3), and the security standards are published, so capability can be checked against them.

### 11.2 The reference system

The reference system has six components: a protection IED, a bay controller, a substation gateway that talks IEC 60870-5-104 to the control centre and also acts as the firewall between the zones, a station server that hosts the GDOI key server and the HMI, an engineering workstation, and the certificate enrolment service with its issuing CA, which runs at the control centre. It has two zones, `station-bus` and `control-centre`, and one conduit between them: the substation gateway, which every path between the zones crosses. The system record (8.3) cites two product records, the protection IED and lib60870, which the gateway embeds. The bay controller and the engineering workstation have no product records yet, so the system record states `coverage` as `partial`. The station server's key server, the enrolment service and the gateway are components of the system record itself. Values are taken from the published standards and are illustrative until a supplier offers a real product.

### 11.3 The protection IED

The published record describes the protection IED, with ten interfaces:

| Interface             | Type         | Protocol                              | Expected finding                                                                                                                                                                                   |
|-----------------------|-----------------|------------------|------------------------------------------|
| `svc-goose`, `svc-sv` | service      | GOOSE, sampled values                 | Integrity by a MAC (HMAC-SHA256 or AES-GMAC) under a group key, which is already resistant. Keys come from `int-gdoi`.                                                                             |
| `tls-mms`             | service      | TLS 1.2 and 1.3, IEC 62351-3          | ECDHE and ECDSA. Waits for a standard, the IEC 62351-3 profile (chapter 3).                                                                                                                                                            |
| `svc-mms`             | service      | MMS with IEC 62351-8:2026 role tokens | The token signature grants authority. Blocked by a standard.                                                                                                                                       |
| `int-gdoi`            | interconnect | GDOI over IKEv1                       | The key plane. Blocked by a standard: the IETF mechanisms exist (G-IKEv2 with RFC 9370 and RFC 8784, and ML-KEM for IKEv2, which has been approved), but IEC 62351-9 does not yet profile G-IKEv2, and no document was found that defines the payloads of RFC 8052 for it (5.2). |
| `mgmt-enrol`          | management   | EST, SCEP or CMP                      | Device certificates with long validity                                                                                                                                                             |
| `upd-fw`              | management   | firmware update                       | `verifierReplaceable` decides between update and replacement                                                                                                                                       |
| `mgmt-eng`            | management   | engineering download                  | Often vendor-specific; frequently no cryptography, or TLS with access control                                                                                                                      |
| `peer-ptp`            | peer         | IEEE 1588                             | Usually no cryptography. Where IEEE 1588 authentication is used, its keys come from `int-gdoi` (IEC 62351-9:2023 added GDOI support for PTP)                                                       |
| `sto-keys`            | storage      | —                                     | The device private key and trust anchors                                                                                                                                                           |

The record conforms to interface enumeration, the baseline, the change core and `pqc-migration-ot`. Three variants each leave out one fact. `…-fail-core-I13` has no `updateMechanism` on the enrolment interface, and `…-fail-core-I19` has no `updateVerificationAlgorithm` on the firmware update interface. Each fails the change core and the component profile. `…-fail-verifier` has no `verifierReplaceable` on the firmware update interface, and fails the component profile only.

### 11.4 What a planner can see

Read with a system record, the product record shows the following:

-   The protection traffic does not need to change, because its integrity protection is already symmetric.

-   The key plane will take longest. For group key distribution and certificate enrolment, the IETF mechanisms already exist: G-IKEv2 (RFC 9838) works with RFC 9370 and RFC 8784, ML-KEM for IKEv2 has been approved, EST and CMP do not fix the algorithm, but their mandatory sets are classical, and RFC 9881 defines ML-DSA in X.509 certificates. What is missing is the IEC profile: IEC 62351-9 does not yet profile G-IKEv2 or post-quantum enrolment. For G-IKEv2, no document was found that defines the IEC 62351 payloads of RFC 8052, and no product was found that uses it for these group keys (5.2). For role tokens, no post-quantum option was found in the public pages of IEC 62351-8 (5.2).

-   The control-centre link can be protected at the conduit as soon as the substation gateway, which is the conduit, and its peer at the control centre both support IKEv2 with ML-KEM, or RFC 8784 with the same post-quantum preshared key, while the gateway's 62351-3 TLS waits for its standard.

-   For each device model, `verifierReplaceable` separates devices that can be updated from devices that have to be replaced at refurbishment.

-   `certificationImpact` shows what testing and certification each action will need, so the actions can be scheduled.

A list of algorithms alone would show none of these points.

### 11.5 How it is written in CycloneDX

TLS is a protocol component. GOOSE, sampled values, MMS, IEC 60870-5-104 and GDOI are services, because the CycloneDX protocol types do not include them. Each service depends on the component that carries it. The group key is a dependency: `svc-goose` depends on the key material, and the key material on `int-gdoi`. The system record is a separate document that cites the product records by BOM-Link and hash. CycloneDX 1.7 can name a trust zone only on a service (`trustZone`, `x-trust-boundary`). It cannot declare a system's zones or the conduit a path crosses. In CycloneDX 2.0 the blueprint model, with zones, boundaries and flows, is the candidate. Until it is settled, the draft system record states zones and conduits as properties.

### 11.6 What the example leaves out

Migration priority, risk scores, target dates and compensating controls belong in the asset owner's register. Latency budgets and safety analysis are the operator's requirements. Product records carry no site topology. Exploitability stays a separate artefact.

12. Further examples
--------------------

*Outline.*

-   For the sectors that follow electricity: an OPC UA plant cell on an open-source stack, and water telemetry over DNP3, where most paths have no cryptography and the decision is about conduits.

### 12.1 The control-centre link: lib60870

lib60870 v2.4.1 (July 2026) is the open-source IEC 60870-5-101 and IEC 60870-5-104 library from the maintainer of libIEC61850. The record is written from its public source at the v2.4.1 tag, built with Mbed TLS 3.6. It has three interfaces: TLS after IEC 62351-3, IEC 104 without TLS, and IEC 101 on a serial line. A build with Mbed TLS 3.6.0 and 3.6.8 confirmed TLS 1.2 and 1.3 and the named groups, none of them post-quantum. In a TLS 1.2 handshake, a default server whose RSA certificate permits key encipherment selects `TLS_RSA_WITH_AES_128_CBC_SHA256` whenever the client offers it, even when the client lists ECDHE suites first. The verdicts match libIEC61850: the record conforms to the baseline and fails the change core.

Three findings:

-   The default cipher suites include `TLS_RSA_WITH_AES_128_CBC_SHA256`, which a comment in the library's source describes as mandatory under IEC 62351-4:2018. That comment was copied from libIEC61850, where it refers to the MMS profiles. For an IEC 104 link the governing TLS profile is IEC 62351-3, and whether the 2023 edition still makes this suite mandatory has not been confirmed. The suite uses RSA key transport, so a session recorded today can be decrypted once the server's RSA key is broken.

-   The README names only Mbed TLS 2.28, whose support ended in March 2025, with release 2.28.10. The code has supported 3.6 since v2.3.3, but a build that follows the README, or a CMake build with both present, uses 2.28. The 3.6 LTS branch is itself maintained only until March 2027, and lib60870 does not integrate Mbed TLS 4.x.

-   Application-layer authentication after IEC TS 60870-5-7:2013 (IEC 62351-5) is a commercial add-on. Without it, IEC 104 outside TLS and IEC 101 have no cryptography.

In the reference substation, the gateway embeds lib60870, and the control centre's front end is assumed to accept only this suite. The system record therefore shows RSA key transport on the IEC 60870-5-104 link to the control centre (8.3).

[`tools/build_lib60870_example.py`](../../tools/build_lib60870_example.py) in the repository writes both documents into [`examples/`](../../docs/methodology/examples/). Sources: the project's [README](https://github.com/mz-automation/lib60870) and the CHANGELOG, Makefile and TLS integration code at the v2.4.1 tag.

13. Standards and regulation
----------------------------

*Outline.*

-   IEC 62443 (in particular 3-2, 3-3, 4-1 and 4-2), IEC 62351, IEC 61850.

-   NIS2, the Cyber Resilience Act and the EU PQC roadmap.

-   Certification schemes such as ISASecure and the IECEE scheme for IEC 62443.

-   For each: what it asks for that a CBOM can supply, and what it does not.

14. Positions and open work
---------------------------

### 14.1 Positions this document starts from

The working group adopted these positions provisionally on 16 November 2026, with the substation example. They were first drafted for Release 1 and now sit with this document. Like every position in a domain document, they change through the question register.

| Position                                                                                                                                           | Chapter                         |
|-----------------------------------------------------------|-----------------------------------------|
| The OT use case is the substation automation system, named by its decision.                                                                        | 11                              |
| It has two profiles: the component profile, published in Release 1 and extending the change core, and the system profile, ot-system, drafted here. | 8                               |
| The data plane and the key plane are separate interfaces, linked by `keysStoredIn`.                                       | 3, 8                            |
| Real-time limits are integration constraints, not a new attribute.                                                                                 | 3, 8                            |
| A conduit is an interface of the device that implements it. There is no connection object.                                                         | 8                               |
| Values are illustrative until a supplier offers a real product.                                                                                    | 11                              |
| The supplier states the certification impact for its product. The operator's type approval stays in its register.                                  | 8                               |
| Interface usage is stated in the system record.                                                                                                    | 8                               |
| A sector profile extends a Release 1 profile, directly or through another, and adds only rules specific to its sector.                             | 8                               |
| A system record's verdict is reported with the verdict of each record it cites.                                                                    | 8                               |
| S1, S2 and S4 apply to any system. They sit in System Disclosure, which ot-system and the telecom service-assurance profile extend.                | 8.3; Publication 2, position 37 |
| R-GOOSE and R-SV are in the list of protocol names.                                                                                                | 5, 10; Publication 2, C.2       |

### 14.2 Positions this document proposes

These positions are new. The working group takes them up through its question register.

| Position                                                                                                                                                                      | Chapter |
|-----------------------------------------------------------------------------------|-----------------|
| The first sector is electricity. Water and manufacturing follow.                                                                                                              | 1       |
| The first example with real values is an open-source IEC 61850 stack, described from its public source.                                                                       | 10      |
| A record written from public source stops at the baseline. Change-planning facts come from the maintainer or the device supplier.                                             | 10      |
| There is one OT system profile, `ot-system`, which extends System Disclosure. The substation is its first worked example, not a profile of its own. | 8.3     |
| Every interface a system uses names the component that provides its keys or trust, or states that the product holds them or that it uses none.                                | 8.3     |
| An OT deployment profile has no rule on observation methods. Values the wire hides are stated as `unknown`.                                         | 8.5     |

### 14.3 Open work

-   Review `ot-system` v0.2-draft and the reference substation's system record against System Disclosure (8.3).

-   Ask MZ Automation to review the libIEC61850 and lib60870 records and supply the change-core facts, and ask whether the libraries will integrate Mbed TLS 4.x before 3.6 support ends in March 2027.

-   Done (#166): libIEC61850 and lib60870 were built with Mbed TLS 3.6.0 and 3.6.8; the build confirmed the named groups and TLS 1.3 support stated in both records, and checked, with RSA certificates padded to the ML-DSA-87 sizes, whether an ML-DSA-87 certificate and chain fit the 8,192-byte certificate limit and the handshake buffer (10.4). Still open: real ML-DSA certificates, through libIEC61850 v1.6.3 with OpenSSL 3.5.7 and, once Mbed TLS can parse them, through both libraries with Mbed TLS; and the composite ML-DSA-87 certificate sizes, which are computed (RFC 10073, Appendix A, Table 6) rather than built.

-   Ask a supplier for a real IED record to replace the illustrative one.

-   Review the protocol catalogue (chapter 5 and Annex A) against the texts that were not read, which include the algorithm tables of the IEC 62351 parts, ODVA Volume 8, the PROFINET security profile and the draft IEEE P1815, and draft the remaining outline chapters.

This is a working draft. The first version covers electricity. Chapters 2, 3, 5, 8, 10, 11 and 14 are drafted, with section 12.1 and Annex A. Chapter 10 is the first example with real values, from an open-source IEC 61850 stack. Chapter 11 takes over the substation material first developed in the Change planning group document. Working Draft 0.2 adds the system profile as a rules file, extending System Disclosure from Release 1, with the reference substation's system record (8.3), and a second open-source record, lib60870, for the control-centre link (12.1). Chapter 5 and Annex A are the protocol catalogue; the values marked in 5.1 come from sources that were not read in full. The other chapters and Annexes B to D are still an outline: each lists what it would cover.

Annex A. Protocol catalogue
---------------------------

One row for each protocol variant. The marks `[A]` and `[S1]` to `[S7]` are explained in 5.1; a value without a mark comes from a text that was read. The last column gives the `protocol` value of Publication 2, C.2, and the interface type, following the rule in 5.1 for protected variants. "None found" means that the texts read contain no such option; it is not a statement about the unread bodies of the IEC standards. Status of IETF documents is in 5.5.

### A.1 Electricity protocols

| Protocol variant | Cryptography defined | Standard | Post-quantum option | What blocks it | Passive view | `protocol`; interface type |
|-----------|----------------------|-----------|-------------|-------------|-------------|-----------|
| MMS, plain | None. Optional ACSE password in clear (10.2) | IEC 61850-8-1:2011+AMD1:2020 over ISO 9506 | None. Nothing to migrate | The conduit | No cryptography. TPKT, COTP and MMS PDUs on TCP 102 (IANA `iso-tsap`) | `MMS`; `service` |
| MMS over TLS | TLS 1.2 and 1.3: suites, key exchange, X.509 certificates, resumption, renegotiation, revocation. Tables 4 to 6 (groups, signatures) not read `[A]` | IEC 62351-4:2018, which applies TLS to MMS (clause 6) and, as amended in 2020, refers to IEC 62351-3:2014 with Amendment 1:2018; IEC 62351-3:2023 (ed. 2.0), the current TLS profile `[A]` | IETF: RFC 10024 (hybrid ML-KEM, TLS 1.3); pure ML-KEM and ML-DSA for TLS 1.3 in the RFC Editor queue; RFC 9881 (ML-DSA in X.509). None found in IEC 62351-3 `[A]` | Conformance is claimed against the groups and signatures the standard lists `[A]`; the 2023 edition predates the ML-KEM groups, and the parts read do not say whether a device may offer others. TLS libraries in embedded stacks (10.4) | TLS 1.2: version, suite, key exchange, certificates. TLS 1.3: not the certificate (8.5) | `TLS` carrying `MMS`; one or two `service` interfaces (5.1) |
| MMS with IEC 62351-4 end-to-end security | Association handshake with signed authentication values and optional encryption. RSA, secp256r1, brainpoolP256r1; sha256WithRSA, ecdsa-with-SHA256; AES-CBC, AES-128-GCM `[S1]`. Table 13 of the 2018 text (Table 11 since Amendment 1) not read `[A]` | IEC 62351-4:2018 + AMD1:2020, clauses 12 to 16 `[A]` | None found | IEC standard. No product implementation found | Handshake and data transfer as security PDUs; data hidden in encrypted mode (structure `[A]`, details not read) | `MMS`; `service`. 62351-4 is a property of the interface |
| IEC 62351-8 role tokens | Token formats: X.509 certificate, attribute certificate, JSON Web Token, RADIUS token (2020 edition) `[A]`. Signature chosen by the issuer | IEC 62351-8:2026 (ed. 2.0, 22 July 2026), replacing the 2020 edition; mappings in separate documents (IEC PAS 61850-90-19:2026, IEC TS 60870-5-7:2025) `[A]` | None stated on either edition page `[A]` | IEC standard. How a token travels on MMS or IEC 60870-5-104 not read | Not read | Property of the interface that carries the token, such as `MMS`; no `protocol` value |
| GOOSE and SV, plain | None | IEC 61850-8-1:2011+AMD1:2020 (GOOSE); IEC 61850-9-2:2011+AMD1:2020 (SV) | None. Nothing to migrate | Not a migration item. 3 ms limit for trip messages (chapter 3) | That the frames carry no cryptography | `GOOSE`, `SV`; `service` |
| GOOSE and SV with IEC 62351-6 | A MAC (HMAC-SHA256 or AES-GMAC) in an extended PDU; optional AES-GCM encryption, not recommended for 3 ms traffic (IEC 62351-6:2020, clause 4.1) `[A]`. RFC 8052 identifiers, from IEC TR 61850-90-5: HMAC-SHA256-128, HMAC-SHA256, AES-GMAC-128, AES-GMAC-256. Mandatory MAC not read; secondary sources: recommended `[S2]`, AES-GMAC-128 first `[S3]` | IEC 62351-6:2020 (ed. 1.0); keys from IEC 62351-9:2023. Proposed new part IEC 62351-16 (MACsec for layer 2, MKA and GDOI): an IEEE 802.1 contribution of March 2025, not a standard | Data path: symmetric, not the target. Key plane: see GDOI | The key plane (GDOI). No product with layer-2 protection found (10.2) | That a MAC and a key identifier are present. Not the key | `GOOSE`, `SV`; `service`; `keysStoredIn` names the GDOI interface |
| R-GOOSE and R-SV | UDP/IP multicast session protocol with signature and optional encryption. HMAC-SHA256-80/-128/-256, HMAC-SHA3, AES-GMAC-64/-128 `[S1]` `[S4]`; AES-128/-256-GCM `[S1]`. Authenticity and integrity mandatory, confidentiality optional `[S1]` | IEC TR 61850-90-5:2012 `[A]`; security by IEC 62351-6:2020, clause 5 `[A]`. Normative home after the 2020 amendments not read | Data path: symmetric. Key plane as GOOSE | Key plane (GDOI key server) | Key identifier and algorithm bytes in the session header `[S4]`. Payload visible when encryption is off | `R-GOOSE`, `R-SV`; `service` |
| IEC 60870-5-104, plain | None | IEC 60870-5-104:2006+AMD1:2016 | None. Nothing to migrate | The conduit | No cryptography; APCI frame types and ASDUs. TCP 2404 (IANA `iec-104`) | `IEC 60870-5-104`; `service` |
| IEC 60870-5-104 over TLS | As MMS over TLS: the transport profile of IEC TS 60870-5-7:2025, clause 6 `[A]` | IEC 62351-3:2023 with IEC TS 60870-5-7:2025 | As MMS over TLS | As MMS over TLS. lib60870 default suites include `TLS_RSA_WITH_AES_128_CBC_SHA256` (12.1) | As TLS. IANA registers 19998 (tcp) as `iec-104-sec`; the entry does not name TLS | `TLS` carrying `IEC 60870-5-104`; one or two `service` interfaces (5.1) |
| IEC 60870-5-104 with IEC 62351-5 | Update Keys and Session Keys; AES key wrap (RFC 3394); MAC (RFC 2104) or AEAD (RFC 5116) in a Secure Data ASDU; HKDF (RFC 5869); SEC 2 and RFC 7748 curves for the asymmetric Update Key method. Algorithm lists (clauses 9.2, 9.3) not read `[A]` | IEC 62351-5:2023 (ed. 1.0); IEC TS 60870-5-7:2025 (ed. 2.0) | None found | The asymmetric Update Key method is quantum-vulnerable; MAC, AEAD and key wrap are resistant. lib60870 offers authentication after the earlier IEC TS 60870-5-7:2013 as a commercial add-on (12.1) | Secure ASDU types, association and session messages (`[A]`); payload hidden only with an AEAD (behaviour not read) | `IEC 60870-5-104`; `service`. 62351-5 is a property of the interface |
| DNP3, plain | None | IEEE 1815-2012 (IEEE SA: Inactive-Reserved, 30 March 2023); revision IEEE P1815 in draft | None. Nothing to migrate | The conduit | No cryptography; data link, transport and application headers; no version on the wire. TCP 20000 (IANA `dnp`) | `DNP3`; `service` |
| DNP3 Secure Authentication v5 (SAv5) | Challenge-response and aggressive-mode authentication of critical messages; symmetric Update Keys and Session Keys. HMAC-SHA-1 (can be disabled) and HMAC-SHA-256 (default) mandatory; AES-128 key wrap mandatory; AES-GMAC, AES-256 key wrap optional, but Key Change Method 4 (AES-256 key wrap, HMAC-SHA-256) mandatory where remote Update Key change exists. RSAES-OAEP with DSA, 1,024 to 3,072 bits, optional. Authentication only, no encryption | IEEE 1815-2012, clause 7 (7.6, Table 7-16) | None found. No post-quantum statement about SAv5 in the DNP Users Group documents read | Symmetric core is resistant. The optional asymmetric methods are quantum-vulnerable, and the 1,024-bit variant is weak classically | Authentication challenge and reply messages `[S5]`; no version | `DNP3`; `service`. SAv5 is a property of the interface |
| DNP3 Security Layer (DNP3-SL, formerly SAv6) | Separate session layer; every message authenticated, with a MAC or an optional AEAD; association by ECDH with HKDF (DNP Users Group, 2022 and 2024); X.509 identity certificates, may be self-signed. Curve and AEAD not named in any document read | Draft IEEE P1815 (first ballot complete, per the DNP Users Group); no approved standard yet | Planned: post-quantum cryptography for association establishment; the design principles name ML-KEM key establishment as an example (DNP Users Group, undated flyer, read 25 December 2026). Parameter set, combination with ECDH and signatures not stated | The revised standard is not approved. Conformance test procedures planned from 2026; interoperability demonstration planned for autumn 2028 | Draft not read | `DNP3`; `service`. DNP3-SL is a property of the interface |
| DNP3 over TLS | TLS under the DNP3 data link, device to device. TLS 1.0 or later; support required for an RSA key-transport suite, for RSA or DSS signatures, and for RSA and Diffie-Hellman key exchange with a maximum key size of at least 1,024 bits; no minimum key length (IEEE 1815-2012, 7.8) | IEEE 1815-2012 7.8, from IEC/TS 62351-3 ed. 1; IEC 62351-3:2023 where the referencing document says so | As MMS over TLS, where IEC 62351-3:2023 applies | The 2012 edition binds a device to the edition 1 requirements. TLS does not reach serial devices | As TLS. IANA registers 19999 as `dnp-sec`; the entry names no mechanism | `TLS` carrying `DNP3`; one or two `service` interfaces (5.1) |
| PTP, no security | None | IEC/IEEE 61850-9-3:2016, a profile of IEEE 1588-2008; no security clause | None. Nothing to migrate | Spoofed time. Conduit and port control | That PTP runs, at layer 2 (IEEE 1588-2008, Annex F, which the profile requires) | `PTP`; `peer`. A device on the 2016 profile states `protocolVersion` 2.0 |
| PTP with the AUTHENTICATION TLV | ICV with a symmetric key (16.14). Implementations should implement at least HMAC-SHA256-128 (16.14.3.9). Other algorithms by object identifier through key management, out of scope (16.14.2) | IEEE 1588-2019, 16.14 and Annex P; `protocolVersion` 2.1 (7.5.4, 19.2) | Data path: symmetric. Key management is the question. `draft-ietf-ntp-nts-for-ptp` is an Internet-Draft | Key distribution is not standardised in IEEE 1588. Annex P (informative) gives GDOI and TESLA as examples | TLV and ICV visible; key not | `PTP`; `peer` |
| PTP with GDOI | GDOI SA TEK payload for IEC 61850-9-3 (62351-9, clause 8.5.8) `[A]`. IEEE 1588d-2023 adds informative GDOI guidance reusing the RFC 8052 values; its example uses IKEv1 phase 1 with X.509 signatures | IEC 62351-9:2023; IEEE 1588d-2023 (published 20 June 2024) | As GDOI | As GDOI | As GDOI | `PTP`; `peer`; keys from the `GDOI` interface |
| GDOI | IKEv1 phase 1 (RFC 2409; main mode protects identities), authenticated with the IKEv1 methods, preshared keys included (RFC 6407, 7.1.1); GROUPKEY-PULL; GROUPKEY-PUSH signed with RSA, DSS or ECDSA (5.3.6 of the RFC); IEC extension of RFC 8052: HMAC-SHA256-128, HMAC-SHA256, AES-GMAC-128/-256; AES-CBC, AES-GCM; mandatory algorithms deferred to IEC TR 61850-90-5. Phase 1 groups for IEC use not read | RFC 6407 (obsoleted by RFC 9838); RFC 8052; IEC 62351-9:2023, clause 8 `[A]` | No post-quantum key exchange or signature. A strong preshared key in Phase 1 protects the keys that Phase 1 derives (RFC 8784, 1). IEC 62351-9:2023: no specific post-quantum measures are provided yet; Annex B.11 not read `[A]` | IKEv1, deprecated by RFC 9395. The IETF replaced GDOI by G-IKEv2; IEC 62351-9 does not profile it `[A]` | IKE phase 1 and the GDOI exchanges. A key server should listen on UDP 848 (IANA `gdoi`); UDP 4500 can be used with NAT traversal (RFC 6407, 2.2). Group keys travel inside protected exchanges | `GDOI`; `interconnect` |
| G-IKEv2 | IKEv2 based: registration in IKE_SA_INIT and GSA_AUTH; rekey in GSA_REKEY. Controller authentication implicit or by signature (RFC 7427 format); key wrap negotiated | RFC 9838 (November 2025; obsoletes RFC 6407) | RFC 9370 and RFC 8784 now; an extension such as RFC 9867 where a group controller needs the initial IKE SA protected; ML-KEM for IKEv2 in the RFC Editor queue. No ML-DSA for G-IKEv2 found | IEC 62351-9 does not profile it `[A]`. No RFC 8052 equivalent: RFC 9838, section 7, expects separate documents, if needed; none found | IKE_SA_INIT (transforms offered); of GSA_AUTH the message header, not the payloads inside. UDP 500, 4500 or 848 | `G-IKEv2`; `interconnect` |

### A.2 Industrial protocols

| Protocol variant | Cryptography defined | Standard | Post-quantum option | What blocks it | Passive view | `protocol`; interface type |
|-----------|----------------------|-----------|-------------|-------------|-------------|-----------|
| Modbus/TCP, plain | None | Modbus Application Protocol over TCP; port 502 (IANA `mbap`) | None. Nothing to migrate | The conduit | Function codes and unit identifiers; no version on the wire (8.5) | `Modbus/TCP`; `service` |
| Modbus/TCP Security | Modbus/TCP inside TLS 1.2 or better (R-32); mutual X.509 authentication; minimum suite with an RSA key TLS_ECDHE_RSA_WITH_AES_128_GCM_SHA256 (R-14); key exchange based on RSA as the mandatory suite specifies it (R-39), which does not settle whether RSA key transport is required as well; a suite with NULL encryption where encryption is not required (R-49); HMAC-SHA-256 required, HMAC-SHA-1 and MD5 not allowed; client role in certificate extension 1.3.6.1.4.1.50316.802.1 (R-21) | MODBUS/TCP Security Protocol Specification v3.6, 30 July 2021, public | Through TLS 1.3 only: RFC 10024 hybrid groups. The specification does not exclude TLS 1.3 | Based on TLS 1.2 (section 6.2 of the specification); mandatory items are TLS 1.2 items; no TLS 1.3 profile. RSA and ECDSA certificates and ECDHE are quantum-vulnerable | Port 802 (IANA `mbap-s`). TLS 1.2: version, suite, key exchange, certificates with role; with a NULL suite, also the application data. TLS 1.3: not the certificate or role | `TLS` carrying `Modbus/TCP`; one or two `service` interfaces (5.1) |
| OPC UA, RSA policies (Basic256Sha256, Aes128_Sha256_RsaOaep, Aes256_Sha256_RsaPss) | Application certificates; OpenSecureChannel with RSA, then symmetric keys from exchanged nonces; modes Sign and SignAndEncrypt. Part 2 maps the three policies to IEC 62443-4-2 for SL 1 to SL 3 | OPC 10000-2 and 10000-6, release 1.05; policies in the OPC Foundation profile database. IEC 62541 is the IEC edition | None found. 28 policies in the ClientServer folder of the UACore 1.05 profile group (read 25 December 2026): none with ML-KEM or ML-DSA | No post-quantum policy exists. Keys are RSA. By Part 2, forward secrecy comes with the ECC and Diffie-Hellman policies, not with these three | UACP `ProtocolVersion`; in OpenSecureChannel the policy URI, the sender's certificate, the thumbprint of the receiver's certificate. The `MessageSecurityMode` field is encrypted (Part 6, 6.7.4) | `OPC UA`; `service` |
| OPC UA, policy None and the deprecated RSA policies (Basic128Rsa15, Basic256) | None for policy None. The deprecated policies use RSA | OPC 10000-2 (4.3.17: downgrade attack) | Not applicable | A server that offers them exposes a downgrade | Policy None: unprotected; version visible. Deprecated policies: policy URI visible | `OPC UA`; `service` |
| OPC UA, ECC policies for nistP256, nistP384, brainpoolP256r1, brainpoolP384r1, curve25519 and curve448. Current: the names ending in `_AesGcm` and `_ChaChaPoly`. Deprecated: the names without that ending | ECC certificates; ephemeral ECDH with HKDF-derived keys; ECC for signature only (Part 2, 3.1.24; Part 6, 6.8.1). One curve for the ephemeral keys of each policy | OPC 10000-6, 6.8; OPC Foundation profile database | None found. ECDH and signatures are quantum-vulnerable | No ML-KEM or ML-DSA policy | UACP `ProtocolVersion`; the policy URI, the certificate and the thumbprint. OpenSecureChannel is signed and not encrypted, so its body is also visible, with the `MessageSecurityMode` and the ephemeral public keys in the nonces. Part 6, Figure 13 (6.7.2.1), shows it; 6.8.1 (ECC supports only digital signatures) and the open62541 code `[S7]` agree. 6.7.4 says in general that these messages are signed and encrypted when the mode is not None | `OPC UA`; `service` |
| OPC UA, RSA_DH policies (RSA_DH_AesGcm, RSA_DH_ChaChaPoly) | RSA certificates with Diffie-Hellman key agreement in the group ffdhe3072, and keys derived as for ECC; AES-GCM or ChaCha20-Poly1305 | OPC 10000-6, 6.9; OPC Foundation profile database | None found. RSA and Diffie-Hellman are quantum-vulnerable | No ML-KEM or ML-DSA policy | UACP `ProtocolVersion`; the policy URI, the certificate and the thumbprint. OpenSecureChannel is signed and not encrypted (6.9), so its body is also visible, with the `MessageSecurityMode` and the Diffie-Hellman public values in the nonces | `OPC UA`; `service` |
| OPC UA over HTTPS and WebSockets | TLS for confidentiality and integrity | OPC 10000-6 mappings (clause text not read); IANA `opcua-tls` 4843 | Through TLS 1.3 groups and signature schemes, where the mapping allows | Whether Part 6 restricts TLS versions and suites was not read | TLS view | `TLS` carrying `OPC UA`; one or two `service` interfaces (5.1) |
| OPC UA PubSub | Symmetric message security with keys from a Security Key Service (clause text not read) | OPC 10000-14 | Messages are symmetric, so resistant if the keys are. The Security Key Service session follows the Client/Server rows | Key delivery by the Security Key Service | Not read | `OPC UA`; `service` |
| EtherNet/IP, plain | None | ODVA EtherNet/IP (CIP Volume 2); TCP and UDP 44818, UDP 2222 | None. Nothing to migrate | The conduit | Encapsulation and CIP headers | `EtherNet/IP`; `service` |
| CIP Security, certificates | TLS on TCP 2221, DTLS on UDP 2221; X.509 certificates. Edition 1.21: TLS 1.2 and DTLS 1.2 only. 1.13: GCM suites required, RSA suites optional. 1.18: encrypt-then-MAC (RFC 7366) for CBC suites. Suite names and key sizes not read | ODVA, The CIP Networks Library, Volume 8, v1.22 (odva.org, 21 December 2026); change list read: PUB00317 R24 rev 1, up to edition 1.22 | None found in ODVA documents read. TLS 1.3 proposed in ODVA papers of 2018 and 2023 | Volume 8 allows only TLS 1.2 and DTLS 1.2 (edition 1.21; no change named in the list of mandatory changes for 1.22); a new edition, conformance tests and product updates are needed | Port 2221 (IANA `ethernet-ip-s`); TLS 1.2 or DTLS 1.2 handshake in clear | `TLS` or `DTLS` carrying `EtherNet/IP`; one or two `service` interfaces (5.1) |
| CIP Security, pre-shared key | Same transport; PSK. Constrained profile (1.12): DTLS with PSK; TLS_ECDHE_PSK_WITH_NULL_SHA256, _AES_128_GCM_SHA256, _CHACHA20_POLY1305_SHA256 (ODVA, 2023); the 1.22 change list also mentions a certificate suite that may be dropped after commissioning. 1.18: three non-forward-secret PSK suites for Constrained; names not read | As above | In ECDHE_PSK the premaster secret joins the ECDH output and the PSK (RFC 5489, 2): with the encrypting suites, a recorded session is exposed only if the ECDH is broken and the PSK is known. The NULL suite does not encrypt (RFC 5489, 4.2). Non-forward-secret suites depend on the PSK alone | The PSK is the long-term secret; its provisioning is outside the transport | As above; with the NULL suite, also the application data | `DTLS` or `TLS` carrying `EtherNet/IP`; one or two `service` interfaces (5.1) |
| PROFINET, plain and Security Class 1 | None on the protocol exchanges. Class 1: read-only DCP settings, signed GSD files | PROFINET specification V2.5; IANA `profinet-rt`, `-rtm`, `-cm` 34962 to 34964 | Not applicable. GSD signature algorithm not read | Class 1 adds no protocol cryptography | Cyclic frames and DCP in clear | `PROFINET`; `service` |
| PROFINET Security Class 2 and 3 | Certificates for devices and operators with certificate management; Class 3 adds optional confidentiality of cyclic data. AES-GCM named on PI's public security page; the algorithms of the profile not read | PROFINET V2.5 security profile (July 2026, member document); IANA `profinet-cm-sec` 34965, `profinet-rt-sec` 34966 (10 March 2026) | None found in the documents read. PI lists preparing for post-quantum cryptography among the activities of its working group CB/PG 10, without algorithm or date (profibus.com, 25 December 2026) | Functions in test (PI, 24 November 2025); the profile is a member document | Secured ports; content not read | `PROFINET`; `service` |

### A.3 Conduits, enrolment and signing

| Protocol variant | Cryptography defined | Standard | Post-quantum option | What blocks it | Passive view | `protocol`; interface type |
|-----------|----------------------|-----------|-------------|-------------|-------------|-----------|
| IKEv2 and IPsec, classical | (EC)DH key exchange; signature or PSK authentication; IKEv2 (RFC 8247, sections 2.1, 2.4 and 3.1): AES-CBC MUST, AES-GCM and ChaCha20-Poly1305 SHOULD; group 14 MUST, group 19 SHOULD; RSA signature and preshared-key authentication MUST, ECDSA SHOULD. ESP (RFC 8221, section 5): AES-CBC and AES-GCM MUST, ChaCha20-Poly1305 SHOULD | RFC 7296; RFC 8247 (IKEv2); RFC 8221 (ESP) | See the next three rows | DH, ECDH, RSA and ECDSA are quantum-vulnerable; AES and the PRFs are not | IKE_SA_INIT in clear; later IKE messages encrypted; ESP shows the SPI | `IKEv2`, `IPsec`; `interconnect` |
| IKEv2 with post-quantum preshared keys | A PPK is mixed into the key derivation; (EC)DH and the authentication method unchanged, authentication strengthened by the PPK (RFC 8784, 1) | RFC 8784 | Available now. Protects the IPsec SAs and later IKE SAs; not the initial IKE SA | PPK distribution for each pair; certificate-based authentication stays classical | USE_PPK notification in IKE_SA_INIT | `IKEv2`; `interconnect` |
| IKEv2 with multiple key exchanges and ML-KEM | Up to seven additional key exchanges in IKE_INTERMEDIATE (RFC 9370, 2.2.1) | RFC 9370; RFC 9242; `draft-ietf-ipsecme-ikev2-mlkem` -09 | RFC 9370 now. ML-KEM for IKEv2 in the RFC Editor queue | Gateways need RFC 9242 and RFC 9370; IKE fragmentation (RFC 7383) avoids IP fragmentation of key exchanges larger than the path MTU. Certificate-based authentication stays classical | Proposals in IKE_SA_INIT; IKE_INTERMEDIATE encrypted | `IKEv2`; `interconnect` |
| IKEv2 post-quantum authentication | ML-DSA and SLH-DSA through the RFC 7427 digital signature method | `draft-ietf-ipsecme-ikev2-pqc-auth` -12 | RFC Editor queue; no RFC | Not an RFC; certificates need ML-DSA (RFC 9881) or SLH-DSA (RFC 9909) | Not read | `IKEv2`; `interconnect` |
| EST | HTTP over TLS; client authentication with a certificate, with a certificate-less TLS cipher suite, or with HTTP Basic or Digest inside TLS (RFC 7030, 2.2); PKCS #10 or CMC requests | RFC 7030, updated by RFC 8951, RFC 8996, RFC 9908 | The protocol is algorithm-neutral. No EST-specific post-quantum document found | The TLS stack and the CA's post-quantum certificate profile | TLS view | `EST`; `management` |
| SCEP | CMS messages over HTTP; AES128-CBC and SHA-256 required; 3DES-CBC and SHA-1 optional; DES and MD5 not allowed (RFC 8894, 2.9) | RFC 8894 (Informational) | None found | RSA-based design; no post-quantum document found | HTTP with CMS messages; message types visible | `SCEP`; `management` |
| CMP | CMP's own message format (`PKIMessage`), with a CRMF or PKCS #10 request in the body, over HTTP (RFC 9811) or CoAP (RFC 9482). Signature or MAC protection; KEM-based protection (RFC 9810, 5.1.3.4). Mandatory: sha256WithRSAEncryption, PBMAC1 with HMAC-SHA-256 (RFC 9481, 7.1) | RFC 9810; RFC 9811; RFC 9481; RFC 9483 | The structure is ready; identifiers from RFC 9881, 9935, 9882. No RFC gives a post-quantum mandatory set | CA and RA products; the mandatory set is classical; no OT profile | HTTP or CoAP; messages signed or MAC-protected where CMP's own protection is used (it is optional, RFC 9810, 5.1.3), not encrypted unless EnvelopedData is used | `CMP`; `management` |
| Post-quantum certificates and CMS | ML-DSA (RFC 9881), ML-KEM (RFC 9935), SLH-DSA (RFC 9909), HSS and XMSS (RFC 9802) and composite ML-DSA (RFC 10073) in X.509; ML-DSA (RFC 9882), SLH-DSA (RFC 9814), HSS and LMS (RFC 9708), composite ML-DSA (RFC 10082) and ML-KEM (RFC 9936) in CMS | As listed; FIPS 203, FIPS 204 and FIPS 205 | Available as RFCs | No OT protocol profile read says which of them to use | TLS 1.3 and IKEv2 encrypt the certificates. No post-quantum algorithms will be specified for TLS 1.2 (RFC 9851, 2). RFC 9851 does not apply to DTLS, in any version (section 1), so it says nothing on the DTLS 1.2 that CIP Security also uses | Not a protocol |
| Firmware and update signing, classical | RSA or ECDSA signature over the image or manifest. IEC 62443-4-2:2019: CR 3.4, 3.10, 3.12, 3.14, 4.3; requirement texts not read `[A]` | IEC 62443-4-2:2019 | See the next row | Quantum-vulnerable; the verifier is often in ROM (8.2) | Where the transfer is not encrypted, the package. In the CMS format of RFC 4108 (section 2) the signature stays readable even when the firmware inside is encrypted | Not a protocol: update attributes of 8.2 |
| Firmware and update signing, post-quantum | LMS and HSS (RFC 8554), XMSS and XMSS^MT (RFC 8391); of their parameter sets, NIST SP 800-208 approves those that use SHA-256; ML-DSA (FIPS 204); SLH-DSA (FIPS 205). CNSA 2.0: LMS and XMSS in the 2022 advisory; the 2026 FAQ allows ML-DSA for firmware, and does not allow HSS and XMSS^MT or approve SLH-DSA | RFC 8554; RFC 8391; NIST SP 800-208; CNSA 2.0 advisory PP-22-1338 and FAQ PP-26-3194 | Available now | State management of a hash-based key; whether the verifier can be replaced (`verifierReplaceable`) | As in the previous row | Not a protocol: update attributes of 8.2 |

### A.4 Secondary sources

-   `[S1]` Hussain, Ustun and Kalam, A Review of IEC 62351 Security Mechanisms for IEC 61850 Message Exchanges, IEEE Transactions on Industrial Informatics, vol. 16, no. 9, September 2020, pages 5643 to 5654. It describes IEC 62351-4:2018 and a draft of IEC 62351-6.

-   `[S2]` Two preprints of 2026 on IEC 62351-6: arXiv 2608.22123 and arXiv 2612.06511. Both call HMAC-SHA256 and AES-GMAC the recommended MACs, and neither calls one mandatory.

-   `[S3]` Herath and others, CIGRE US 2025, arXiv 2511.18748: AES-GMAC-128 as the primary recommendation of IEC 62351-6.

-   `[S4]` libIEC61850, `src/r_session/r_session.h` (algorithm identifiers of the R-session protocol) and the session header handling, tag v1.6.2.

-   `[S5]` Cremers, Dehnel-Wild and Milner, Secure Authentication in the Grid: A Formal Analysis of DNP3: SAv5, ESORICS 2017.

-   `[S6]` OpENer, branch `CIPSecurity` (`ethernetipsecurity.c`), and the Wireshark dissector `packet-enip.c`: the suites and objects that implementers read from ODVA Volume 8.

-   `[S7]` open62541, source code (`plugins/crypto/openssl/securitypolicy_eccnistp256.c` and `securitypolicy_generic_ecc_aead.c`): the ECC policies apply no asymmetric encryption.

Annexes B to D
--------------

*Outline.*

-   **B. IEC 62443 terms and methodology terms.** Product supplier, system integrator, asset owner, zone, conduit and security level, each matched to the methodology's term, or marked as having none.

-   **C. Sector notes.** Electricity first: typical systems, protocols and regulators. Water and manufacturing are added with their chapters.

-   **D. Example documents.** The libIEC61850 and lib60870 records and their SBOMs, the protection IED records, the reference substation's system record, and the records still to come from chapter 12.

Decisions
---------

1.  **Sectors.** Decided: electricity first. Water and manufacturing follow once the electricity chapters have been reviewed.

2.  **Where profiles live.** Decided: OT-specific profiles live in this document, and generic profiles stay in Release 1. The substation component profile is published in Release 1, and this document applies it. Each rule has one home.

3.  **A general OT system profile.** Decided: one profile, `ot-system`, with the substation as its first worked example (8.3). Drafted as a rules file in Working Draft 0.2, extending System Disclosure from Release 1.

4.  **Passive observation.** Decided: no OT rule on observation methods. The existing values record how each value was obtained, and hidden values are stated as `unknown` (8.5).

5.  **A real product.** Decided: start with libIEC61850, an open-source IEC 61850 stack (chapter 10). The OPC UA example moves to the manufacturing chapters.

6.  **Ownership.** Open: whether to approach a sector body to co-own the document.
