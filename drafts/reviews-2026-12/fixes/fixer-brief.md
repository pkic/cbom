# Brief for the fact-fixing pass, 12 December 2026

You correct the facts in one application-domain document of the PKI Consortium CBOM Profiles Working Group, using the document's technical review report. You do not make methodology decisions and you do not do the English editing pass.

## What to fix

1. Every finding marked **error** in the technical report.
2. Every finding marked **major** or **minor** that is a factual inaccuracy: a wrong or out-of-date date, version, status, standard, regulation, product fact, or a wrong statement about what Release 1 (Publications 1 to 3) says.
3. Citations of question-register items (R2-nn) that Release 1 has ratified: replace them with the Publication 2 position and the rule identifiers. The mapping is: R2-30 = position 46 (`change-core#I19` `updateVerificationAlgorithm`, MUST; `change-core#I20` `verifierReplaceable`, SHOULD); R2-31 = position 47 (`interface-disclosure#I15` `integrityProtection`, MAY); R2-32 = position 48; R2-33 = position 49; R2-34 = position 50.
4. Statements that a protocol name will be "checked against the CycloneDX cryptography registry". Release 1 names protocols from the working group's list in Publication 2, Annex C.2. A protocol not on the list is recorded as `other` with a pointer to its specification, and can be proposed for the list. The registry covers algorithms and curves only.

Use the report's proposed change where it is right. Where the report asks to confirm a fact, confirm it against a primary source with web search before applying it. If you cannot confirm it, do not apply it; record it as "not confirmed".

## Facts already settled (apply these as stated)

- **US Department of War PQC Strategy** (dated 1 April 2026, released June 2026): no later than 31 December 2030, all DoW systems must support post-quantum cryptography or be phased out; no later than 31 December 2031, all DoW systems must use it, unless otherwise noted. National security systems must support CNSA 2.0. There is no "high-impact systems by 2030" target in the strategy; the high-value split comes from the June 2026 executive order for civilian agencies.
- **CNSA 2.0 FAQ version**: unresolved. Cite "the CNSA 2.0 FAQ" without a version number. Do not write "version 2.2" or "version 2.1".
- **Root term limits**: Chrome (Root Program Policy, version 1.8) removes a root 15 years after its key material was generated. Mozilla removes the websites trust bit at 15 years and sets a distrust-for-S/MIME date at 18 years.
- **UN R156 in the EU**: new whole-vehicle type approvals from 7 July 2024; new complete vehicles from 7 July 2026; new completed (multi-stage) vehicles from 7 July 2029. (R155: new types from 6 July 2022, all new vehicles from 7 July 2024.) Other contracting parties set their own dates.
- **`keysStoredIn`** accepts the literals `none`, `out-of-band` and `product-managed` (PQC Migration Extended I8). Publication 2's Annex C is being corrected to say so.
- **RFC 9964** (ML-DSA for JOSE and COSE) was published in May 2026.

## Do not decide these (methodology decisions pending with the author)

Where a finding depends on one of these, do not invent a solution. Write the text so that it states the gap plainly and notes that a decision is pending, and record the finding as "deferred: methodology decision".

- A literal for a protocol version that is not on the wire (OT, passive observation).
- How PCI PTS HSM approval is recorded, given that `productCertificationScheme` has no PCI value and a derived profile cannot add one (HSM, financial services).
- Multiple lifetimes per interface for `credentialLifetime` (identity, PKI).
- New attributes for MAC algorithms or PIN block formats (financial services).
- Withholding facts on a classified interface (defence).
- Expressing sequential hybrid key exchange such as ECDH then ML-KEM in IKEv2 (defence).
- IEC 62443 security levels per zone and conduit in the draft `ot-system` profile (OT).

A finding that corrects a proposed profile in the document itself (for example, the wrong base profile for a proposal) is not a pending methodology decision: fix it as the report proposes, unless the fix would change Release 1.

## Do not do

- Do not do the English editing pass, apart from writing any new or changed text in clear, full sentences: the actor visible, terms explained, no telegraphic fragments, British spelling.
- Do not add new chapters or new scope. A finding that asks for missing coverage is deferred as "gap: for the next draft", unless one sentence fixes a statement that is wrong without it.
- Do not change Release 1 publications or rules files.

## Output

1. The corrected document, complete, at the output path you are given. Keep the structure, headings and all unchanged text exactly as they are.
2. A fix log at the log path you are given: for every finding in the technical report, one row with the finding number, the decision (applied, applied with change, not confirmed, deferred: methodology decision, gap: next draft, or rejected), and a short reason. List the sources you used to confirm facts.

Quote at most 15 words from any web source.
