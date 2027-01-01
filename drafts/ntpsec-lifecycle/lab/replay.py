#!/usr/bin/env python3
"""Send a captured NTS time request again, unchanged and then altered, and report whether the server answers.

RFC 8915 permits a cookie to be used again, so the unchanged copy is the control: if it is answered, silence for an
altered copy shows that the server checks the authenticator. Usage: python3 replay.py <capture.pcap> <server address>
"""
import json
import socket
import struct
import sys

import parse_ntp


def ask(packet, server):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(2)
        s.sendto(packet, (server, 123))
        try:
            return parse_ntp.describe(s.recv(2048))
        except socket.timeout:
            return None


def field(p, want):
    """Offset of the body of the first extension field of this type."""
    pos = 48
    while pos + 4 <= len(p):
        kind, n = struct.unpack(">HH", p[pos:pos + 4])
        if kind == want:
            return pos + 4
        pos += max(n, 4)
    raise SystemExit("the capture has no such field")


def flip(p, at):
    return p[:at] + bytes([p[at] ^ 1]) + p[at + 1:]


def main(path, server):
    req = next((p for p in parse_ntp.packets(path) if len(p) > 48 and p[0] & 7 == 3), None)
    if req is None:
        return {"skipped": "no protected request in the capture"}
    auth = field(req, 0x0404)
    nonce = struct.unpack(">H", req[auth:auth + 2])[0]
    cases = [("unchanged", req), ("one bit of the transmit timestamp changed", flip(req, 47)),
             ("one bit of the authenticator changed", flip(req, auth + 4 + nonce)),
             ("one bit of the cookie changed", flip(req, field(req, 0x0204) + 40)), ("unchanged, again", req)]
    out = []
    for label, p in cases:
        r = ask(p, server)
        out.append({"request": label, "answered": r is not None, "answerAuthenticated": bool(r and r["authenticated"])})
    return out


if __name__ == "__main__":
    print(json.dumps(main(*sys.argv[1:3]), indent=1))
