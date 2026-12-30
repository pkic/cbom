# Carried past Release 1

Items that are not closed by the Release 1 publications and are carried into the next phase of
work. This file starts the register that replaces `open-questions.md` after the line (record 0027).
`open-questions.md` is kept as history. Every item here was recorded on 16 November 2026, during
the closing pass over Publications 1 to 4.

Each item says where it came from, what is already settled about it, and what is left.

On 18 November 2026 the working group widened Release 1 before issue, and most items were resolved in it. Each item ends with its resolution. R2-30 to R2-34 were resolved on 12 December 2026. R2-07 is partly resolved.

## Methodology

**R2-01 — An attribute for the vendor's intrinsic data.**
From: Data Exposure; Publication 2, 11.6. Settled: the vendor states the data an interface exists to
carry for the product's own operation (credentials, keys, tokens, configuration); the operator states
the conveyed payload in its own register. Left: the attribute itself, for example how long a
credential stays valid, and the profile that requires it.
Resolved in Release 1, 18 November 2026. The baseline v0.10 gains `intrinsicData` (I12) and `credentialLifetime` (I13) at MAY, with `credentialLifetime` asked for when `intrinsicData` is not `none`. Publication 2, C.1 and 11.6.

**R2-02 — Grace periods in the rules-file format and the validator.**
From: Q15. Settled: a tightened rule takes effect after a grace period the profile recommends, and a
contract may set a different one. Left: a field in the rules-file format and support in
`validate_cbom.py`, which today report a tightened rule as a failure at once.
Resolved in Release 1, 18 November 2026. A rule, member or override can carry `graceUntil`. Before that date the validator reports a failure as `grace` and does not count it; `--as-of` sets the date. Publication 2, 9.4 (T10) and 9.5; Publication 3, 15.6.

**R2-03 — The claim format's `assessed` field.**
From: the verb convention (a tool evaluates, a rule checks, a claim is verified). Left: renaming the
field to `evaluated`, which changes the claim format version.
Resolved in Release 1, 18 November 2026. Claim format 0.2 renames `assessed` to `evaluated` and adds the `unresolved` and `grace` lists. Publication 2, 9.5.

## Profiles and tooling

**R2-04 — `verifierPopulation` and `trustDomain` in PQC Migration Extended.**
From: Publication 2, 7.4 (provisionally decided at SHOULD, on the `entity-authentication` and
`non-repudiation` purposes). Left: the validator and `check_profile.py` must let a derived profile
add members to an inherited group before the rules can be written.
Resolved in Release 1, 18 November 2026. An override can add members to a group with `addMembers`, and a member can be limited to some group keys with `forKeys`. PQC Migration Extended v0.3 adds `verifierPopulation` and `trustDomain` to G1 for entity authentication and non-repudiation. Publication 2, 6.4 and 6.8.

**R2-05 — Two checker gaps in PQC Migration Extended.**
From: the profile's pending-tooling notes. Left: a `refersTo` constraint for I8, and reading
`cryptographicPurposes` in the scope-narrowing check.
Resolved in Release 1, 18 November 2026. `refersToLocal` checks that a value names a component of the same record, and the profile checker rejects a derived profile that drops a base purpose. Publication 2, 6.2 and 6.8.

## Use cases

**R2-06 — The substation system overlay.**
From: record 0024. Settled: the overlay's rules (S1 to S5) and a `system` subject type accepted only
by the overlay. Left: the rules file, the subject type in the validator, and reporting of cited
verdicts beside the overlay's own (Q68).
Resolved in Release 1, 18 November 2026. Superseded by the System Disclosure profile v0.1, with subject type `system`, and the validator's `--cited-profile` option. Publication 2, 8.2 and 9.4 (T11).

**R2-07 — The rest of the substation worked example.**
From: record 0024. Left: records for the bay controller, station gateway, station server and WAN
router, and the system document; review by a protection IED supplier and a transmission or
distribution operator.
Partly resolved in Release 1, 18 November 2026. The lib60870 product record and the reference substation's system record are worked examples. Left: values marked to confirm in the lib60870 record, and a real supplier product for the IED.

**R2-08 — `designUse` as a general facility.**
From: record 0024. Settled: `designUse` stays in the substation overlay. Left: whether other derived
documents need it.
Resolved in Release 1, 18 November 2026. `designUse` is defined in System Disclosure, so any system record can state it.

**R2-09 — The IoT device estate profile.**
From: the IoT use case. Settled: the subject is a device model (Q62); a hard limit is recorded in
`resourceLimits` (Q63); the profile extends the change core (Q64); who can install firmware is
`updateAuthority` (Q65). Left: the rules file; whether `resourceLimits` is MUST, and with it
`integrationConstraints`; `updateSupportStatus`, `keyProvisioning` and `terminationOptions`;
values of `executionEnvironment` that fit devices; whether the physical attack surface is in scope; the
worked interface.
Resolved in Release 1, 18 November 2026. The IoT Device Estate profile v0.1 extends the change core, with two soil sensor records as worked examples. Publication 2, 8.2; Publication 3, Chapter 16.

**R2-10 — A transparency-service annex for shared CBOMs.**
From: the Assurance use case. Settled: a digest is SHA-256 over the published file, byte for byte.
Left: whether an informative annex describes transparency services.
Resolved in Release 1, 18 November 2026. Publication 3, informative Annex E. No profile requires registration.

## Application domains

Items raised by the application domain documents after Release 1: the SaaS and cloud services
domain document (Working Draft 0.1, 16 November 2026), the operational technology domain
document (Working Draft 0.2, 17 November 2026), and the telecom service-assurance overlay draft
(17 November 2026).

**R2-11 — The subject type `service` in the baseline and the change core.** Baseline part applied to Release 1, 17 November 2026.
From: the SaaS and cloud services domain document, 8.1. Settled: `service` is already a value in
`profile.schema.json`. Left: adding it to the accepted subject types of the interface disclosure
baseline, and later of the change core. A derived profile may narrow its base's subject types but
never widen them, so no service profile can extend either until they accept `service`. Adding a
subject type changes no rule for product or deployment records. Tested in `drafts/saas-keycloak/`:
with the change, a service record conforms; without it, it fails P3 and P5 and nothing else.
Applied: the interface disclosure baseline v0.10 accepts `service`, identified by a tag URI, and the
service profiles in `drafts/saas-keycloak/` now extend it. Left: the change core.
Resolved in Release 1, 18 November 2026. The change core v0.2 accepts subject type `service` and the update mechanism `provider-managed`.

**R2-12 — Key custody on storage interfaces.**
From: the SaaS and cloud services domain document, 8.2 and Annex B. Proposed: `keyCustodySupported`
on a service record's storage interfaces, as a set from `provider-managed`, `customer-managed` and
`external`, and `keyCustody`, as one of those values: on the service record the default a new tenant
gets, on a tenant record the tenant's choice. Because `keyCustodySupported` is a capability, a service
profile declares orientation `both` (C12). Tested in `drafts/saas-keycloak/`. Left: the attribute list,
the vocabulary, and the CycloneDX mapping.
Resolved in Release 1, 18 November 2026. Key custody is in the Service Disclosure profile v0.1 and its restricted variant.

**R2-13 — A `change-notice` context kind.**
From: the SaaS and cloud services domain document, chapter 7. Proposed: a context kind that points
to where a provider announces changes, so that a customer's policy can judge whether the record it
holds is current. Left: the context kind in the baseline's `contextKinds`, the CycloneDX reference
types that can carry it, and a check under requirement C18.
Resolved in Release 1, 18 November 2026. The baseline defines the context kind `change-notice`, and Service Disclosure requires it. Publication 2, 12.4.

**R2-14 — The subject type `system` in the baseline.** Resolved, 17 November 2026.
From: the OT domain document, 8.3. Decision: the baseline accepts `system`, identified by a tag URI
(RFC 4151) like a deployment. A system record describes one system design as its integrator
delivers it, at the stage `configured`. Like a deployment record, it lists the interfaces in use,
each joined by `correspondsTo` to the product interface it realises, so it cites the product records
rather than repeating them. It differs from a deployment record only in its subject: one design built
at many sites, not one site. Tested in `drafts/r2-14-system/`: the baseline as v0.10-draft, with
`service` (R2-11) and `system` added and no other change, is well-formed. A system record for the
reference substation conforms to it, and inherits the implementing libraries from the protection IED
record through the join; against v0.9 it fails P3 and P5 and nothing else. Applied to Release 1, together
with R2-11: the interface disclosure baseline v0.10 and the interface enumeration profile v0.4. The
draft overlay `ot-system` in `drafts/ot-system/` extends v0.10.

**R2-15 — A generic home for the overlay rules.** Resolved, 17 November 2026.
From: the OT domain document, 8.3. Decision: the two rules stay in `ot-system` until a second sector
writes an overlay. When the telecom service-assurance overlay is drafted, both rules move to a generic
overlay profile in the Operation group document, with subject type `system`, and `ot-system` and the
telecom overlay extend it. Moving them earlier would create a generic profile with one user and
nothing to test it against.
Applied in drafts, 17 November 2026: the telecom service-assurance overlay is drafted
(`drafts/telecom-service-assurance/`), and the rules moved to the generic overlay `system-disclosure`
(`drafts/system-disclosure/`), which `ot-system` v0.2-draft and the telecom overlay extend. S4, the key
provider, moved as well, because telecom needs it: N32 and SBI certificates come from the operator's
PKI. Left: the working group to confirm the move of S4, and the generic overlay's place in the
Operation group document.
Resolved in Release 1, 18 November 2026. The move of S4 is confirmed. System Disclosure v0.1 is published in Release 1, and the OT and telecom drafts extend it.

**R2-16 — `keysStoredIn` on interfaces that use no key.** Resolved, 17 November 2026. No profile change.
From: the OT domain document, 10.3. The libIEC61850 record failed `pqc-migration-ot#I3` on its MMS,
GOOSE and SV interfaces because it left `keysStoredIn` out. The literal `none` already means "this
interface uses no keys" (PQC Migration Extended I8, decision 0022, K3), and I3 accepts it. With
`keysStoredIn` set to `none` on those interfaces, the record passes I3. Left: an editorial change to
the note of `pqc-migration-ot#I3` in its next version, naming the literals `none`, `out-of-band` and
`product-managed` as PQC Migration Extended I8 does.

**R2-17 — R-GOOSE and R-SV in the list of protocol names.** Resolved, 17 November 2026.
From: the OT domain document, chapters 5 and 10. Decision: add `R-GOOSE`, tied to IEC 61850-8-1
Amendment 1, and `R-SV`, tied to IEC 61850-9-2 Amendment 1. The session protocol that carries both is
not a separate name: an interface names the message type it carries. Applied to the list in
Publication 2, C.2, and on the Terms page after Release 1 is tagged.

**R2-18 — Checking that a system record lists every product interface.**
From: the OT domain document, 8.3 (S2), tested in `drafts/ot-system/`. S2 asks a system record to
state `designUse` for every interface of every product it cites, so that an interface left enabled and
unused is visible. The evaluator checks `designUse` on each interface the record lists. It cannot check
that none is missing: that needs a constraint that reads each cited document and looks for an
interface no `correspondsTo` points at. Left: whether to add that constraint, as a product rule on
cited documents, and whether a missing interface is a failure or a warning. The same check would
serve deployment and service records.
Resolved in Release 1, 18 November 2026. The product constraint `coversCitedInterfaces` checks that every interface of each cited record is matched. System Disclosure P2 uses it.

**R2-19 — One boundary rule for zones and operator boundaries.**
From: the telecom service-assurance overlay, tested in `drafts/telecom-service-assurance/`. The OT
overlay states a zone for each interface and the conduit a path crosses. The telecom overlay states
whether a connection crosses the operator boundary and the component that terminates it. Both are an
attribute that says a connection crosses a boundary and a pointer to the component that guards it.
They stay separate for now, because IEC 62443 zones and 3GPP security domains are defined differently.
Left: whether a third sector shows the same shape, and if so, whether one generic rule with a
sector vocabulary replaces both.
Resolved in Release 1, 18 November 2026. Zones and operator boundaries stay sector rules. Publication 3, Step 2, gives the pattern as guidance.

**R2-20 — Checking a value against a list the record declares.**
From: both overlays. An interface's `zone` should be one of the system's `zones`, and its
`carriesService` one of the system's `services`. A `crossesConduit`, `proxiedBy` or `keysProvidedBy`
should name a component of the same record. The evaluator checks each value on its own and cannot
compare it with another attribute of the same document. Left: whether to add a constraint that does,
and whether a mismatch is a failure or a warning.
Resolved in Release 1, 18 November 2026. `inSubjectList` checks a value against a list the record declares, and `refersToLocal` checks a pointer to a component. Publication 2, 6.2.

**R2-21 — What terminates an interface's cryptography.** Resolved in Release 1, 19 November 2026.
From: the telecom domain document, 8.4, and the Keycloak records, where the ingress terminates TLS for
Keycloak's HTTP listener. Decision: the baseline v0.10 defines `terminatedBy` (I14) at MAY, checked with
`refersToLocal` and the literals `workload` and `platform`. Deployment Disclosure v0.3 raises it to MUST on
every interface but storage, and Service Disclosure v0.1 to SHOULD. IoT Device Estate's
`terminationOptions` stays as the product-level statement of what a device model allows.
Publication 2, C.1 and 8.2.


**R2-22 — Keys held outside the record.**
From: the OT document (10.4) and the SaaS tenant draft (8.4, 8.6). `keysStoredIn` names a component of
the same record. OT writes `out-of-band` where the key plane lives outside the library, and SaaS writes
`external-key-service` where the tenant's own service holds the keys. Publication 2, position 31, stops
a derived profile adding values to a vocabulary that does not key a group. Left: one set of literals for
keys held outside the record, added to PQC Migration Extended, and the drafts checked against it.
Proposed, and applied in the working drafts on 19 November 2026. The literals stay those of PQC Migration Extended I8: `none`, `out-of-band` and `product-managed`. The SaaS key-custody draft uses `out-of-band` for keys held by the tenant's own service and drops `external-key-service`. Where that service has a record, the tenant record names it with `keysHeldBy`, as before. The OT document already used the Release 1 literals.

**R2-23 — Certification impact in the change core.**
From: the financial services outline (HSM profile, 8.1), the telecom document (NESAS and SCAS) and the
SaaS document (FedRAMP). `certificationImpact` exists only in the substation component profile.
Publication 3, position 36, keeps module validation out of the change core. Left: whether
`certificationImpact` and `impactedCertification` move into the change core, or the HSM profile is based on
PQC Migration Extended instead.
Proposed, and applied in the working draft on 19 November 2026. The change core and PQC Migration declare `certificationImpact` (I17, SHOULD) and `impactedCertification` (I18, SHOULD) under the same ids, with the vocabulary moved from the substation component profile. That profile raises change-core#I17 to MUST and no longer declares its own I1 and I2. Module validation stays out of the change core, so Publication 3 position 36 stands. An HSM profile extends PQC Migration Extended and gets both. Verdicts are unchanged; the rule ids in substation reports change.

**R2-24 — Which device profile applies where.**
From: the OT, telecom and financial services documents. OT field devices use the substation component
profile, telecom SIMs and eSIMs follow IoT Device Estate, and financial services cards and terminals
extend it. OT does not mention IoT Device Estate, though water telemetry RTUs fit it. Left: a rule for
choosing between the two, written in the Change planning group document.
Proposed. IoT Device Estate is for a device model in a fleet, where the decision is update, replace, shield or accept per model and resource limits decide it. The substation component profile is for a component of an engineered system, where certification impact and real-time limits decide it. A device may be evaluated against both. SIMs and eSIMs, payment cards and terminals, and water telemetry RTUs follow IoT Device Estate; protection IEDs follow the substation profile. The rule is written in the Change planning group document, and the OT document says so in chapter 6.

**R2-25 — Shared names for boundary rules.**
From: the OT document (8.3), the telecom document (8.2) and the financial services outline (4).
Follows R2-19. OT records zones and conduits, telecom a crossing value and `proxiedBy`, financial
services borrows the telecom shape, and SaaS has none. Left: a shared note in the Change planning group
document so that attribute names and checks (`refersToLocal`, `inSubjectList`) line up across sectors.
Proposed. R2-19 stands: boundaries stay sector rules. Every boundary rule has two parts: a value on each interface, checked against a list the subject declares (`inSubjectList`) or a vocabulary, and a pointer to the component that guards it, checked with `refersToLocal`. A new sector reuses the telecom names `boundary` and `proxiedBy` unless it has a recognised term of its own, as OT has for IEC 62443 zones and conduits. Financial services takes the telecom names. SaaS needs no boundary rule, because tenancy is a separate record. The note is kept in the Change planning group document.

**R2-26 — Multi-party trust networks.**
From: the financial services outline (4, 8.3) and the telecom document (4). Telecom reads interconnect
from both ends, each operator describing its own end. Financial services has a card scheme cite its
participants' records. Publication 2, position 34, limits version 1 of the model to two-party
relationships. Left: one model for a scheme or network with many participants.
Proposed. The model stays within two-party relationships (Publication 2, position 34). Each participant describes its own end, as telecom interconnect does. The scheme operator writes records only for what it runs, such as the scheme CA, directory servers and key distribution. Whether every participant can move is a policy over the set of participants' records: a new policy for the Operation group, not a new profile.

**R2-27 — Key references across records.**
From: the financial services outline (3, 8.4). The HSM has its own product and deployment records, so a
key hierarchy crosses documents. `keysStoredIn` resolves only within one document. Left: a reference by
BOM-Link and hash to a key store in another record, aligned with R2-22.
Proposed, and applied in the working draft on 19 November 2026. `refersToLocal` gains the option `orCited`: the value may then also be a BOM-Link to an interface in a record the document cites, checked as `refersToCited` checks it. PQC Migration Extended I8 and the SaaS key-custody draft use it. Where no record exists, the value stays `out-of-band` (R2-22). I8 is SHOULD, so no verdict changes. Tested in `tests/check-additions.py`.

**R2-28 — What a sector profile extends.**
From: Publication 3, position 27, and the telecom and SaaS documents (12.1, 8.1). The position says a
sector profile extends the baseline or the change core. The domain drafts extend System Disclosure,
Deployment Disclosure, Procurement and Service Disclosure, Restricted. Left: whether position 27 is read
as "directly or through a Release 1 profile", and the wording changed before ratification.
Proposed. Publication 3, position 27, reads: "A sector profile extends a Release 1 profile, directly or through another. It adds only rules specific to its sector; a rule that serves several sectors moves to Release 1 or a group document." The OT and telecom documents quote the new wording. The position is not yet ratified, so it changes before the ballot.
**R2-29 — A service that has no records to cite.**
From: the financial services worked example (AWS Payment Cryptography, chapter 11). Service Disclosure
P3 requires a service record to cite at least one record it builds on, by BOM-Link and hash, and does
not allow it to be withheld. A provider that runs its own platform on hardware whose vendor publishes no
product records cannot meet P3 honestly. Publication 3 holds that a rule no legitimate subject can satisfy
honestly is wrong, not strict (decision 0012). Left: whether P3 accepts a declared absence.
Proposed. P3 gains `orDeclaredAbsent`, as P2 has, with a vocabulary of reasons: `no-records-published`
(the products exist but their vendors publish no records) and `provider-built` (the provider wrote the
software itself and publishes no product record of it). A record that declares an absence still conforms,
and a policy can treat the absence as a gap. Not yet applied.

**R2-30 — The algorithm that verifies updates.**
From: the regulatory sufficiency register (CNSA 2.0, question CNSA-signing; CRA Annex I, Part II, point (7)),
and the automotive and healthcare outlines. The change core requires how updates reach a product (I13) and
whose updates it accepts (I14). It does not require the signature algorithm that verifies an update.
Whether that algorithm and its trust anchor can be replaced is required only by the substation component
profile (`pqc-migration-ot#I4`, `verifierReplaceable`). The update path is the root of trust: if the
verifier cannot change, nothing else on the device can migrate safely. Left: whether the change core
requires both facts.
Proposed. The change core declares two rules, guarded like I14 (`updateMechanism` not `none`):
`updateVerificationAlgorithm` (I19, MUST, an algorithm name under the inherited naming scheme, or
`none` where updates are not verified) and `verifierReplaceable` (I20, SHOULD, with the vocabulary moved
from the substation component profile: `in-field`, `bootloader-update`, `not-replaceable`). The substation component
profile no longer declares its own I4 and raises change-core#I20 to MUST, in the same way as R2-23 moved
`certificationImpact`. IoT Device Estate inherits both. The baseline is unchanged. Not yet applied.
Effect on the register: CNSA-signing moves from partial to deeper-profile, and CRA-I-2c gains the
algorithm in its evidence.
Resolved in Release 1, 12 December 2026, as proposed, with one change: I19 and I20 apply where `updateMechanism` is `physical-access`, `local-network` or `remote-managed`. A `provider-managed` service deploys its own software, so no update crosses an interface to it. The substation component profile withdraws I4 and raises change-core#I20 to MUST. The OT and IoT examples state both facts, and a new failure variant, `…-fail-core-I19`, leaves out the algorithm. CNSA-signing is now deeper-profile, and CRA-I-2c cites I19. Publication 2, C.1 and position 46.

**R2-31 — Integrity protection of what a store holds.**
From: the regulatory sufficiency register (CRA Annex I, Part I, point (2)(f)). The CRA requires stored data,
commands, programs and configuration to be protected against unauthorised modification. On a storage
interface the baseline requires `encryption` (I4) and `keyWrapping` (I10), which show confidentiality.
Where the encryption algorithm is authenticated, such as AES-GCM, it also shows integrity. Where it is
not, or where the store holds configuration that is signed rather than encrypted, the record cannot say
how integrity is protected. Left: whether to add an attribute, and at which level.
Options. (a) Add nothing: a policy infers integrity from an authenticated encryption algorithm, and
reports the rest as unknown. (b) Add `integrityProtection` to storage interfaces in the baseline at MAY,
with an algorithm name, `authenticated-encryption` where I4 already covers it, or `none`. A profile written
for CRA evidence raises it to SHOULD or MUST. (c) Add it at MUST in the baseline.
Proposed: (b). Option (a) leaves signed configuration and non-authenticated encryption unanswerable, and
(c) changes the conformance of every published record for a fact that matters to one regulation. At MAY,
no existing record changes its verdict. Not yet applied. Effect on the register: CRA-I-2f stays partial
for the baseline and becomes deeper-profile once a profile requires the attribute.
Resolved in Release 1, 12 December 2026, as option (b). The baseline v0.10 gains `integrityProtection` (I15) at MAY on storage interfaces. CRA-I-2f stays partial and names the step that makes it deeper-profile. Publication 2, C.1 and position 47.

**R2-32 — Strength for names that do not carry the key size.**
From: the comparison of the example classification set with crypto-algorithm-kb
(`docs/pkic-classification-comparison.md` in that repository). The KB and the PKIC set agree on quantum
vulnerability for every name both classify, and agree in full for 54 names. For 29 names the KB leaves the
strength unknown, because the name does not bind the parameter it depends on: 23 RSA names such as `RS256`,
`rsa_pss_rsae_sha256` and `RSA-PSS-SHA-256` (no modulus size), and 6 elliptic-curve names such as
`ECDSA-SHA256` and `ECDH-ES` (no curve). The PKIC set gives each of them a strength, which assumes a
2048-bit modulus or a particular curve. Left: whether the set may assume.
Proposed. The classification set gives no strength where the name does not bind the parameter, and says
why in a note. The algorithm-transition method reports such a finding as `indeterminate-strength` rather
than applying a schedule row chosen by an assumed strength. For a quantum-vulnerable algorithm the outcome
after 2030 is the same at every strength, so only the current status of possibly short keys changes. The
CBOM can avoid the question: where an interface states the key size, for example in `keyTypes` or the
certificate algorithm, the policy uses it. Not yet applied, because it changes published results.
Resolved in Release 1, 12 December 2026, as proposed. Classification set 0.2 gives no strength to 24 RSA names and 6 elliptic-curve names. The algorithm-transition method reports such a finding as `indeterminate-strength` and lists the possible statuses, unless every schedule row that could apply gives the same status on the evaluation date. The policies move to versions 0.5 (algorithm transition) and 0.4 (readiness gap, edge posture). The Keycloak product result now has 48 findings of indeterminate strength. Publication 2, 10.3 and position 48.

**R2-33 — Identifying a product that has no package URL.**
From: the Luna T7 record written from its FIPS 140-3 security policy (`drafts/hsm-luna-t7/`). P3 requires a
product to be identified by a package URL. A hardware module is known by its manufacturer's part numbers
and its CMVP certificate, both of which the record carries, but by no package URL. A writer other than the
vendor could mint a `pkg:generic` URL, but it would not be the vendor's and two writers could mint
different ones. Left: whether P3 accepts other stable identifiers for a product.
Proposed. P3 accepts, for a product, a package URL or a manufacturer part number (`mpn`) together with the
manufacturer's name, since CycloneDX 2.0 defines `mpn` as assigned by the original manufacturer. A record
may add the module validation reference, but a certificate covers several part numbers and versions, so it
does not identify the subject alone. Not yet applied.
Resolved in Release 1, 12 December 2026, as proposed. P3 in the baseline and in Interface Enumeration accepts, for a product, an `mpn` identity whose party is the manufacturer, named by its organisation. The Luna T7 record passes P3 on its part numbers. Publication 2, 6.1 and position 49.

**R2-34 — A capability status that the source does not state.**
From: the same record. G1.1 requires a capability status for every purpose on every interface and cannot
be withheld. A security policy states what a module does in the validated firmware and never what the
vendor plans, so a record written from it cannot say whether the cloning protocol, the PED tunnel or the
firmware verifier will move to a post-quantum algorithm. The record leaves those entries out and marks them
unknown, and G1 fails twelve times. Left: whether a third-party writer may mark the status unknown.
Proposed. Keep G1.1 non-withholdable, so that a vendor cannot conform without stating its plans, and let a
document whose author is not the subject's supplier mark the status `unknown`, which fails the rule in the
same way as any other unknown MUST fact but is reported as `unknown` rather than as missing. The verdict
does not change; the report tells the reader who could supply the fact. Not yet applied.
Resolved in Release 1, 12 December 2026, as proposed. A group entry declared only by disclosure markers is evaluated, so a status declared `unknown` is reported as unknown, not as a missing entry. When the document's author and the subject's supplier are both named and differ, every unknown fact in the report names the supplier as the party who can state it. The Luna T7 record's twelve G1 failures now read this way. Publication 2, 6.6 and position 50.

**R2-35 — A value for the PCI PTS HSM approval.**
From: the HSM and financial services documents (December reviews). `productCertificationScheme` has the
values `common-criteria`, `eucc`, `national-scheme` and `none`. The PCI PTS HSM approval is a security
approval that a payment HSM buyer needs to see, and a derived profile may not widen an inherited vocabulary
(Publication 2, position 31). Left: whether the vocabulary gains a value for it.
Proposed. Add `pci-pts-hsm` to the vocabulary in the next release. Until then, a record states `none` for
the scheme and gives the approval in `productCertificationRef`. A medical-device approval, such as an FDA
clearance or a CE marking under the Medical Devices Regulation, is not a security certification and does not
belong in this attribute; the device is identified instead (R2-39).

**R2-36 — A blocker that lies with the other party.**
From: the telecom document (10.1, the N32-c interface). The `blockedBy` vocabulary names the provider, the
product, hardware, a standard or a certification. A post-quantum key exchange on an interconnect can also be
held back because the peer at the other end does not support it. Left: whether `blockedBy` gains a value for
the counterparty.
Proposed. Add `counterparty`. Do not add a value for the operator's own configuration, which is deployment
state recorded on a deployment record, not something that blocks the product.

**R2-37 — Values for the boundary rule.**
From: the telecom document (8.2) and Publication 3, 13.2. The telecom draft now uses the shared name
`boundary`, with the values `intra-operator` and `inter-operator`. The hop through an IPX provider in 10.1
fits neither value well. Left: the value set.
Proposed. `intra-plmn`, `inter-plmn`, `plmn-to-intermediary` and `plmn-to-npn`, applied in the telecom
draft on 12 December 2026.

**R2-38 — A tenant interface and the service interface it realises.**
From: the SaaS document (8.6). Publication 2, C.1 defines `correspondsTo` only for a deployment interface
that realises a product interface. A tenant record realises interfaces of a service record. The SaaS document
also needs the value `stores-no-customer-data`, which Annex C does not list, and a reading of `keyCustody`
on a tenant record. Left: all three.
Proposed. Extend `correspondsTo` to name an interface of a cited service record. Add
`stores-no-customer-data` to the custody vocabulary. On a tenant record, `keyCustody` states the custody
model in effect for that tenant; a note to C.1 says so. Capability facts follow the join only as product
facts follow a deployment join in Release 1.

**R2-39 — The device identifier of a medical device.**
From: the healthcare document (7). A medical device carries a Unique Device Identifier, whose device part
(UDI-DI) is assigned by the manufacturer through an issuing agency and identifies a model and version.
Baseline P3 accepts a package URL or a manufacturer part number with the manufacturer's name (position 49).
Left: whether P3 also accepts a UDI-DI.
Proposed. Accept a UDI-DI together with the manufacturer's name, on the same reasoning as position 49. A
derived profile cannot add this alternative itself, so it is a change to the baseline.

**R2-40 — The archive period for long-term validation.**
From: the PKI document (3 and 6). `credentialLifetime` does not say how long a signature or a timestamp
must stay verifiable. Left: where that period is recorded.
Proposed. In the data register, as a confidentiality or retention band in the same way as position 26, not
as a CBOM attribute. The period is a property of the signed data, not of the interface that signs it.

**R2-41 — A deployment record for one software configuration of a fleet.**
From: the automotive document (7). A manufacturer can record one deployment for all vehicles on one software
configuration, identified by its RXSWIN. That changes the unit of a deployment record and is close to the
reserved subject type `estate-subset` (Publication 2, C.2). Left: whether to allow it now.
Proposed. Allow it now, as a deployment record whose description names the configuration. Revisit when
`estate-subset` is defined; the automotive records then move to it.

**R2-42 — Two sequential key exchanges on one interface.**
From: the defence document (4). A CNSA 2.0 IPsec tunnel runs an ECDH exchange in IKE_SA_INIT and then one
ML-KEM-1024 exchange in IKE_INTERMEDIATE (RFC 9370, RFC 9242). `keyExchange` holds one value per interface,
and the two exchanges are not one hybrid group. Left: how a record names them.
Proposed. Name the combination as one value, in the order the exchanges run, the way hybrid TLS groups are
named, for example `ECDH-P384+ML-KEM-1024`. The classification set treats such a name as one hybrid and adds
the convention to its naming rules at its next version.
Tested on 30 December 2026 on the strongSwan 6.2.0 lab example, in seven configurations. The form works in every record.
Three points came up.
1. The spelling has to be fixed. The classification set recognises `X25519+ML-KEM-768` only because names are compared
   without punctuation, so it equals the TLS group `X25519MLKEM768`. It does not recognise `ECDH-P384+ML-KEM-1024`.
   Proposed: name the first method as TLS names the curve, `secp384r1+ML-KEM-1024`, and add the common pairs to the set.
2. The second exchange can be optional. One strongSwan proposal, `x25519-ke1_mlkem768-ke1_none`, permits two results.
   Proposed: list both, `X25519+ML-KEM-768` and `X25519`.
3. A product that supports RFC 9370 can combine any of its methods. Naming every combination is not practical. Left
   open: whether `keyExchangeSupported` lists the common pairs, as the example does, or the methods for each round.

**R2-43 — Whether an interface can use AES.**
From: the financial services document (6.2 and 6.3). Release 1 has `Supported` forms for key exchange,
authentication, protocol versions, key wrapping, key types and key store formats, but not for encryption. The
move of payment estates from Triple DES to AES is a decision input, because it also forces key transport off
RSA-2048 under the PCI PIN key-strength rule. Left: whether the baseline gains `encryptionSupported`.
Proposed. Add `encryptionSupported`, the capability counterpart of `encryption`, at the same level as the
other `Supported` attributes.

**R2-44 — An interface whose type is unknown, at the entry depth.**
From: issue #108 and issue #139. A source-code scanner can find a TLS endpoint without knowing whether it
serves users, administrators or another system. Settled: the validator reports such an interface and does
not leave it out (Publication 2, T2; #139). Left: whether an unknown type may satisfy the entry profile.
Proposed. No. The interface counts for P1. I7 stays a MUST that `unknown` does not satisfy, because the
reader needs the type to know which rules apply.

**R2-45 — Where the security strength of an algorithm is kept.**
From: issue #141. Settled: a CycloneDX CBOM names an algorithm as the CycloneDX Cryptography Registry does,
where an entry exists (Q20). The registry does not state classical security strength or quantum
vulnerability. The example classification set does, under its own list of spellings. Left: where these
assessments are kept, and how they refer to an algorithm.
Proposed. Not in the CBOM and not among the registry's names. A name is stable, and an assessment can change
after a CBOM has been issued. The CBOM records the algorithm, its parameters and the curve. The assessments
stay in a separate, versioned file that refers to the registry's families, parameters and curves and states
the source and date of each value. An evaluation states which version it used. The chair has asked CycloneDX
whether it would publish such a file next to the registry (CycloneDX/specification#1291). Policy content,
such as transition dates and accepted strengths, stays in policies.

**R2-46 — Whether a CBOM states how its facts were collected.**
From: the chair's question on what scanners can do at each stage, 16 December 2026. Settled: what each
method can and cannot see is described as guidance (Publication 1, 4.4), and a rule is not lowered because
scanners cannot meet it. A CBOM should record the tool, its version, its inputs and the stage (Publication 3,
15.4). Left: whether it also records the method, such as a source code scan or a network scan, and where.
Without the method, a reader cannot tell whether a fact is `unknown` because the method cannot see it or
because nobody looked. CycloneDX 2.0 has a list of analysis techniques, but the pinned schema allows it only
in the evidence of a component, a licence, a copyright or a vulnerability. An interface is recorded as a
service, which has no such field.
Proposed. Add the method to the provenance in Publication 3, 15.4, as a SHOULD, and raise it to a MUST later
with a grace period. Use the CycloneDX technique names where one fits. State the method for each source of
facts, not once for the document, because one CBOM can combine a scan with the producer's own statements. Do
not add a fifth disclosure state for "the tool cannot see this". The mapping still has to fix where the
method is written; the citation that already names the source of a value is the first candidate.

**R2-47 — A record of open-source software that its supplier did not write.**
From: the chair's question on open source and commercial code, 16 December 2026, and the libIEC61850,
lib60870 and Open5GS records, which the working group wrote from public source. Settled: the same rules apply
to open-source and commercial software. An author who is not the supplier declares a fact `unknown`, the rule
fails, and the report names the supplier as the party who can state it (R2-34; Publication 2, 6.6). Left:
three cases that this does not cover.
1. An open-source project may have no supplier who will answer, so the report names nobody who can act.
2. `withheld` means that the producer knows a fact and chooses not to publish it. Nothing says whether an
   author who is not the supplier may use it.
3. A record of an upstream project can be mistaken for a record of a product that embeds it. A distribution
   or a vendor can change the version, the build options and the defaults.
Proposed. Add no separate profile and no open-source marker, because most commercial products contain
open-source components and the licence does not say who can answer. For case 1, the party that ships the
product states the facts about the components in it, including the open-source ones. For case 2, an author who
is not the supplier uses `unknown` and never `withheld`. For case 3, the record identifies the exact release
or build that it describes, and a product that embeds the component has its own record.

**R2-48 — Whether a policy can tell permitting, preferring and enforcing a target apart.**
From: the chair's question on evaluating interfaces that offer quantum-safe and classical options, 20 December
2026. Settled: the readiness-gap method places each interface and purpose in one class, and the policy names the
target for each purpose (Publication 2, 10.4). Decision 0028 deferred `classicalFallback` until the examples
record the fact. Left: four cases that the method does not cover.
1. An interface that permits both the target and a classical value, and whose observed sessions all met the
   target, is classed `target-met`. A policy that requires exclusive use should fail it.
2. A policy cannot say that a requirement changes on a date, for example from "prefer" to "exclusively use". An
   interface that cannot refuse a classical-only peer meets the first requirement and, by design, fails the
   second.
3. Where the protocol does not authenticate the negotiation, an active attacker can force a classical value
   today. Such an interface needs enforcement earlier than one that uses TLS 1.3 or IKEv2, where the handshake
   transcript is authenticated.
4. No attribute states which of the permitted values an endpoint prefers, so a policy that asks for "prefer" has no
   fact to check. The measurements of issue #190 show the effect. One nginx server permits X25519MLKEM768 and
   prefers it. Another permits it and prefers X25519. Both are classed `enabled-not-negotiated`. Up to version 0.6
   the policy explains that class with "The limit is the other endpoint or a fallback path", which is wrong for the
   second server: it chose X25519 although the client offered both groups, and its operator can change that.
Proposed. Add `classicalFallback` (`can-refuse`, `cannot-refuse`, `unknown`) to pqc-migration at MAY. This meets
the revival trigger in decision 0028, because a policy method now needs the fact. Give each purpose in the policy
format a `requirement` (`permit`, `prefer`, `enforce`, `exclusive`) with an `effectiveFrom` date. Add two
readiness-gap classes: `permitted-not-enforced`, and `not-enforceable` for an interface whose `classicalFallback`
is `cannot-refuse`. Do not add a separate result vocabulary.
For case 4, proposed on 28 December 2026:
1. Add `keyExchangePreferred` to Deployment Disclosure at MAY. It names the permitted group that the endpoint
   chooses first when the peer offers every permitted group and, in TLS 1.3, sends a key share for each. It takes
   more than one value where the endpoint treats groups as equal, and the literal `peer-decides` where the order of
   the peer decides, as the order of the client does in SSH (RFC 4253, 7.1).
2. Add the readiness-gap class `permitted-not-preferred`, for an interface that permits the target and prefers
   another value. The operator acts, by configuration. An interface that does not state its preference keeps the
   class it has today.
3. Correct the explanation of `enabled-not-negotiated`, so that it no longer says that the limit is always the other
   endpoint or a fallback path. This does not wait for the attribute (policy 0.7, #208).
The order of the values in `keyExchange` should not carry this meaning. The existing records were not written with
an order in mind, and a list cannot show that two groups are equal. The attribute does not replace R2-55: a
preference is read from the configuration, and only an observation that states what the peer offered shows whether
the endpoint follows it.
The condition on key shares comes from the review of #207. A TLS 1.3 client lists the groups that it supports and
sends a key share for some of them. Where the client lists both groups and sends a share for X25519 only, servers
that put the hybrid group first behave differently. nginx with `X25519MLKEM768:X25519` takes X25519. nginx with
`X25519MLKEM768/X25519`, Go 1.27.5 and rustls 0.23.49 ask for a hybrid share with a HelloRetryRequest. An observed
X25519 is therefore no proof of a preference. An observation has to state the groups that the client listed, the
key shares of the first ClientHello in their order, and any HelloRetryRequest. Left open: whether a record also
states that an endpoint asks for a retry to reach its preferred group.
Test the attribute on the three nginx configurations of issue #190 before it enters a
publication. Do not add the same for signatures or ciphers until an example needs it.
Tested on paper, 28 December 2026, on seven lab configurations. The definition gives one clear answer for each:

| Server | `keyExchangePreferred` |
|---|---|
| nginx `default` | `X25519MLKEM768` |
| nginx `hybrid-not-preferred` | `x25519` |
| nginx `hybrid-off` | `x25519` and `secp256r1`, which the configuration puts on the same level |
| OpenSSH 10.7p1, all four configurations | `peer-decides` |

The OpenSSH example (#218) measures the last value. Two of its servers permit the hybrid method and X25519, and list
them in opposite orders. The OpenSSH 10.7 client negotiated the hybrid method with both. When it listed X25519 first,
it negotiated X25519 with both.
The class `permitted-not-preferred` must not be given to an interface that states `peer-decides`. Its operator can
permit or refuse a method, but cannot prefer one.
SSH applies the same rule to signatures and ciphers. Left open: whether `peer-decides` is stated once for the
interface, or for each of the three.
Tested again on 30 December 2026 on the strongSwan 6.2.0 lab example. In IKEv2 the gateway that answers chooses, and
strongSwan by default follows its own order. Two gateways permit the same methods in opposite orders. They negotiated
X25519 with ML-KEM-768 when one of them started the connection, and P-256 when the other did. The definition fits:
`keyExchangePreferred` is `X25519+ML-KEM-768` for one gateway and `secp256r1` for the other. But a preference takes
effect only where the endpoint answers. Proposed: say so in the definition, and let an observation state which end
started the connection. No attribute states that today.

**R2-49 — Resolved profiles for tools, and a closed top level in the rules-file schema.**
From: an external suggestion on a formal schema and "compiled" output for the rules files, 20 December 2026.
Settled: `profile.schema.json` is published (decision 0017), a rule id is local to its profile and cited as
`profileTag#ruleId` (decision 0011), and `requiredWhen` is the conditional form, closed in the schema. Left: a
tool that reads a profile has to reimplement `extends` and `overrides`, and the schema accepts any top-level key,
so a mistyped vocabulary name passes. The draft CBOM checker page loads Pyodide partly for this reason.
Proposed.
1. `tools/build_resolved_profiles.py` writes `docs/methodology/resolved/<profileTag>.resolved.json` for each
   published profile, using `validate_cbom.load_profile`. A resolved file holds every rule in effect with its
   qualified id and the profile that introduced it, one `vocabularies` object with the vocabularies its rules
   reference, and the SHA-256 digest of every source file. It states that the source rules files are the
   authority. It is published with a closed `resolved-profile.schema.json`.
2. A test fails if a committed resolved file differs from a fresh build (as decision 0018 does for the
   demonstration). If `validate_cbom.py` learns to accept a resolved file, a second test checks that every
   example gives the same report against the resolved file as against its source.
3. `profile.schema.json` sets `additionalProperties: false` at the top level, with `patternProperties` for
   `$comment` keys and keys ending in `Vocabulary`. No profile is renamed.
4. Moving the source vocabularies into one block waits for the next change of the rules-file format version.
A decision record (0029) states that resolved profiles are generated and never edited by hand. Resolved files
remove the need to reimplement inheritance, not evaluation.

**R2-50 — Structured fields in the validator's JSON report.**
From: an external suggestion on machine-readable output, 20 December 2026. Settled: `validate_cbom.py --json`
reports each rule by qualified id, attribute, disclosure state and a detail string, and the detail names the
supplier when the author cannot state a fact (R2-34). Left: a tool has to parse the detail string to find where
the failure is, who can act and which values are allowed.
Proposed. Add three fields to each row: the interface's `bom-ref` with the property name, which identify the
place in both the 1.x and the 2.0 carrier (a JSON path does not survive conversion); `canAct`, with the values
`supplier`, `producer` and `operator`; and `allowed`, with the vocabulary's values where the rule has an
`enumRef`. Keep `--json`. A converter to SARIF can live in `tools/` if someone needs one. SARIF is designed for
findings in source files, and a CBOM finding has no line.

**R2-51 — A schema and a version for the answers file.**
From: an external suggestion on scanner enrichment, 20 December 2026. Settled: `scanner-to-profile.md` describes
the answers file, and the Entry profile is the first step for anyone starting from a scanner's output. Left: a
third party has to read the script to produce an answers file, and the file carries no format version.
Proposed. Publish `answers.schema.json` and give the file a format identifier and version, as the policy, claim
and classification formats have. Keep the name "answers file". "Overlay" already means a derived CBOM (DR-12),
and decision 0021 gives each word one meaning. Once the format is versioned, the chair asks the cdxgen and CBOMkit
maintainers whether they would accept it natively.

**R2-52 — Scanner fixtures checked against their own schema, and refreshed by a written procedure.**
From: an external suggestion on CycloneDX 1.6 and 1.7, 20 December 2026. Settled: 1.6 and 1.7 are read as legacy
carriers, `cdx17_to_20.py` states every field it drops, and CI runs trimmed CBOMkit (1.6) and cdxgen (1.7) output.
Left: a 1.x document is never validated against a 1.x schema, so a scanner fault cannot be told apart from a
converter fault, and nothing says how the fixtures are kept current.
Proposed. Validate each scanner fixture against its own CycloneDX schema before conversion, using the
`cyclonedx-python-lib` the tests already install. Write down how a fixture is refreshed when a scanner releases a
new version. Add a pqcscan fixture if its licence allows a trimmed copy. Do not pull live scanner output in CI,
because the result would depend on the network and on other projects' releases.

**R2-53 — A reference from the implementing library to the PQC Capabilities Matrix.**
From: an external suggestion, 20 December 2026. Settled: the related-work page notes that the PQC Capabilities
Matrix overlaps with the methodology. Left: whether a CBOM can point from `implementingLibrary` to the matching
PQCCM entry, so that an operator can compare a supplier's statement with a second source. PQCCM records what
products are reported to support, so it is a second source, not an independent verification.
Proposed. Wait until PQCCM entries have stable identifiers that a CBOM can cite. Then add the reference as an
external reference on the library component, at MAY.

**R2-54 — Whether the procurement profile asks for a signed CBOM.**
From: an external suggestion on signed CBOMs and attestation, 20 December 2026. Settled: a conformance claim pins
every CBOM it covers by SHA-256 digest (decision 0015), and R2-46 proposes recording how the facts were
collected. Left: whether a buyer can ask that the CBOM itself be signed.
Proposed. Signing belongs to the carrier (CycloneDX signatures) or to the supply-chain layer (for example
Sigstore or in-toto), not to a profile of disclosed facts. The question for the working group is only whether
the procurement profile asks for a signature at SHOULD, using the carrier's mechanism. No attestation profile is
added.

**R2-55 — What an active probe establishes about key exchange.**
From: issue #170, 21 December 2026. Settled: an observed record states what was seen during the observation
window (Publication 2, 5.6), and Deployment Disclosure I2 asks how each value was obtained, with `active-probe`
as one of the values. A note that the observed key exchange is the server's choice among the groups the probe
offered is proposed for I2 and for 5.6, and does not wait for this question. Left: a probe that offers each group
on its own learns which groups the endpoint accepts, and an observed interface has no agreed way to state that.
Without it, a reader cannot tell an endpoint that refuses X25519MLKEM768 from one that accepts it but prefers
X25519. In Publication 2, 10.4, those two cases lead to different action.
Proposed. Allow an observed interface to state the groups the endpoint accepted, for example as
`keyExchangeSupported` with its own observation method value. A group that was not offered, or whose handshake
failed or timed out, is `unknown`, not absent. Where no configured record is supplied, 10.4 could then use the
value as evidence of what the deployment permits. Decide this together with R2-48,
whose case 4 is about the preference of the endpoint, with R2-46, which asks whether a CBOM records the
collection method, and with CycloneDX/specification#1297, which proposes a field for the groups a ClientHello
offered.

**R2-56 — Purposes that do not arise, or need no migration, in the readiness-gap policy.**
From: the PostgreSQL 18.7 lab example, 24 December 2026. Settled: the policy places each interface and purpose in one
class, and `not-applicable` means that no algorithm is applied for that purpose at that interface (Publication 2,
10.4). Left: two results of the example policy that would mislead a reader.
1. A storage interface has no key exchange and no peer to authenticate, so the baseline does not ask for those
   values. The policy reads the missing values as `not-capable`, which tells the reader that the supplier has to
   act. The published result for sso-prod says this about `sto-realm-keys`.
2. SCRAM-SHA-256 authenticates with a password and HMAC, so it has no public-key algorithm to replace. The
   classification set does not contain it, and the policy's target names only the ML-DSA and SLH-DSA family. The policy
   therefore reports `capable-not-enabled`, as though the operator could switch on a post-quantum option.
Proposed. Report `not-applicable` for key establishment and entity authentication on a storage interface. Add
SCRAM-SHA-256 to the classification set as not quantum-vulnerable, and decide whether a symmetric method meets the
target or needs a class of its own. Correct the published result in the same change.
Applied in readiness-gap 0.9, on 30 December 2026 (decision 0030). The policy now reads the two new values of
`capabilityStatus`. A storage interface is `not-applicable` for key establishment and entity authentication, and the
published result is corrected. Password login with SCRAM-SHA-256 meets the target, because the product record states
`no-change-needed`. Still to decide: whether the classification set should list SCRAM-SHA-256. Without a product record,
the policy still reports `unknown` for it.

**R2-57 — Whether a CBOM states how strong each finding is.**
From: discussion #134, 13 to 24 December 2026. Settled: a CBOM should record the tool, its version, its inputs and
the stage (Publication 3, 15.4), and R2-46 proposes adding the method that collected the facts. Left: the method
does not say what a single finding establishes. An algorithm name in the source of a dependency does not show that
the product uses the algorithm. A default that a scanner filled in can read as a value that it found. A scan of
source code that says nothing about execution can be misread as evidence that nothing ran.
Proposed. Define three separate dimensions for a finding at the profile level first, with the vocabularies from
the discussion as the starting point.
1. Kind: `reference`, `implementation`, `configuration` or `invocation`.
2. Resolution of the algorithm or parameter set: `resolved`, `candidates`, `assumed` (a default that the tool
   filled in) or `unknown`.
3. Runtime observation: `observed`, `not-observed` or `not-assessed`.
Choose the final words so that they cannot be confused with the disclosure state `unknown` or the lifecycle stage
`observed`. Test the definitions on the six example CBOMs from the discussion, which were checked against what
each program ran.
Before choosing where to write the values, compare them with CycloneDX 2.0. Its maintainers say that behaviors can
state that an application performs an operation, and that a field for the analysis technique is planned
(CycloneDX/specification discussion 1312). Use the CycloneDX field wherever one exists. For the rest, an
annotation on the occurrence is possible, but its text is free, so the profile would also have to fix how the
values are written.
The discussion went further on 27 and 28 December 2026. The proposal takes in five points:
1. The three dimensions apply to every finding, not only to findings from a dependency. Defaults that a tool
   filled in were also found in programs' own code.
2. The resolution is stated on the occurrence, not on the algorithm entry. In one CBOM, a single ML-KEM-768 entry
   has 195 occurrences. In 80 of them the name is a literal or a constant. In 22 it is the fallback of an
   environment variable, and in 11 of those 22 the program ran ML-KEM-1024.
3. The runtime observation belongs with the method of each source of facts (R2-46). A tool that only reads code
   states `not-assessed` once for that source. A finding carries its own value only where it differs. The lifecycle
   stage cannot replace it, because it says when the document was made and not what was looked at.
4. The kind is stated on the occurrence too. When the code of the example above is scanned together with its key and
   certificate files, the ML-KEM-768 entry has 197 occurrences: the 195 calls, one public key file and one
   certificate. One kind for the whole entry would be wrong for some of them.
5. A fifth kind, `material`, says that a key or a certificate is present. A `reference` is only a name in a text.
   Neither shows that anything ran. Where the key or the certificate has an entry of its own, the occurrence is
   recorded there, and that entry is linked to the algorithm. The file is then not counted a second time among the
   occurrences of the algorithm.
Still to decide: whether `material` is the right word, and at which level a profile asks for each dimension. One
suggestion is to require them for dependency findings first and to recommend them elsewhere.
Decide this together with R2-46.

**R2-58 — Whether a product record can cite the CBOM of a library that is linked into it.**
From: discussion #96 and the draft example in #209, 28 December 2026. Settled: a deployment, service or system record
cites the records it builds on by BOM-Link and SHA-256 (Publication 2, position 3 and 12.4). A product record names
its libraries by package URL in `implementingLibrary` (I9) and in the companion SBOM (R1). Left: Release 1 does not
say whether a product record may cite the CBOM of a library that was linked into it. A package URL names a release. It
does not say which object file went into the executable, or which description of that object the producer relied on.
In the example two products link the same Keccak object, and a reader needs both facts to tell which product
records are affected when the object is replaced.
The validator does not check such a citation. The product record of ExampleGate 4.3.0 was tested with an added
reference of the kind `cited-document`. It conforms to the baseline with the right hash and with a wrong one, and
the report gives no warning.
Proposed.
1. Allow a product record to cite the CBOM of a component that is built into it, at MAY, in the same form as the
   other records: a `bom` reference with the context `cited-document`, a BOM-Link and a SHA-256 hash.
2. State the relationship in `dependencies` too, from the product to the component. The citation says which
   document describes the component, and the dependency says that the product contains it.
3. No value is inherited through the citation. The product record keeps stating the facts of its own interfaces.
4. Where a record of any subject type cites a document and the evaluator has it, check the serial number, the
   version and the hash. Report a mismatch as a warning where no rule of the profile requires the citation.
5. Cite only what the product contains when the record is written. A library that is staged for the next build
   belongs in the record of the next build.
Still to decide:
- whether the same applies to a library that the platform supplies at run time. It is not part of the product, so
  the deployment record may be the better place;
- when a rebuilt product needs a new serial number, and when a new version of the same document is enough. If two
  builds share a serial number, a reader can take the later version for a correction of the earlier one, although
  both executables are in use;
- whether build provenance and test reports, which 12.4 names for future assurance profiles, are cited from the
  same record.

**R2-59 — Algorithm names that the classification set does not know.**
From: the OpenSSH 10.7p1 lab example, 28 December 2026. Settled: a policy takes its algorithm facts from a shared
classification set (Publication 2, position 44), and a name that does not bind its parameter gets no strength
(R2-32). Left: what a policy says about a name that is not in the set. The readiness-gap and edge-posture methods
counted it as a name that misses the target, and did not say so. All four OpenSSH servers of the example were
therefore reported as `capable-not-enabled`, although three of them had negotiated the ML-KEM hybrid. The set
had no SSH names.
Proposed, and applied in classification set 0.5, readiness-gap 0.8 and edge-posture 0.7.
1. A finding lists the names that the set does not know, in `unclassified`.
2. The method places the finding for each way in which the unknown names could be classified. If the class is always the
   same, it is reported. If not, the class is `unknown` (`limit-unknown` in edge posture), and `possibleClasses` lists
   the alternatives. This is the rule of R2-32 for names without a strength.
3. The set gains the SSH names that OpenSSH 10.7 lists for key exchange, signatures and ciphers. Methods that use SHA-1
   are left out.
The published results for the example organisation do not change, apart from the policy versions and digests.
Still to decide:
- whether `sntrup761x25519-sha512`, the hybrid that older OpenSSH versions use, meets a post-quantum target. It is not
  quantum-vulnerable, but it is not a NIST standard. The set gives it a family of its own, so each policy can decide;
- what class an interface gets when its configuration permits both the target and a classical value and nothing was
  observed. The method reports `capable-not-enabled` today, which says that the deployment does not permit the
  target. This is wrong for the login with user keys in the OpenSSH example. Decide it together with case 1 of R2-48.
  The OpenBao example has a second case, the port between cluster nodes. It prefers the hybrid group and was not in the
  observed record. It gets the same class as a server on which the hybrid groups are switched off.

**R2-60 — A purpose that does not arise at an interface.**
From: the review of the example CBOMs, 30 December 2026. Settled: rule G1 asks for a status for all seven purposes on
every interface, so that a supplier cannot leave a subject out (Publication 2, 6.6). In a policy result,
`not-applicable` means that no algorithm is applied for that purpose at that interface (Publication 2, 10.4). Left:
the CBOM itself has no value for this. The examples therefore write `not-planned`, blocked by `product`, both for a
purpose that the supplier has decided not to migrate and for a purpose that does not arise. For example, the
interface that stores nginx's server key states that key establishment is not planned. A buyer reads this as a
refusal. Across the conforming example records, 260 entries have this value.
Proposed, and applied on 30 December 2026 (decision 0030). `capabilityStatus` has two more values. `not-applicable` means
that the purpose does not arise at the interface. `no-change-needed` means that only symmetric or hash-based algorithms,
passwords or physical protection serve it. Neither needs a blocker. Every purpose still has an entry. An interface that
could protect its traffic and does not, such as plain HTTP, keeps `not-planned`. The validator rejects `not-applicable`
if the interface names an algorithm for that purpose. All example records were checked again and corrected.

**R2-61 — Implementation facts of a product that is its own implementation.**
From: the same review. Settled: a fact about the implementation is stated once, on the library that provides the
interface, and the interface inherits it (decision 0022, K9). Left: where the product implements the cryptography
itself, as OpenSSH does, the provider is the subject of the record and not a library component. The validator
inherits from components only, so the record repeats the facts on every interface.
Proposed. Let an interface inherit the same facts from the subject when the subject provides it. The producer then
does not have to list the product as a library of itself. Not yet applied.

**R2-62 — Keys that a product holds for others.**
From: the OpenBao 2.7.4 lab example, 30 December 2026. Settled: a management interface with `managesKeys: yes` states the
key types that it can make (I3), the key types that it holds (I4) and the life-cycle operations that it offers (I2).
Left: three gaps for a product whose purpose is to hold keys, such as a key manager or an HSM.
1. No example policy reads these attributes. The readiness-gap policy looks at the key exchange and the authentication
   of each interface. OpenBao's connection is post-quantum by default, while its PKI engine makes an RSA-2048 CA unless
   it is told otherwise. The policy result does not mention the CA.
2. No attribute states the default. A product record can say that ML-DSA is supported. It cannot say that an
   application which names no type gets RSA. In the example, an ML-DSA CA issued certificates for RSA keys, because the
   default of the role is separate.
3. `keyOperations` covers the life of a key. It has no value for using a key for a caller: encrypt, decrypt, sign,
   verify, encapsulate, decapsulate. OpenBao's Transit engine can sign with ML-DSA but has no ML-KEM type. A reader
   has to work this out from the list of key types.
Proposed.
1. Add a purpose `managed-keys` to the readiness-gap method. It compares `keyTypesSupported` in the product record with
   `keyTypes` in the deployment record. It applies only where `managesKeys` is `yes`.
2. Add `keyTypeDefault` to pqc-migration-extended at MAY.
3. Add an attribute for the operations that the product performs for callers, separate from `keyOperations`.
Still to decide: whether the target of `managed-keys` depends on what a key is for. A symmetric AES-256 key is not a
gap, and a signing key and an encryption key have different targets. Test the proposal on the payment HSM and the Luna
records before it enters a publication. Not yet applied.
