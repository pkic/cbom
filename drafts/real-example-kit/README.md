# Starter kit for a real example

Working draft, 28 December 2026. Use this kit to describe a real product in CBOMs and measure how it behaves. You fill
in one file, `facts.yml`, and one command writes the records and checks them. You do not need to write any Python.

The [strongSwan](../strongswan-lifecycle), [OpenBao](../openbao-lifecycle), [OpenSSH](../openssh-lifecycle), [nginx](../nginx-lifecycle) and [PostgreSQL](../postgres-lifecycle) examples are made with this kit. You can read
the results on the [Real examples](https://pkic.github.io/cbom/examples/) page.

## Choose how far to go

Each level is useful on its own. You can stop after any of them, and another person can continue.

| Level | What you describe | What you need |
|---|---|---|
| 1. Product record | What the product can do | The documentation or the source code |
| 2. Configured record | What one server permits | A server that you run, and its measurement |
| 3. Observed record | What was negotiated with it | The same measurement as level 2 |

## What you need

- Python 3 with PyYAML (`pip install pyyaml`)
- A copy of this repository
- For levels 2 and 3 with TLS: OpenSSL 3.5 or later

## Steps

Run every command from the top folder of the repository. `my-product` stands for the name of your example.

1. **Tell us which product you chose.** [Open an issue](https://github.com/pkic/cbom/issues/new?template=real-example.md),
   so that two people do not do the same work.
2. **Copy the template.**

   ```
   mkdir drafts/my-product
   cp drafts/real-example-kit/facts.yml drafts/my-product/facts.yml
   ```
3. **Fill in level 1.** Replace every `TODO` in the first part of the file. Add an entry under `interfaces` for each
   place where the product uses cryptography: what others connect to, what it connects to, how it is administered, and
   the keys and data that it stores. For level 1 alone, delete the part that starts with `Level 2 and 3`.
4. **Measure your server.** Skip this step if you stop at level 1. Start the server, then run:

   ```
   python3 drafts/real-example-kit/measure_tls.py localhost:443 drafts/my-product/evidence/default.json
   ```

   The script opens about a hundred connections, so measure only a server that you run or may test. If the server starts
   TLS inside another protocol, add for example `--starttls smtp`.
5. **Write and check the records.**

   ```
   python3 drafts/real-example-kit/build.py drafts/my-product
   ```

   The command writes the CBOMs to `drafts/my-product/examples/` and shows the result for each profile. If a record does
   not conform, it names the rule and what is missing. A record that does not conform can still be useful, if you say why.
6. **Write a README.** State what you did, what you found and, above all, what you did not test. The
   [nginx README](../nginx-lifecycle/README.md) is a good model.
7. **Open a pull request.** A maintainer adds the records to the test suite, the gallery and the website.

## How to write the facts

- **Give the default of the product, not of its library.** They can differ: PostgreSQL does not use the default groups of
  OpenSSL.
- **Do not guess.** Write `unknown` if you do not know a fact.
- **State limits in `integrationConstraints`**, in full sentences. This is the place for settings that switch something
  off, and for defaults that surprise people.
- **Say who wrote the record.** Unless the project itself has reviewed it, state that it has not.

The meaning and the permitted values of each attribute are on the
[Terms](https://pkic.github.io/cbom/methodology/terms.html) page.

### Special keys

| Key | What the kit does with it |
|---|---|
| `capable: tls` | For an interface that uses TLS or SSH. Key establishment and entity authentication are `available`. Encryption, data integrity and key derivation are `no-change-needed`. Use it only if both statements are true for your build, for the signature of the certificate too |
| `capable: unprotected` | For a connection that uses no cryptography. The same five purposes are `not-planned` |
| `capable:` with a list | The status of each purpose that arises at the interface, for example `encryption: no-change-needed`. A purpose that you do not name is written as `not-applicable` |
| `library: provides` | The interfaces that the library implements. An interface whose `implementingLibrary` is the library's package URL is added to the list |
| `interface-defaults` | Facts that are the same for every interface. An interface can state its own value |
| `uses` | The other interfaces that this one depends on, such as the storage of its key |
| `correspondsTo: product` | Links a deployed interface to the interface with the same name in the product record |
| `guidance` | The page that tells an operator how to configure the interface |

Write every fact on its interface in `facts.yml`. If most interfaces of a library share a fact about the implementation,
such as `executionEnvironment` or a capability, the kit writes it once on the library, and the interfaces inherit it. An
interface keeps only a value that differs. `not-planned` always stays on the interface, because it says something about
the product and not about the library. The validator reads both forms in the same way.

The seven purposes are `key-establishment`, `encryption`, `entity-authentication`, `data-integrity`, `key-derivation`,
`non-repudiation` and `key-protection`. Give each one that arises one of these statuses:

| Status | Use it if |
|---|---|
| `available` | A post-quantum algorithm can be used today, possibly after a change of configuration |
| `no-change-needed` | Only symmetric or hash-based algorithms, passwords or physical protection serve the purpose. Do not use it for an algorithm that must be replaced for another reason, such as MD5 |
| `committed`, `planned`, `under-evaluation` | A change is needed, and the project has said that it will make it, plans it or is looking at it. Add `blockedBy` and `roadmapRef` if you can |
| `not-planned` | A change is needed and nobody has announced one. This includes traffic or stored data without protection |

If a status needs more than one word, write it as a list:

```yaml
    capable:
      key-establishment:
        status: planned
        blockedBy: product
        roadmapRef: https://example.org/roadmap
      encryption: no-change-needed
```

Without `blockedBy`, the kit writes `product`. For an available purpose it writes that no validated mode exists. If this
is wrong for your product, for example because its module is FIPS 140-3 validated, please open an issue. The kit does not
cover that case yet.

### Values from the measurement

`${...}` takes a value from the evidence file, so that the record and the measurement cannot differ.

| In `facts.yml` | What it gives |
|---|---|
| `${title}` | A value from this configuration |
| `${lab.serverSignature}` | One value from the evidence file |
| `${lab.acceptedGroups \| groups}` | The groups that the server permits, with the names that CBOMs use |
| `${lab.acceptedCipherSuites \| ciphers}` | The ciphers that the server permits. TLS 1.2 suites without AES-GCM or ChaCha20-Poly1305 keep their full name |
| `${lab \| seen-groups}`, `seen-versions`, `seen-ciphers` | What the measured connections negotiated |
| `${lab.connections \| each cipher}` | The values of one field in a list, in order and without repeats. Use it for evidence of another protocol, as `drafts/openssh-lifecycle` does |

To compare two settings of one server, add a second entry under `configurations` and measure again with that name.
`drafts/nginx-lifecycle/facts.yml` compares three.

## Limits

- `measure_tls.py` measures TLS only. For another protocol, write your own evidence file and refer to it in the same way.
  The [OpenSSH example](../openssh-lifecycle) shows how.
- It shows what the server does with test clients. It does not show what real clients negotiate.
- It reads what the client reports. The nginx and PostgreSQL labs also captured the traffic, which is stronger evidence.
  Their scripts are in the `lab/` folder of each example.
- On its first trial, against two of the nginx configurations, it found the same groups, cipher suites and signature
  algorithm as the original lab.
