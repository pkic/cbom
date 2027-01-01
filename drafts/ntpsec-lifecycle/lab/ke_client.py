#!/usr/bin/env python3
"""NTS key establishment (RFC 8915) with different AEAD offers. Prints what the server chose, as JSON.

Usage: python3 ke_client.py <server name> <CA file>      Standard library only.
"""
import json
import socket
import ssl
import struct
import sys
import time

AEAD = {15: "AES-SIV-CMAC-256", 16: "AES-SIV-CMAC-384", 17: "AES-SIV-CMAC-512", 30: "AES-128-GCM-SIV"}
OFFERS = [[15], [16], [17], [17, 15], [15, 17], [30, 15], [30]]


def request(aeads):
    body = b"".join(struct.pack(">H", a) for a in aeads)
    return struct.pack(">HHH", 0x8001, 2, 0) + struct.pack(">HH", 0x8004, len(body)) + body + struct.pack(">HH", 0x8000, 0)


def parse(data):
    """The records of a reply: the chosen AEAD, the cookies and any error."""
    out, pos = {"cookies": 0}, 0
    while pos + 4 <= len(data):
        kind, n = struct.unpack(">HH", data[pos:pos + 4])
        body = data[pos + 4:pos + 4 + n]
        pos += 4 + n
        kind &= 0x7FFF
        if kind == 0:
            out["complete"] = True
            break
        if kind == 2:
            out["error"] = struct.unpack(">H", body)[0]
        elif kind == 4:
            out["aead"] = AEAD.get(struct.unpack(">H", body)[0], "unknown") if body else None
        elif kind == 5:
            out["cookies"] += 1
            out["cookieLength"] = n
    return out


def main(name, ca):
    ctx = ssl.create_default_context(cafile=ca)
    ctx.set_alpn_protocols(["ntske/1"])
    rows = []
    for offer in OFFERS:
        row = {"aeadOffered": [AEAD[a] for a in offer]}
        try:
            with socket.create_connection((name, 4460), timeout=10) as raw, ctx.wrap_socket(raw, server_hostname=name) as s:
                row.update(version=s.version(), cipherSuite=s.cipher()[0], alpn=s.selected_alpn_protocol())
                s.sendall(request(offer))
                data = b""
                while not parse(data).get("complete"):
                    more = s.recv(4096)
                    if not more:
                        break
                    data += more
                row.update(parse(data))
        except OSError as e:
            row["failed"] = str(e)
        rows.append(row)
        time.sleep(0.2)
    print(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
