# Which test results still count after a relink?

Working draft for [Discussion #96](https://github.com/pkic/cbom/discussions/96), 28 December 2026.
All records, artefacts and results are synthetic. No software was built or tested for this example.

Two ML-KEM-768 products use the same Keccak object file at link time. Replacing `keccak.o`
in the build directory leaves the bytes in both executables unchanged. At that point,
the same tests answer two different questions.

| Question | Client | Service | What the product records cite |
|---|---:|---:|---|
| Which checks cover the original executables? | 4/4 | 4/5 | C1 and S1 cite D1 (K1) |
| K2 staged. Which checks still cover those executables? | 4/4 | 4/5 | The same C1 and S1 still cite D1 |
| K2 staged. Which checks count towards the planned release? | 0/4 | 0/5 | No new product records yet |
| Both products relinked with K2, before fresh evidence | 0/4 | 0/5 | C2 and S2 cite D2 (K2) |

## Applicability v1

For this example count a functional result only for the exact executable digest and linked
object covered by the build and test evidence. Count key generation, encapsulation,
decapsulation and key checks separately for each product. The service also requires its
own independent rebuild receipt. No such receipt is supplied, even for S1. Zero means
no applicable evidence. It says nothing about whether a test failed.

[Build B1](evidence/build-provenance.json) identifies K1 and both original outputs.
[Report T1](evidence/test-report.json) names their digests and pins B1. Each original
record references the same two files. The example.org URLs are illustrative. Resolve
each to the local path in its reference comment. The later records inherit neither
reference. The [dated verdict](verdict.json) pins all six records, both evidence files
and this rule. A later judgement can cite the same inventories without changing them.

The TLS 1.3 interfaces illustrate a limit of scope. T1 exercises ML-KEM functions only.
It establishes no negotiated protocol or deployed behaviour. A finding seen only in
source, such as an unused alternative code path, also earns no result for a binary.

## Proposed mapping

| Artefact | K1 build | K2 build |
|---|---|---|
| Shared object | [D1](examples/cbom-keccak-d1.cdx.json) | [D2](examples/cbom-keccak-d2.cdx.json) |
| Client product | [C1](examples/cbom-client-c1.cdx.json) | [C2](examples/cbom-client-c2.cdx.json) |
| Service executable, also a product | [S1](examples/cbom-service-s1.cdx.json) | [S2](examples/cbom-service-s2.cdx.json) |

Each of the six compiled artefacts keeps its own immutable CBOM serial number at
version 1. C1 and S1 still describe the original builds after C2 and S2 appear.

Each executable declares `dependsOn: ["keccak.o"]` using a local `bom-ref`.
The local file component carries the object hash. Its `externalReferences` entry
selects `#keccak.o` in D1 or D2 by BOM-Link and pins that CBOM's SHA-256.
The document-level citation pins the same CBOM without the fragment.

**Question for the working group.** Should a product be able to use `cited-document`
to pin the CBOM of a library linked into it? Release 1 defines that rule for deployment,
service and system records. Its use on a product here is a proposed extension.

The `attestation` mapping for `build-provenance` is illustrative. The functional
`test-report` does not claim the prospective `protocol-testing` context. The evidence
and verdict use example JSON, outside the CBOM and the profile conformance format.
See [Publication 2](../../publications/src/publication-2-profiles-and-conformance.md),
sections 12.2 to 12.4 and Position 18.

## Reproduce

From the repository root with the [test dependencies](../../tests/README.md) installed,

```sh
d=drafts/shared-keccak-relink
python3 "$d/build.py" --check
python3 tests/check-cyclonedx.py "$d"/examples/*.cdx.json
```

Expect nine generated files to match and six valid documents with zero skips. Omit
`--check` to regenerate. The synthetic byte strings are in `artifact()` in
[build.py](build.py). All file hashes include the final LF.

The four executable records target Interface Enumeration. The two object files expose
no interface and fail its P1 if evaluated as standalone products. These partial
inventories do not target Interface Disclosure. Neither a schema check nor an
enumeration pass validates the proposed citation or decides whether tests count.
