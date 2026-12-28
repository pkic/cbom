# Draft measurement: nginx 1.30.6, three ways to configure the key exchange groups

Working draft, 28 December 2026. This folder holds measurements and the scripts that made them. It holds
no CBOM records yet.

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
4. **The second and third cases can also cost a round trip.** A client that offers both groups, but sends a key
   share only for the hybrid one, gets a HelloRetryRequest and ends with X25519. This was run once for each case.
5. **nginx can log the negotiated group.** The variable `$ssl_curve` in `log_format` records it for each
   request. A failed handshake does not appear in the access log.
6. **TLS 1.2 stays classical in all three cases.**

## How it was measured

The group was read in three independent ways for every connection: from a packet capture, from the client's own
report, and from nginx's access log. All 48 connections agree. The evidence files list what each client
offered beside what was negotiated.

| File | What it is |
|---|---|
| `evidence/*.json` | One file for each case, with 16 connections each |
| `lab/build_software.sh` | Builds OpenSSL 3.5.9 and nginx 1.30.6 from the release archives and checks their SHA-256 |
| `lab/run_lab.sh` | Runs the three servers and the clients, and captures the traffic |
| `lab/goclient.go` | The second client, built with Go 1.27.5 |
| `lab/parse_capture.py`, `lab/evidence.py` | Turn the capture into the evidence files |

To repeat it on a Linux machine, run the second script as root, because it captures packets:

```
bash lab/build_software.sh <work directory>
bash lab/run_lab.sh <work directory> evidence
```

## Limits

- Everything ran on one temporary cloud machine (Ubuntu 24.04), over the loopback interface, with a self-signed
  P-256 certificate.
- The build scripts use the same source archives as the dataset, with the same SHA-256 values, and the same
  client offers for P1 and P2. The scripts and the capture parser are our own.
- nginx and OpenSSL were built from source. A distribution package can use other versions or defaults.
- No browser was tested.
