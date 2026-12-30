# 0030. A capability status can say that nothing has to change, or that the purpose does not arise

- **Status:** Proposed
- **Date:** 2026-12-30
- **Aspect:** 3.10 — PQC migration (with consequences for 3.7)
- **Topic / issue:** register entries R2-56 and R2-60
- **Deciders:** chair's call, for review by the working group
- **Decision rule applied:** owner call, provisional

## Context

Rule `pqc-migration#G1` asks for a status for all seven cryptographic purposes on every interface. The vocabulary had
five values, from `available` to `not-planned`. All of them assume that the purpose arises and that a post-quantum
algorithm has to replace something.

Both assumptions are often wrong. AES-256-GCM on a TLS connection needs no post-quantum replacement, and the records
called it `available`, the word they also used for ML-KEM. A file store has no key establishment, and the records called
that `not-planned`, which a buyer reads as a refusal by the supplier.

A review of the OpenBao record showed what follows from this. Authors had to choose between two values that were both
misleading, and they chose differently. AES-256-GCM was `available` on the API and `not-planned` in the storage. In
other records, a key store in which only AES is used claimed that post-quantum key establishment was available.

## Options considered

- **Option A — Leave the vocabulary as it is and explain it better.** (trade-off: the values still do not say what the
  author means, and a policy cannot read an explanation.)
- **Option B — Let an interface leave out a purpose that does not arise.** The records get shorter. (trade-off: a reader
  can no longer tell an answer from an omission.)
- **Option C — Work out on the website that no change is needed.** The records stay the same. (trade-off: many interfaces
  state `peer-defined` or `deployment-defined`, so only the producer knows the answer.)
- **Option D — Add two values.** (trade-off: every record and every tool that reads the status has to be updated.)

## Decision

Option D. `capabilityStatus` has two more values, and neither needs a blocker.

- `no-change-needed`: the purpose is served only by means that a quantum computer does not threaten, such as symmetric or
  hash-based algorithms, passwords or physical protection.
- `not-applicable`: the purpose does not arise at this interface.

These rules go with them:

1. `available` now means only that a post-quantum algorithm can be used today, possibly after a change of configuration.
2. `no-change-needed` does not say that the algorithm is strong enough. AES-128 can be acceptable to one buyer and not to
   another, so a policy still reads the algorithm. The value is not used for an algorithm that has to be replaced for
   another reason, such as MD5.
3. An interface that leaves its traffic or its stored data unprotected is `not-planned`, not `not-applicable`. The
   supplier could protect it and does not.
4. `not-applicable` fails G1.1 if the interface names an algorithm for that purpose. The profile states which attributes
   are compared, in the constraint `contradictedBy`.
5. A library does not carry `not-planned` for the interfaces that it provides, because that is a statement about the
   product. It carries `not-applicable` only if the value holds for all of them.

## Rationale

Every purpose still has an entry, so an omission stays visible. That was the reason for asking about all seven
(decision 0010), and it does not depend on the values.

A supplier could use `not-applicable` to avoid an awkward answer. The comparison in point 4 catches this wherever the
record also names the algorithm, which the baseline requires for key exchange, encryption and authentication.

## Consequences

- The PQC migration profile and the change core have the new vocabulary. Their versions are unchanged, because no release
  has been published. This follows the changes of 27 November 2026.
- G1.5 and G1.6 (`verifierPopulation` and `trustDomain`) are not asked for where no signature is involved.
- In the readiness-gap policy, version 0.9, `not-applicable` leads to the class of the same name, and `no-change-needed`
  leads to `target-met`. If the interface names a quantum-vulnerable algorithm, the policy does not accept
  `no-change-needed` and says so in a note.
- All example records that state a capability were checked again, one interface at a time. Several entries were wrong for
  other reasons and were corrected in the same change.
- Records written before this decision still conform.

## Links

- [Decision 0007](./0007-availability-as-status-and-blocker.md), which introduced the status and the blocker.
- [Decision 0010](./0010-cryptographic-purpose-vocabulary.md), which defines the purposes.
- [Decision 0022](./0022-pqc-migration-family-depths.md), K9, on stating a fact once on the library.
