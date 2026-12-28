# Draft example: nginx 1.30.6, three ways to configure the key exchange groups

Working draft, 28 December 2026. This example describes one open-source product at three lifecycle stages:
implemented, configured and observed. The values of the deployment records were measured on a real server that
the working group built and ran.

The working group wrote the product record from the public source at tag `release-1.30.6`. The nginx project has
not reviewed it.

nginx decides which key exchange groups it accepts from one line of configuration, `ssl_ecdh_curve`. We ran
the same nginx build with three values of that line and connected the same clients to each. The third case was
suggested in issue #190, where it is endpoint KX-03 of the dataset `securagenai/pqc-tls-benchmark-dataset`.

## Results

| Case | `ssl_ecdh_curve` | P1: the client offers the hybrid group and X25519 | P2: the client offers only the hybrid group |
|---|---|---|---|
| `default` | no such line | X25519MLKEM768 | X25519MLKEM768 |
| `hybrid-off` (KX-01) | `X25519:prime256v1` | X25519 | the handshake fails (alert 40) |
| `hybrid-not-preferred` (KX-03) | `X25519/X25519MLKEM768:prime256v1` | X25519 | X25519MLKEM768 |

Each P1 and P2 result comes from three OpenSSL and three Go handshakes, and every repetition gave the same
result. The results for KX-01 and KX-03 are the same as those published in issue #190.

## What the results show

1. **One observation cannot tell the second case from the third.** With P1, both servers negotiate X25519.
   Only a client that offers the hybrid group alone separates them.
2. **nginx uses OpenSSL's default when the line is absent.** The default server negotiates the hybrid group
   with every client that offers it. PostgreSQL 18 behaves differently, because it always sets its own list.
3. **An old configuration line switches the hybrid group off.** `X25519:prime256v1` was a normal value before
   the hybrid groups existed.
4. **All three cases can cost a round trip, with opposite clients.** A TLS 1.3 client sends key shares for only some
   of the groups that it lists. The server asks for another group with a HelloRetryRequest if it ranks that group
   higher, or if it does not permit a group that it got a share for. The default server does this to a client that
   sends a share for X25519 only, and ends with X25519MLKEM768. The other two servers do it to a client that sends a
   share for the hybrid group only, and end with X25519: `hybrid-not-preferred` ranks X25519 higher, and `hybrid-off`
   does not permit the hybrid group.
5. **nginx can log the negotiated group.** The variable `$ssl_curve` in `log_format` records it for each
   request. A failed handshake does not appear in the access log.
6. **TLS 1.2 stays classical in all three cases.**
7. **Writing the hybrid group first is not enough to prefer it.** In `ssl_ecdh_curve`, a colon puts groups on the same
   level and a slash ranks them. The client in this table lists both groups:

   | `ssl_ecdh_curve` | `ssl_prefer_server_ciphers` | Share for X25519 only | Shares for both, X25519 first |
   |---|---|---|---|
   | no such line | off (default) | X25519MLKEM768, after a retry | X25519MLKEM768 |
   | `X25519MLKEM768:X25519:prime256v1` | off (default) | X25519 | X25519 |
   | `X25519MLKEM768:X25519:prime256v1` | on | X25519 | X25519MLKEM768 |
   | `X25519MLKEM768/X25519:prime256v1` | off (default) | X25519MLKEM768, after a retry | X25519MLKEM768 |

   Each result comes from three OpenSSL handshakes (`evidence/key-shares.json`). The reviews of #205 and #207
   suggested this test.
8. **An ML-DSA-65 server certificate works.** It was tested with `openssl s_client`. nginx can also verify and
   staple an OCSP answer that is signed with ML-DSA-65.
9. **Towards an upstream server, nginx offers the hybrid group by default but does not verify the certificate.**
   `proxy_ssl_verify` is off unless the operator switches it on. The lab server accepted a self-signed certificate.

## The records

| File in `examples/` | What it is |
|---|---|
| `cbom-nginx-1.30.6-product.cdx.json` | Product record, eight interfaces |
| `nginx-1.30.6-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `cbom-nginx-lab-<case>-configured.cdx.json` | What each server permits, one file for each case |
| `cbom-nginx-lab-<case>-observed.cdx.json` | What was negotiated with it, one file for each case |

All eight documents are valid CycloneDX 2.0.

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended, Procurement | conforms |
| Product | Change core | does not conform: how updates reach the product and whether its two storage keys can be replaced are not stated |
| Three configured and three observed records | Deployment Disclosure | conforms |

## Findings for the methodology

1. **A record has no place for the server's preference.** `keyExchange` lists the groups that a server permits. The
   methodology does not say that their order has a meaning, and no attribute states which group the server prefers.
   These records state it in `integrationConstraints`, which a policy cannot read. Case 4 of R2-48 in the question
   register proposes an attribute (#207).
2. **The example readiness-gap policy therefore gives two different servers the same result.** For key establishment
   it reports:

   | Case | Result |
   |---|---|
   | `default` | `enabled-not-negotiated` |
   | `hybrid-off` | `capable-not-enabled` |
   | `hybrid-not-preferred` | `enabled-not-negotiated` |

   Up to version 0.6, the policy explains `enabled-not-negotiated` with "The limit is the other endpoint or a fallback
   path" (#208 corrects this). The old explanation is right for the default server, where only the limited test
   clients used a classical group. It is wrong for the third server, which chose X25519 itself although the client offered both groups. The operator of that server can act.
3. **The finding of R2-56 appears again.** The policy reports `not-capable` for the private key at rest, where neither
   purpose applies.

## How it was measured

For the 48 connections of `run_lab.sh`, the group was read in three independent ways: from a packet capture, from
the client's own report, and from nginx's access log. The three agree for all 42 connections that negotiated a
group. The other six are the refused P2 handshakes on `hybrid-off`, which show an alert and have no entry in the
log. The evidence files list what each client offered beside what was negotiated.

| File | What it is |
|---|---|
| `evidence/<case>.json` | The connections, 16 for each case |
| `evidence/key-shares.json` | The 72 handshakes behind item 7 |
| `evidence/probe-<case>.json` | The signature of the server, and the groups and cipher suites it accepts, tested one at a time |
| `evidence/mldsa.json`, `ocsp.json`, `upstream.json` | Three further experiments |
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `lab/build_software.sh` | Builds OpenSSL 3.5.9 and nginx 1.30.6 from the release archives and checks their SHA-256 |
| `lab/run_lab.sh` | Runs the three servers and the clients, and captures the traffic |
| `lab/run_shares.sh` | Runs the key share test |
| `lab/run_probes.sh` | Makes the probes and the three experiments |
| `lab/goclient.go` | The second client, built with Go 1.27.5 |
| `lab/parse_capture.py`, `lab/evidence.py` | Turn the capture into the evidence files |

To repeat it on a Linux machine, run the three `run_` scripts as root, because they capture packets:

```
bash lab/build_software.sh <work directory>
bash lab/run_lab.sh <work directory> evidence
bash lab/run_shares.sh <work directory> evidence
bash lab/run_probes.sh <work directory> evidence
python3 ../real-example-kit/build.py .
```

## Limits

- Everything ran on one temporary cloud machine (Ubuntu 24.04), over the loopback interface, with a self-signed
  P-256 certificate.
- The build scripts use the same source archives as the dataset, with the same SHA-256 values, and the same
  client offers for P1 and P2. The scripts and the capture parser are our own.
- nginx and OpenSSL were built from source. A distribution package can use other versions or defaults.
- No browser was tested.
- The probes ran a few minutes after the captures, on the same builds and with the same settings.
- HTTP Basic login, session tickets and TLS client certificates are described from the source. They were not run.
- The groups SecP256r1MLKEM768, SecP384r1MLKEM1024 and the pure ML-KEM groups are in the capability list because
  OpenSSL 3.5.9 has them. The default server does not permit them, and no server that does was tested.
- The status `not-planned` is the working group's reading of the public source, not a statement by the project.
