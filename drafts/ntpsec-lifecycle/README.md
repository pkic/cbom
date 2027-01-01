# Draft example: NTPsec 1.2.6, Network Time Security in two protocols

Working draft, 1 January 2027. This example describes one open-source product at three lifecycle stages:
implemented, configured and observed. The values of the deployment records were measured on a lab server.

BeatQuantum Limited wrote the product record from the public source at tag `NTPsec_1_2_6`. The NTPsec project has not
reviewed it. BeatQuantum operates a public NTS service. This example does not describe that service.

Network Time Security (NTS, RFC 8915) protects the time that a client gets from a server. It uses two protocols, one
after the other:

1. **Key establishment:** a TLS 1.3 handshake on TCP port 4460. It gives the client keys and cookies.
2. **Time packets:** NTP on UDP port 123. AES-SIV-CMAC protects them with the keys from step 1, outside TLS.

A test of the TLS port therefore describes only half of the product.

## Results

We ran the same NTPsec build with four values of `nts tlsecdhcurves` and connected the same clients to each.

| Case | `nts tlsecdhcurves` on the server | Client A: default settings | Client B: `X25519` only | Client C: MLKEM768 added |
|---|---|---|---|---|
| `default` | no such line | X25519MLKEM768 | X25519 | X25519MLKEM768 |
| `classical-only` | `X25519:prime256v1` | X25519 | X25519 | X25519, after a retry |
| `hybrid-only` | `X25519MLKEM768` | X25519MLKEM768 | refused (alert 40) | X25519MLKEM768 |
| `mlkem768-only` | `MLKEM768` | refused (alert 40) | refused (alert 40) | MLKEM768, after a retry |

All three clients are `ntpd` of the same build. Client C has the line `nts tlsecdhcurves X25519MLKEM768:X25519:MLKEM768`.
Every client that connected received protected time. A client that was refused sent no time request.

The time packets used AES-SIV-CMAC-256 by default in all four cases. A client that asked for AES-SIV-CMAC-512 got it in three
cases. In the case `mlkem768-only` that client was refused, because it has the default groups. There, AES-SIV-CMAC-512 was
seen in the key establishment only.

## What the results show

1. **NTPsec uses the hybrid group by default** when it is built with OpenSSL 3.5, as a server and as a client. It sets no
   group list of its own, so the default of OpenSSL applies.
2. **An explicit list of classical groups switches the hybrid group off.** The same line applies to the server and to the
   client of one `ntpd`.
3. **A server that permits only pure ML-KEM needs a change on its clients.** An NTPsec client with default settings is
   refused, because the default groups of OpenSSL 3.5 do not include a pure ML-KEM group. For the client in this lab, one
   configuration line is enough (client C), and no upgrade is needed. A client whose TLS library has no ML-KEM, such as
   OpenSSL before 3.5, needs an upgrade first.
4. **One client line worked with all four servers.** The line of client C permits the hybrid group, X25519 and MLKEM768. It
   costs one more round trip where the server does not permit the hybrid group.
5. **The time packets do not show how their keys were protected.** An observer of UDP port 123 can tell the AEAD from the
   length of the cookie (104, 136 or 168 bytes), but not the key exchange group. That is visible only in the handshake.
6. **The time packets need no post-quantum change of their own.** They use symmetric cryptography. What matters is the
   handshake that sets up their keys.
7. **The server checks what it receives.** It answered an unchanged copy of a captured request. It did not answer a copy
   with one bit changed in the time stamp, the authenticator or the cookie.
8. **The server takes the first AEAD in the client's list that it supports.** It has AES-SIV-CMAC-256, 384 and 512. It
   refused a client that offered only AES-128-GCM-SIV.
9. **The file with the cookie keys deserves the same care as the private key.** The server puts the keys of each session
   into a cookie that it encrypts with a key from this file. Whoever has the file can read the session keys in the cookies
   of about ten days, whatever key exchange group the client used. This follows from the source. We did not test it.

## For an operator

- **The log does not name the key exchange group.** The lines for a hybrid and for a classical session are the same. This
  is [NTPsec issue 908](https://gitlab.com/NTPsec/ntpsec/-/work_items/908).
- **The log reports refused handshakes as "OK".** A client that is refused for its groups gives the line
  `OK, Using no suitable key share`. The counters of `ntpq -c ntsinfo` are right, and so is the optional `ntskelog` file.
  This is [NTPsec issue 914](https://gitlab.com/NTPsec/ntpsec/-/work_items/914). To see whom a change of
  `nts tlsecdhcurves` locks out, use `ntskelog`, which gives the address and the reason. The counters are totals only, and
  they also count connections that failed for other reasons.
- **BeatQuantum reported both issues.** They were open on 1 January 2027.
- **Change the clients before the server.** This applies above all to a server that is to permit only pure ML-KEM.

## The records

| File in `examples/` | What it is |
|---|---|
| `cbom-ntpsec-1.2.6-product.cdx.json` | Product record, ten interfaces |
| `ntpsec-1.2.6-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `cbom-ntpsec-lab-<case>-configured.cdx.json` | What each server permits, one file for each case |
| `cbom-ntpsec-lab-<case>-observed.cdx.json` | What was negotiated with it, one file for each case |

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended, Procurement | conforms |
| Four configured and four observed records | Deployment Disclosure | conforms |

All ten documents are valid against the CycloneDX 2.0 draft schema in this repository (`tests/check-cyclonedx.py`). They
were not produced in, or tested against, CycloneDX 1.6 or 1.7. Version 2.0 is not final, so the documents may need an update
when it is released.

## Findings for the methodology

1. **A record has no attribute for keys that come from another interface.** The time packets have no key exchange of their
   own, so `keyExchange` is `none` there. Read alone, that interface looks as if it had nothing to do with the migration. The
   product record links the two interfaces with a dependency, and `integrationConstraints` explains it in words, which a
   policy cannot read. The deployment records have the words only. The Child SA in the strongSwan example has a similar
   relation to the IKE SA.

   **A question for the working group:** where a protocol has two cryptographic steps, as NTS does, is free text the right
   place to explain how they relate? A reference to the specification, here RFC 8915, section 5.1, would be shorter and more
   consistent. It does not say which interface supplied the keys in this deployment. A structured link to that interface,
   with the RFC number beside it, would let a policy follow the keys back to their key exchange.
2. **`measure_tls.py` stops if the server refuses the default groups of OpenSSL.** A server that permits only pure ML-KEM
   does this. For the case `mlkem768-only`, the lab gives the test clients an OpenSSL configuration with `Groups = MLKEM768`.
   An option of the script for the groups would be simpler.

## How it was measured

Each case ran in its own pair of network namespaces on one machine. `ntpd` ran with `disable ntp`, so it never stepped or
steered the clock. Each start of `ntpd` still resets the frequency correction of the kernel clock and marks the clock as
unsynchronised, and network namespaces do not isolate the clock. Use a disposable machine, not one whose time matters.

| File | What it is |
|---|---|
| `evidence/<case>.json` | The handshakes and time packets in the captures, the groups and cipher suites that the server accepts, tested one at a time, the AEAD offers, the altered requests, and the log lines and counters of `ntpd` |
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `lab/build_software.sh` | Builds NTPsec 1.2.6 from the release archive and checks its SHA-256 |
| `lab/run_lab.sh` | Runs the four servers and the clients, and captures the traffic. It takes about 90 seconds |
| `lab/ke_client.py` | Does the key establishment with seven different AEAD offers |
| `lab/replay.py` | Sends a captured time request again, unchanged and altered |
| `lab/parse_ntp.py` | Reads the NTS fields of the time packets in a capture |
| `lab/evidence.py` | Turns the raw files into the evidence files |

The lab also uses `measure_tls.py` of the starter kit and `parse_capture.py` of the nginx example.

To repeat it on a Debian 13 machine, run as root from the top folder of the repository:

```
bash drafts/ntpsec-lifecycle/lab/build_software.sh <work directory>
bash drafts/ntpsec-lifecycle/lab/run_lab.sh <work directory> drafts/ntpsec-lifecycle/evidence
python3 drafts/real-example-kit/build.py drafts/ntpsec-lifecycle
```

## Limits

- Everything ran on one temporary machine (Debian 13 under WSL 2), over virtual network interfaces, with a P-256
  certificate of a lab certificate authority.
- NTPsec was built from source. The package of a distribution can use another version of NTPsec or OpenSSL, or other
  settings.
- The only clients were `ntpd` of the same build, OpenSSL and Python. No other NTS client, such as chrony, was tested.
- The key exchange group of client C was measured with one list, in one order. In the case `mlkem768-only`, the OpenSSL and
  Python clients offered MLKEM768 only.
- Each `ntpd` client exchanged two requests and two answers with each server that accepted it.
- In the evidence files, `authenticated` and `answerAuthenticated` mean that the packet has an authenticator field. The
  scripts do not verify it. That the clients accepted the answers is shown by their counters.
- The version of OpenSSL in the evidence files comes from the `openssl` command of the same machine, not from `ntpd`.
- An ML-DSA certificate was not tested.
- The list of groups in the records has the 16 groups that the starter kit tests. OpenSSL 3.5.10 also has three Brainpool
  groups for TLS 1.3. They were not tested. The list of signature algorithms is not complete either: OpenSSL has others, such
  as Ed448. For the message authentication codes of symmetric keys, NTPsec also accepts other ciphers of OpenSSL than AES.
- NTPsec has a third form of authentication, MS-SNTP. It needs the build option `--enable-mssntp`, which this build does not
  use, so the records leave it out.
- Two interfaces of the product record, the time packets with symmetric keys and the control messages, have the status
  `no-change-needed` although their keys can still have the type MD5 or SHA-1. The status means only that they need no
  post-quantum change. MD5 should be replaced for other reasons (RFC 8573). The starter kit says not to use the status for
  MD5, and the PostgreSQL example has a similar case, so the working group may want to settle this.
- Symmetric keys (`keys`, `controlkey`) and the control messages that change the configuration are described from the
  source. They were not run.
- MLKEM768 is the only pure ML-KEM group that was tested. MLKEM512, MLKEM1024, SecP256r1MLKEM768 and SecP384r1MLKEM1024 are
  in the capability list because OpenSSL 3.5.10 has them.
- The status `not-planned` is our reading of the public source, not a statement by the project.
- The product record gives no licence, because NTPsec contains parts under several.

## Co-authorship

Claude (Anthropic) helped to prepare, run and check this example. Human review by Santosh Pandit.
