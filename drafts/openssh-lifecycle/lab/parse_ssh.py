#!/usr/bin/env python3
"""Read a tcpdump capture of the SSH port and list what each connection offered and used.

Standard library only. It reads only what a passive observer sees without any key: the two banners, the two
SSH_MSG_KEXINIT messages, and the server's key exchange reply, which holds its host key and signature in clear.
The key exchange and ciphers follow from the two lists by the rule of RFC 4253, 7.1: the first entry of the
client's list that the server also has.

Usage: python3 parse_ssh.py <capture.pcap> <port>
"""
import json
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "nginx-lifecycle", "lab"))
import parse_capture  # noqa: E402  (its reader for TCP streams)

LISTS = ["keyExchange", "hostKeyAlgorithms", "ciphers", "ciphersToClient", "macs"]
AEAD = ("gcm@openssh.com", "chacha20-poly1305@openssh.com")


def string(b, pos):
    n = struct.unpack(">I", b[pos:pos + 4])[0]
    return b[pos + 4:pos + 4 + n], pos + 4 + n


def packets(b):
    """The banner, then each unencrypted packet up to SSH_MSG_NEWKEYS."""
    end = b.index(b"\n")
    out, pos = [], end + 1
    while pos + 5 <= len(b):
        n, pad = struct.unpack(">IB", b[pos:pos + 5])
        payload = b[pos + 5:pos + 4 + n - pad]
        if not payload:
            break
        out.append(payload)
        pos += 4 + n
        if payload[0] == 21:
            break
    return b[:end].decode().strip(), out


def kexinit(p):
    pos, out = 17, {}
    for name in LISTS:
        s, pos = string(p, pos)
        out[name] = [x for x in s.decode().split(",") if not x.startswith(("ext-info-", "kex-strict-"))]
    return out


def main(path, port):
    parse_capture.PORT = int(port)
    result = []
    for _, _, c, s in parse_capture.streams(path):
        (cb, cp), (sb, sp) = packets(c), packets(s)
        offer, have = (kexinit(next(p for p in x if p[0] == 20)) for x in (cp, sp))
        row = {"clientBanner": cb, "serverBanner": sb, "offered": {k: offer[k] for k in LISTS[:3]}, "serverLists": have}
        both = {k: next((a for a in offer[k] if a in have[k]), None) for k in LISTS}
        if both["keyExchange"] is None:
            row["refused"] = "no common key exchange method"
        else:
            row.update(keyExchange=both["keyExchange"], cipher=both["ciphers"],
                       mac="implicit" if both["ciphers"].endswith(AEAD) else both["macs"])
            reply = next((p for p in sp if p[0] in (31, 33)), None)     # ECDH, hybrid and DH replies; group exchange
            if reply:
                key, pos = string(reply, 1)
                row["hostKeyType"] = string(key, 0)[0].decode()
                sig = string(reply, string(reply, pos)[1])[0]
                row["hostKeyAlgorithm"] = string(sig, 0)[0].decode()
        result.append(row)
    return result


if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[1:3]), indent=1))
