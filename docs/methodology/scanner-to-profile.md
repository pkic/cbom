# scanner_to_profile.py: a scanner's CBOM in the profile form

A scanner finds cryptography. It cannot know what only the producer knows: what the document
describes and at which lifecycle stage, how complete the interface list is, which interfaces there
are, of what type, and what each one uses (P2 to P6, I6 to I8). `scanner_to_profile.py` (standard
library only) adds the producer's answers to the scanner's CBOM and evaluates the result with
`validate_cbom.py`. Its checks are in `tests/check-scanner-converter.py`.

```
python3 scanner_to_profile.py <scanner-cbom.json> <answers.json> <out.json> [--profile <rules.json>] [--json]
```

## What is kept

The scanner's CBOM may be CycloneDX 1.6, 1.7 or 2.0. 1.x input is converted by `cdx17_to_20.py`
first; what that conversion drops is listed in its table
([versioning-and-legacy-cboms.md](versioning-and-legacy-cboms.md#5-upgrade-in-preference-to-rejection));
the converter does not repeat it. The scanner's content is kept as `cdx17_to_20.py` converts it:
the converter only adds new elements, entries at the end of lists, and the subject's type, name and
version where the scanner gave none, and checks this before writing. There is one exception. When
the scanner's element declares its interface type unknown
(`pkic:profile:disclosure:interfaceType`) and an answer names that element as its
`scannerElement`, the answer states the type and the marker is removed from the element.
Otherwise the validator would read the element as a second interface. A note says so.

A scanner's document whose structure the converter reads has the wrong JSON type is refused:
`metadata`, `metadata.component`, an inventory's `subject`, an element's `cryptoProperties`, a
`*Properties` object in it or a 1.x `securedBy` that is not an object; `inventories`,
`components`, `services`, `dependencies`, `metadata.lifecycles`, an element's `properties` or
`relatedCryptographicAssets` that is not a list of objects; `dependsOn`, `provides` or a 1.x
`cryptoRefArray` that is not a list of strings; a dependency's or related asset's `ref`, or a 1.x
`algorithmRef`, `signatureAlgorithmRef` or `subjectPublicKeyRef`, that is not a string. That is
not schema validation: only with jsonschema is the document, as `cdx17_to_20.py` converts it,
validated against the CycloneDX 2.0 schema (see The output); a 1.x document is never validated
against a 1.x schema.

A 2.0 document that uses `refId` is refused too. The 2.0 draft has had `refId` in place of `bom-ref`
since 30 October 2026, and the tools read the draft of 23 October 2026.

## Who said what

Every value the answers add is cited in `citations[]` to `party:producer` (role `asserter`), with
the answers' time. Every value an interface takes from the scan is cited to `party:scanner`, a
system labelled with the first entry of `metadata.tools` (no label when there is none), with the
scanner's timestamp, or the answers' time when it has none (the citation says so). No other field
is read as the scanner's name. The `unknown` markers and the BOM-Link are the converter's, uncited.

## Each interface is a new element

Each answered interface is a new service with the producer's `bom-ref` and name. When the answer
names the scanner's protocol element (`scannerElement`), the new element depends on it and on the
assets the scanner related to it, and every fact the validator would read from the scanner
element is read from the new one; what the dependencies do not carry (protocol, version, groups
and signature schemes in `cipherSuites`, a library that provides it and its validation scheme,
profile properties and markers) is written on it and cited to the scan. The list comes from
`validate_cbom.py` `extract_interfaces()`. One more fact comes from the scan: the key-exchange and
signature algorithms the element's suites link to (`cipherSuites[].algorithms`) are recorded as
`keyExchangeSupported` and `authenticationSupported`. A suite that gives its groups or schemes
itself is not read for its links to that kind. A suite says what the interface can offer, so none of them is recorded as in use. Other
algorithms are the producer's links in `uses`,
cited to the producer; on a source-code scan, which seldom relates an algorithm to a protocol,
they carry most of the result. An applicable MUST or SHOULD interface fact nobody supplies is
recorded as `unknown` (`pkic:profile:disclosure:<attribute>`), and so is coverage; MAY facts stay
undeclared. Unanswered subject facts are listed on stderr and fail by name.

## What the answers may say

- **Closed keys**: an unknown key, or a `properties` attribute no shipped profile (or the given
  one) names, is refused. An attribute of a group is named as the document writes it,
  `<group>:<key>:<attribute>`, and takes one value: for example
  `"capabilityByPurpose:key-establishment:capabilityStatus": "available"`.
- **Closed vocabularies**: enumerated attributes (`interfaceType`, `coverage`, absence reasons,
  `executionEnvironment`, reference contexts and access protocols) take the profiles' values, and
  `subject.componentType` and a reference's `type` the pinned 2.0 schema's, spelt exactly as
  listed, since the validator compares exactly.
- **Agreement with the scan**: an answer about a fact the scanner supplies (the subject's type,
  name, version, supplier, an identifier of the same scheme, the stage its lifecycle phases give,
  a subject property, coverage from a composition, a reference declared absent, every interface
  fact read from the scanner element) must agree with it, ignoring case and list order. One that
  agrees adds nothing; one that differs is refused, and the message names the source (the
  scanner's element, the linked assets, or the document's lifecycle phase). `uses` may add to a
  fact read from the scanner element, never change it. A fact the scanner's element declares
  `unknown` (`pkic:profile:disclosure:<attribute>`) is no value: an answer fills it, cited to the
  producer, the marker is not carried, and the fact is the producer's, not the scan's.
- **Agreement with itself**: an absent management interface beside an answered one, or a reference
  both given and declared absent, is refused.
- **Elements**: `scannerElement` must be a protocol element and `uses` may not name one. An answer
  over a 1.x protocol of type `other` (which `cdx17_to_20.py` drops) is the producer's statement,
  cited to the producer. A new `bom-ref` may not be one the scanner's document uses or refers to,
  and the document may not use `party:producer`, `party:scanner` or `party:subject-supplier`.
- **`producer.timestamp`**: an RFC 3339 date-time that exists; `T` and `Z` may be lowercase, and
  a leap second (`:60`) is accepted.

A refusal exits 2 with a message starting `INPUT:`. On any exit 2 nothing is written: the output
goes to `<out.json>.partial` and is renamed only when complete, so an existing output file is left
untouched (it is not the result of the refused run).

## Facts from the scan

A profile judges what a document states, not who stated it, so answers can make a document conform
over an empty scan. The report lists, per interface, the facts the validator reads from what is
cited to the scan; a fact whose values the producer's links add to is `scan + producer`. The text
report gives this on the line under the verdict (`from the scan: nothing; every interface fact is
the producer's answer` when there are none); the JSON report in `converter.factsFromScan` and
`converter.noScanFacts`. The exit code stays the validator's. `validate_cbom.py` run on the file
alone does not print this; the file's citations record who stated each value.

## The output

The `serialNumber` is derived from the SHA-256 of the scanner's document, the answers and the
profile, so the same inputs give the same bytes. The output keeps the scanner's metadata and points
to its document by BOM-Link and SHA-256. With jsonschema 4.18+ (with `referencing`) the scanner's
document and the output are validated against `tests/schemas/cyclonedx-2.0`, and an invalid one is
refused. Without it they are not: the verdict reads, for example, `VERDICT : CONFORMS (schema not
checked)`, the JSON report has `"schemaChecked": false`, stderr says so, and the exit code is the
validator's.

## The answers file

Every key is optional unless marked required; `"$comment"` is accepted in the answers, the
producer, the subject and each interface.

```json
{"producer": {"name": "Example Org", "timestamp": "2026-12-12T10:00:00Z"},
 "subject": {"type": "product", "componentType": "application", "name": "Keycloak", "version": "26.4.0",
             "identifier": "pkg:...", "supplier": "Keycloak project"},
 "lifecycleStage": "implemented", "coverage": "partial", "absent": {"management-interface": "configured-out-of-band"},
 "references": [{"context": "sbom", "type": "bom", "url": "urn:cdx:<serial>/<version>", "sha256": "<hash>"}],
 "interfaces": [{"bom-ref": "svc-https", "name": "HTTPS listener", "interfaceType": "service",
                 "scannerElement": "TLS", "endpointRoles": {"server": "Keycloak", "client": "browser"},
                 "protocolVersion": "1.3", "uses": ["ECDH", "AES128-GCM"],
                 "properties": {"implementingLibrary": "pkg:..."}}]}
```

`producer` is required: who answers and when. `subject.componentType` and `subject.name` are
required when the scanner names no subject; `subject.identifier` is a package URL, a tag URI or a
CPE. Each interface needs `bom-ref`, `name` and `interfaceType`; `scannerElement` and `uses` name
scanner elements by name, or by `{"bom-ref": ...}` where a name repeats, and each must match
exactly one. Selectors are resolved before anything is added, so answer order does not matter.
Elements no answer names stay as inventory.

## Exit codes

The validator's (0 conforms, 1 does not conform, 3 profile error, 4 refused), or 2 when an input is
refused (`INPUT:`), the output is invalid (`OUTPUT:`) or cannot be written, or on an internal error
(`INTERNAL ERROR` when the scanner's document was found valid, else `ERROR ... may be malformed`).

## Limits

- A scanner element that already carries `pkic:profile:interfaceType` cannot be answered.
- `validate_cbom.py` reads a `combiner` only as key exchange, and only when an algorithm it depends
  on directly is key exchange. A combiner for encryption or a signature, or one that reaches key
  exchange only through another combiner, is not read; the report says so.
- A 1.x subject keeps the `party:document-author` that `cdx17_to_20.py` writes, named
  `document author` when the 1.x document has no `metadata.supplier`. Where a supplier is known
  (answered, or the scanner's), every `UNKN` row of the report then adds "the author (document
  author) is not the supplier, <supplier>, who can state it", even when the producer is that
  supplier. The verdicts do not change.
- A scanner lifecycle phase the validator maps to no stage (for example `decommission`) blocks a
  `lifecycleStage` answer: the answer is refused as contradicting the phase, and without one P6
  fails.
- A vocabulary value in another case (`Partial`) is refused, not corrected.
