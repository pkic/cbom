# Draft example: PostgreSQL 18.7 across the life cycle

Working draft, 24 December 2026. This example describes one open-source product at three lifecycle
stages: implemented, configured and observed. The values of the deployment records were measured on a
real server that the working group built and ran. They are not illustrative.

The working group wrote the product record from the public source at tag `REL_18_7`. The PostgreSQL
project has not reviewed it.

## What the example shows

PostgreSQL 18 can protect its connections with the hybrid post-quantum group X25519MLKEM768, but its
default configuration does not permit it. One line changes that. No single record shows this. A reader
sees it by comparing the three stages.

| Stage | TLS at its defaults | One line changed: `ssl_groups` |
|---|---|---|
| Implemented: what the product can do | X25519MLKEM768 is supported | the same product record |
| Configured: what the server permits | x25519, secp256r1 | X25519MLKEM768, x25519, secp256r1 |
| Observed: what `psql` 18.7 negotiated | x25519 | X25519MLKEM768 |
| Result of the example readiness-gap policy, key establishment | `capable-not-enabled` | `enabled-not-negotiated` |

`psql` offered the hybrid group in both cases. In the first case the server refused it. In the second
case the result is not `target-met`, because the lab also used test clients that offer only a classical
group, and the server still accepts them.

## Files

| File | What it is |
|---|---|
| `examples/cbom-postgresql-18.7-product.cdx.json` | Product record, eight interfaces |
| `examples/postgresql-18.7-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `examples/cbom-postgresql-lab-tls-default-configured.cdx.json`, `…-observed.cdx.json` | The server with TLS switched on and every other TLS setting at its default |
| `examples/cbom-postgresql-lab-tls-hybrid-configured.cdx.json`, `…-observed.cdx.json` | The same server with the hybrid group added |
| `evidence/tls-default.json`, `evidence/tls-hybrid.json` | The settings, each captured connection and the active probe |
| `evidence/mldsa.json`, `evidence/alter-system.json` | Two further experiments, described below |
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `lab/` | The scripts that build the software, run the server and write the evidence |

## Verdicts

All six documents are valid CycloneDX 2.0. Supply every document that a record cites, each with its own
`--with`.

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended, Procurement | conforms |
| Product | Change core | does not conform: how updates reach the product and whether its keys can be replaced are not stated |
| Both configured records | Deployment Disclosure | conforms |
| Both observed records | Deployment Disclosure | conforms. P2 is met through the configured record that each one cites |

## How to repeat the lab

The scripts need a Linux machine with git, gcc, make, perl, bison, flex, Python 3 and tcpdump, and a
user called `postgres`. Run the second script as root, because it captures packets.

```
bash lab/build_software.sh <work directory>
bash lab/run_lab.sh <work directory> evidence
python3 ../real-example-kit/build.py .
```

Everything runs on one machine, over the loopback interface. The certificates are self-signed.

## Findings about PostgreSQL

1. **OpenSSL's own hybrid default does not apply.** OpenSSL 3.5 prefers X25519MLKEM768, but PostgreSQL
   always passes it the list in `ssl_groups`. The default list is `X25519:prime256v1`.
2. **A client that offers only the hybrid group cannot connect to a default server.** The handshake fails.
3. **TLS 1.2 stays classical.** The default minimum version is TLS 1.2, so a TLS 1.2 client uses a
   classical group even after the change.
4. **ML-DSA certificates work for TLS but not for a normal password login.** The TLS handshake succeeds
   with an ML-DSA-65 certificate. `psql` then stops with "could not find digest for NID UNDEF", unless
   the user sets `channel_binding=disable`. The project has known this since October 2025
   ([message](https://www.postgresql.org/message-id/CAFjYY+JCCQeh03nzVG6Rs9MUgU_kOvhMbNaaS6kn_c4CcAZkTg@mail.gmail.com)).
5. **The server does not report the negotiated group.** The observed records therefore need a packet
   capture or a probe.
6. **A superuser can change the TLS groups over SQL.** `ALTER SYSTEM` followed by `pg_reload_conf()`
   changed `ssl_groups` on the running server.

## Findings for the methodology

The first is corrected (issue #182). The second and third are corrected in version 0.9 of the policy (R2-56 and
decision 0030).

1. **The published PostgreSQL example was wrong on one point.** `cbom-postgres-deployment-configured`
   gave `configured-out-of-band` as its reason for having no management interface. Finding 6 above shows
   that SQL is a management interface of this product.
2. **The example readiness-gap policy misjudges password login.** Up to version 0.7 it reports SCRAM-SHA-256 as
   `capable-not-enabled`, as though a post-quantum option were waiting to be switched on. SCRAM uses only
   a password and HMAC, so a quantum computer does not break it in the way it breaks a signature. The
   example classification set has no entry for SCRAM.
   From version 0.8 on, the policy reported `unknown` and named SCRAM-SHA-256 (R2-59). Since version 0.9 it reports
   `target-met`, because the record states that this purpose needs no change.
3. **The same policy reported storage interfaces as `not-capable`** for key establishment and entity
   authentication. Neither purpose applies to data at rest. Since version 0.9 the policy reports `not-applicable`.
4. **A capability that works only with a condition has no status of its own.** The record gives entity
   authentication the status `available` and states the ML-DSA login problem as a constraint. A policy
   that reads only the status does not see it.

## Limits

- The lab connected `psql`, `libpq` and `openssl s_client`. It did not test the JDBC driver or other clients.
- The groups X25519MLKEM768, x25519 and secp256r1 and the signatures ECDSA P-256 and ML-DSA-65 were
  tested. The other entries in the capability lists come from the OpenSSL 3.5.9 build.
- Replication and RADIUS are described from the source. They were not run.
- The status `not-planned` is the working group's reading of the public source, not a statement by the project.
- The subject is a build from source. A distribution package can use another OpenSSL version and other
  build options, and needs its own record.
