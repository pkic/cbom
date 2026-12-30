# Draft example: OpenSSH 10.7p1, where the client decides

Working draft, 28 December 2026. This example describes the OpenSSH server at three lifecycle stages: implemented,
configured and observed. The values of the deployment records were measured on a real server that the working group
built and ran.

The working group wrote the product record from the public source at tag `V_10_7_P1`, on the day of its release. The
OpenSSH developers have not reviewed it. The records are made with the [starter kit](../real-example-kit).

This is the first example that does not use TLS, and the first in which the server authenticates itself with a
post-quantum signature by default.

## Results

We ran the same build with four configurations and connected the same clients to each. The table shows the key exchange
method and the signature of the server.

| Case | What differs | OpenSSH 10.7 client, default settings | The same client, with X25519 listed first |
|---|---|---|---|
| `default` | nothing | `mlkem768x25519-sha256`, `ssh-mldsa44-ed25519` | `curve25519-sha256`, `ssh-mldsa44-ed25519` |
| `classical-first` | `KexAlgorithms curve25519-sha256,mlkem768x25519-sha256` | `mlkem768x25519-sha256`, `ssh-mldsa44-ed25519` | `curve25519-sha256`, `ssh-mldsa44-ed25519` |
| `classical-only` | `KexAlgorithms curve25519-sha256,ecdh-sha2-nistp256` | `curve25519-sha256`, `ssh-mldsa44-ed25519` | `curve25519-sha256`, `ssh-mldsa44-ed25519` |
| `old-host-keys` | only the host keys that OpenSSH 9.6 makes | `mlkem768x25519-sha256`, `ssh-ed25519` | `curve25519-sha256`, `ssh-ed25519` |

Each result comes from three connections, and every repetition gave the same result.

## What the results show

1. **The order of the server's list has no effect.** `default` and `classical-first` give the same result for each of
   these two clients, although the second server lists X25519 first. SSH uses the first entry of the client's list that
   the server also has (RFC 4253, 7.1). In nginx the same kind of line changes the result.
2. **An operator can permit or refuse a method, but not prefer one.** To make sure that no session uses classical key
   exchange, the classical methods have to be removed. Clients without a hybrid method then cannot connect.
3. **An upgrade does not bring post-quantum authentication by itself.** With only its older host keys, the server signs
   with Ed25519. `ssh-keygen -A` makes the missing key types.
4. **Existing users keep the old host key at first.** The client puts the types that it already knows for a server at
   the front of its list. A client that knew the Ed25519 key negotiated `ssh-ed25519` on its first connection, also with
   the `default` server. It then learned the other keys (`UpdateHostKeys`), and its second connection used
   `ssh-mldsa44-ed25519`.
5. **Users log in with a classical key by default.** `ssh-keygen` without `-t` makes an ECDSA P-384 key in this release.
   A login with an ML-DSA-44 and Ed25519 key worked on all four servers.
6. **Older clients meet a different hybrid, or none.** The OpenSSH 9.6 client of Ubuntu 24.04 negotiated
   `sntrup761x25519-sha512@openssh.com` with the default server. With `classical-first` it fell back to X25519, because
   it does not know the ML-KEM method. AsyncSSH 2.25 negotiated the ML-KEM hybrid, with an Ed25519 host key.
7. **The client warns about classical key exchange.** With `classical-only` and its default settings, the 10.7 client
   printed that the connection does not use a post-quantum key exchange algorithm.
8. **The version string says p2.** The build of tag `V_10_7_P1` reports `OpenSSH_10.7p2`. A tool that names the product
   from this string would record another version than the tag.

## The records

| File in `examples/` | What it is |
|---|---|
| `cbom-openssh-10.7p1-product.cdx.json` | Product record of the server, four interfaces |
| `openssh-10.7p1-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `cbom-openssh-lab-<case>-configured.cdx.json` | What each server permits, one file for each case |
| `cbom-openssh-lab-<case>-observed.cdx.json` | What was negotiated with it, one file for each case |

All ten documents are valid CycloneDX 2.0.

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended, Procurement | conforms |
| Product | Change core | does not conform: how updates reach the product and whether its host keys can be replaced are not stated |
| Four configured and four observed records | Deployment Disclosure | conforms |

## Findings for the methodology

1. **The example readiness-gap policy did not know the names that SSH uses.** Up to version 0.7 it reports
   `capable-not-enabled` for key establishment and for the authentication of the server in all four cases, also where the
   hybrid method was used. The classification set had no entry for names such as `mlkem768x25519-sha256`, and the
   evaluator counted an unknown name as one that misses the target. Version 0.8 corrects both (R2-59) and reports:

   | Case | Key establishment | Authentication of the server |
   |---|---|---|
   | `default` | `enabled-not-negotiated` | `enabled-not-negotiated` |
   | `classical-first` | `enabled-not-negotiated` | `enabled-not-negotiated` |
   | `classical-only` | `capable-not-enabled` | `enabled-not-negotiated` |
   | `old-host-keys` | `enabled-not-negotiated` | `capable-not-enabled` |

   `enabled-not-negotiated` is correct here, because some test clients used a classical method. For the login with user
   keys the policy still reports `capable-not-enabled`, although the servers permit ML-DSA keys. No record states what
   was observed there, and the policy has no class for that case. R2-59 keeps this open.
2. **The value `peer-decides` proposed in R2-48 describes SSH correctly.** Items 1 and 2 above are the measurement for it.
   Until the attribute is agreed, these records state the fact in `integrationConstraints`.
3. **The type of the host key depends on the files that exist, not only on the settings.** A record that is derived from
   `sshd_config` alone would claim ML-DSA for the `old-host-keys` server. The configured records use the list that the
   server sends.
4. **In SSH a passive observer can see how the server authenticates itself.** The host key and its signature are sent in
   clear. In TLS 1.3 the certificate is encrypted, so the other two examples needed an active probe.

## How it was measured

Each of the four servers received 14 connections. The key exchange was read in three ways: from a packet capture, from
the client's own report, and from the log of the server. The capture and the log agree for all 53 connections that
negotiated a method, and so does the client's report, which AsyncSSH does not give. The other three connections offered only the
hybrid method to `classical-only` and were refused. `ssh-keyscan -O json`, which is new in this release, gave the same
lists of the server as the capture.

| File | What it is |
|---|---|
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `evidence/<case>.json` | The settings, the lists of the server, and each connection with what the client offered |
| `lab/build_software.sh` | Builds OpenSSL 3.5.9 and OpenSSH 10.7p1 from their git tags and checks the commit of OpenSSH |
| `lab/run_lab.sh` | Runs the four servers and the clients, and captures the traffic |
| `lab/parse_ssh.py`, `lab/evidence.py` | Turn the capture and the logs into the evidence files |
| `lab/asyncssh_client.py` | The client that uses AsyncSSH |

To repeat it, use a Linux machine that you can throw away. `run_lab.sh` needs root, and it adds two system users:

```
bash lab/build_software.sh <work directory>
bash lab/run_lab.sh <work directory> evidence
python3 ../real-example-kit/build.py .
```

## Limits

- Everything ran on one temporary cloud machine (Ubuntu 24.04), over the loopback interface.
- In this lab the OpenSSL 3.5.9 library came from the build for the nginx example, which used the release archive. The
  build script here takes the same version from its git tag. That part of the script was not run.
- The record describes the server. The client programs, agent forwarding, certificates, FIDO keys and host-based login
  were not tested.
- Password login is described from the source and the manual. The lab server had it switched off.
- A package from a Linux distribution can use another version, other defaults, and its own rules for making host keys
  during an upgrade.
- `ssh-mldsa87-p384` was offered by the servers but not negotiated, because the client lists `ssh-mldsa44-ed25519` first.
- The version tested was released on the day of the test. The statement about the version string applies to the git tag.
  The release archive was not checked.
