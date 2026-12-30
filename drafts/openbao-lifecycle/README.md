# Draft example: OpenBao 2.7.4, which holds keys for others

Working draft, 30 December 2026. This example describes the OpenBao server at three lifecycle stages: implemented,
configured and observed. The values of the deployment records were measured on a real server that the working group ran.

The working group wrote the product record from the public source at tag `v2.7.4`. The OpenBao developers have not
reviewed it. The records are made with the [starter kit](../real-example-kit).

The other examples describe how a server protects its own connections. OpenBao also makes keys, keeps them and uses them
for other applications. The connection to OpenBao can be post-quantum while every key inside it is classical.

## Results

### The connection to the server

We ran the same release with four listener configurations.

| Case | What differs | OpenSSL 3.5.9 client, default settings | Client with X25519 only | TLS 1.2 client |
|---|---|---|---|---|
| `default` | nothing | `X25519MLKEM768`, ECDSA P-256 | `x25519` | `x25519` |
| `hybrid-only` | `tls_key_exchange_preferences = ["X25519MLKEM768"]` | `X25519MLKEM768`, ECDSA P-256 | refused | refused |
| `classical-only` | `tls_key_exchange_preferences = ["X25519", "CurveP256"]` | `x25519`, ECDSA P-256 | `x25519` | `x25519` |
| `mldsa-certificate` | an ML-DSA-65 certificate | `X25519MLKEM768`, ML-DSA-65 | `x25519`, ML-DSA-65 | refused |

### The keys that the server holds

| Request | Result |
|---|---|
| Transit key, no type given | AES-256-GCM |
| Transit key, `mldsa-44`, `mldsa-65` or `mldsa-87` | works. OpenSSL 3.5.9 verified the signatures |
| Transit key, `mlkem-768` or `ml-kem-768` | refused: `unknown key type` |
| PKI root, no type given | RSA-2048 |
| PKI root, `key_type=mldsa` | ML-DSA-44, or another size with `key_bits` |
| Certificate from an ML-DSA-65 root, with a role that has the default settings | the certificate holds an RSA-2048 key |

## What the results show

1. **The connection is post-quantum by default, and the keys are not.** Without any setting, a current client
   negotiates `X25519MLKEM768`. A PKI root that is made without a key type uses RSA-2048.
2. **An ML-DSA root does not give ML-DSA certificates.** The root and the role each have their own key type, and both
   default to RSA-2048. An operator who changes only the root gets RSA keys, signed with ML-DSA.
3. **Transit cannot replace RSA for encryption yet.** Its only asymmetric type that encrypts is RSA, and there is no
   ML-KEM type. The project's [roadmap](https://openbao.org/community/rfcs/pqc/) lists ML-KEM for Transit as open.
4. **The cluster port does not follow the listener.** With the listener set to `X25519MLKEM768` only, port 8201 still
   accepted `x25519` and `secp256r1`. Two real nodes negotiated `X25519MLKEM768`. They authenticate each other with ECDSA
   P-521 keys, which OpenBao makes itself and which no setting changes.
5. **The usual ML-DSA key file does not work.** OpenSSL 3.5 writes the seed and the expanded key into the file. The
   server refuses to start with it and names the OpenSSL option that writes the seed alone.
6. **A key can be made exportable, but not the reverse.** Keys cannot be exported by default. After
   `exportable=true`, a request to set it to false changed nothing.
7. **TLS 1.2 is permitted by default,** also with two cipher suites that use AES-CBC and HMAC-SHA-1.

## The records

| File in `examples/` | What it is |
|---|---|
| `cbom-openbao-2.7.4-product.cdx.json` | Product record, five interfaces |
| `openbao-2.7.4-sbom.cdx.json` | Companion SBOM, which the product record cites |
| `cbom-openbao-lab-<case>-configured.cdx.json` | What each server permits, one file for each case |
| `cbom-openbao-lab-<case>-observed.cdx.json` | What was negotiated with its listener, one file for each case |

| Record | Profile | Verdict |
|---|---|---|
| Product | Interface Enumeration, the baseline, PQC Migration, PQC Migration Extended | conforms |
| Product | Procurement | does not conform: the record states that it covers a part of the product (rule P2) |
| Four configured and four observed records | Deployment Disclosure | conforms |

## Findings for the methodology

1. **No policy looks at the keys that a product holds for others.** The product record says that Transit
   and PKI support ML-DSA, and the configured records say that this server holds RSA-2048 keys too. The example readiness-gap policy reads only the key exchange and the
   authentication of each interface, so it says nothing about these keys. For a key manager they are the main question. Proposed as R2-62.
2. **The profile cannot say what a key is used for.** `keyOperations` has values for the life of a key, such as
   `generate` and `export`. It has none for encrypting, decrypting, signing or verifying for a caller, which is what
   Transit is for. The record states it in `integrationConstraints`.
3. **A default is not the same as a capability.** `keyTypesSupported` lists ML-DSA and RSA side by side. `keyTypes`
   is meant for the keys that are held, and a product record describes no keys. We entered the default there, because no
   attribute states which type an application gets if it does not ask.
4. **An interface that was not observed can look worse than it is.** The cluster port permits hybrid key exchange, but
   the observed record does not cover it. The policy reports `capable-not-enabled`, as it does for a server on which the
   hybrid group is switched off. This is the last open point of R2-59.

## How it was measured

| File | What it is |
|---|---|
| `facts.yml` | The facts behind every record. The [starter kit](../real-example-kit) writes the records from this file and `evidence/` |
| `evidence/<case>.json` | What the listener accepted, and each connection with what the client offered |
| `evidence/keys.json` | The keys made in Transit and PKI, and what each one can do |
| `evidence/cluster-port.json` | The TLS hellos between two nodes, from a packet capture, and a probe of the port |
| `lab/get_software.sh` | Downloads the release and checks its checksum |
| `lab/run_lab.sh` | Runs the four listener configurations. Uses `measure_tls.py` of the starter kit |
| `lab/run_keys.sh`, `lab/keys.py` | Make the keys and check the signatures with OpenSSL |
| `lab/cluster.py` | Joins two nodes and reads the capture. Needs root |

## Limits

- Everything ran on one temporary cloud machine, over the loopback interface. Each connection was made once.
- The record describes the listener, the cluster port, the storage, Transit and PKI. The SSH, database and other engines,
  the login methods other than tokens, HSM seals and automatic unsealing were not looked at. Some of them hold keys too.
- The names of the groups and signatures come from the Go 1.27.5 library that the release uses. ML-DSA-44 and ML-DSA-87
  certificates were not tried on the listener.
- That the storage uses AES-256-GCM comes from the source. In the files we only checked that key names can be read and
  that no private key in PEM form can.
- We did not find a VEX document of the project. That does not prove that none exists.
