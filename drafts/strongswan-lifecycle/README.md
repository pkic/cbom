# Draft example: strongSwan 6.2.0, where either end can start

Working draft, 30 December 2026. This example describes the IKE daemon of strongSwan at three lifecycle stages:
implemented, configured and observed. The values of the deployment records were measured on two real gateways that the
working group built and ran.

The working group wrote the product record from the public source of release 6.2.0. The strongSwan developers have not
reviewed it. The records are made with the [starter kit](../real-example-kit).

This is the first example of a VPN, and the first in which neither end is only a server. It is also the first with two key
exchanges, one after the other: X25519, then ML-KEM-768 (RFC 9370).

## Results

The table shows the key exchange of the IKE connection between the gateway of each case and three peers. The result was
the same whichever gateway started.

| Case | Setting of `proposals` | Peer: `default` | Peer: `hybrid` | Peer: `hybrid-optional` |
|---|---|---|---|---|
| `default` | none | P-256 | refused | X25519 |
| `hybrid` | `x25519-ke1_mlkem768` | refused | X25519 and ML-KEM-768 | X25519 and ML-KEM-768 |
| `hybrid-optional` | `x25519-ke1_mlkem768-ke1_none` | X25519 | X25519 and ML-KEM-768 | X25519 and ML-KEM-768 |
| `hybrid-then-default` | `x25519-ke1_mlkem768`, then `default` | P-256 | X25519 and ML-KEM-768 | X25519 and ML-KEM-768 |
| `hybrid-ike-only` | `x25519-ke1_mlkem768`, but no `esp_proposals` | refused | X25519 and ML-KEM-768. The Child SA cannot be rekeyed | X25519 and ML-KEM-768 |

One pair gave a different result in each direction:

| Gateway that starts | Gateway that answers | Key exchange |
|---|---|---|
| `default-then-hybrid` | `hybrid-then-default` | X25519 and ML-KEM-768 |
| `hybrid-then-default` | `default-then-hybrid` | P-256 |

In the case `hybrid-mldsa` both gateways also signed with ML-DSA-65.

## What the results show

1. **An upgrade does not bring ML-KEM.** Release 6.2.0 supports it, but the default proposals do not contain it. Two
   gateways without a `proposals` line use P-256.
2. **The gateway that answers decides.** It takes the first of its own proposals that the other one also offers. If two
   gateways permit the same methods in a different order, the protection of the tunnel depends on which one starts.
3. **The fallback is silent.** With `hybrid-optional` or `hybrid-then-default`, a peer without ML-KEM connects with a
   classical method. At the default log level the log names the selected proposal, but it gives no warning.
4. **The two halves of the configuration are separate.** `esp_proposals` does not follow `proposals`. In the case
   `hybrid-ike-only` the Child SA, which carries the traffic, was rekeyed with a classical method. Its keys still
   depend on the first IKE key exchange, so they keep the ML-KEM protection of that exchange.
5. **A mismatch in `esp_proposals` appears only later.** `hybrid-ike-only` and `hybrid` connected and carried traffic.
   The first rekeying of the Child SA failed. By default that is after about one hour. The strongSwan manual warns of this.
6. **In our lab the traffic then went out unencrypted.** We repeated the last case with short lifetimes. After the Child
   SA expired, the IKE connection was still up and `ping` still got answers, but the capture shows the packets in clear.
   Our two gateways had an ordinary route to each other and no firewall rule. A gateway with a rule that blocks such
   traffic loses the connection instead.
7. **`swanctl --rekey` reports success too early.** It printed `rekey completed successfully` also when the rekeying
   failed. Only `swanctl --list-sas` and the log show the result.
8. **An observer can see whether ML-KEM is used.** The first two messages of IKEv2 are in clear and name the chosen
   methods. The type of the later messages is also in clear, so an observer can see the additional exchange when an SA is
   rekeyed. The certificate and the signature are encrypted.

## The records

| File in `examples/` | What it is |
|---|---|
| `cbom-strongswan-6.2.0-product.cdx.json` | Product record, four interfaces |
| `strongswan-6.2.0-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `cbom-strongswan-lab-<case>-configured.cdx.json` | What each gateway permits, one file for each case |
| `cbom-strongswan-lab-<case>-observed.cdx.json` | What was negotiated with it, one file for each case |

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended, Procurement | conforms |
| Seven configured and seven observed records | Deployment Disclosure | conforms |

## Findings for the methodology

1. **R2-42: the name for two exchanges.** The records use the form that R2-42 proposes, `X25519+ML-KEM-768`. It worked for
   every record. The example
   readiness-gap policy accepts this name by chance: it ignores punctuation when it compares names, so the name equals
   the TLS group `X25519MLKEM768`. The example in R2-42 itself, `ECDH-P384+ML-KEM-1024`, is not recognised, and neither
   are the brainpool and MODP groups. For the case `default` the policy therefore answers `unknown`.
2. **R2-42 needs a rule for an optional second exchange.** `ke1_mlkem768-ke1_none` is one proposal that permits two
   results. The records list both, `X25519+ML-KEM-768` and `X25519`.
3. **The number of combinations is large.** Any of the 16 methods in the product record can follow any other, up to
   seven times. The product record lists common pairs and says so. A list of the methods for each round would be exact.
4. **R2-48: the preference belongs to the end that answers.** `hybrid-then-default` and `default-then-hybrid` permit the
   same methods. Their records differ only in the order of a list, which has no agreed meaning. In OpenSSH the end that
   starts decides. A record has to say which end applies its order.
5. **An observed record does not say who started.** The profile has no attribute for it. The evidence files state it.
6. **Two interfaces share one protection.** The keys of the Child SA come from the IKE SA. In the case `hybrid-ike-only`
   the record of `peer-esp` alone shows a classical key exchange, although the ML-KEM exchange of `peer-ike` still protects
   the traffic. No attribute links the two.

## How it was measured

Every pair ran three times in each direction, and every repetition negotiated the same. The key exchange of IKE was read
from a packet capture and from `swanctl`, and the two agree for every session. The key exchange of the Child SA is
encrypted on the network and comes from `swanctl`.

| File | What it is |
|---|---|
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `evidence/<case>.json` | The settings, each session with the peer and who started it, and the sessions that were refused |
| `evidence/child-rekey-mismatch.json` | The traffic before and after the Child SA expires (items 5 and 6) |
| `lab/build_software.sh` | Builds OpenSSL 3.5.9 and strongSwan 6.2.0 from their release archives |
| `lab/run_lab.py` | Runs the gateways in two network namespaces and captures the traffic between them. Needs root |
| `lab/expiry.py` | Runs the test with short lifetimes |
| `lab/ike_capture.py` | Reads the IKEv2 messages in a capture |
| `lab/no-ipv6.patch` | The change to the source, see below |

## Limits

- Everything ran on one temporary cloud machine. Its Linux kernel has no ESP, so strongSwan's own user-space ESP
  (`kernel-libipsec`) encrypted the traffic, inside UDP. The key exchange does not depend on this. What happens after a
  Child SA expires can depend on it, so item 6 should be repeated with the ESP of the kernel.
- The machine has no IPv6, which `kernel-libipsec` requires at its start. The patch makes that optional. It changes the
  tunnel device only.
- The checksum of the strongSwan archive is the one that we computed after the download. We did not check its signature.
- `lab/build_software.sh` contains the commands that we used, but it was not run as one script.
- Both ends run the same release. Other IKEv2 products were not tested.
- The rekeying was asked for with `swanctl`, except in the test with short lifetimes.
- A post-quantum pre-shared key (RFC 8784), composite signatures (RFC 10073), EAP and certificate revocation were not
  tested. The record says which of them this build has.
- A package from a Linux distribution can have other plugins and another cryptographic library.
- We found no published roadmap, support lifecycle or VEX document. That does not prove that none exists.
