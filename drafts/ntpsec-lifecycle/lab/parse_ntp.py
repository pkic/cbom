#!/usr/bin/env python3
"""Read a tcpdump capture and describe each NTP packet on UDP 123: which NTS fields it carries, and their sizes.

It reads only what a passive observer sees without any key. Standard library only.
Usage: python3 parse_ntp.py <capture.pcap>      (Ethernet, IPv4)
"""
import json
import struct
import sys

FIELDS = {0x0104: "uniqueIdentifier", 0x0204: "cookie", 0x0304: "cookiePlaceholder", 0x0404: "authenticator"}
# NTPsec makes cookies of these sizes, one for each AEAD (ntpd/nts_server.c, nts_ke_request)
COOKIE_AEAD = {104: "AES-SIV-CMAC-256", 136: "AES-SIV-CMAC-384", 168: "AES-SIV-CMAC-512"}


def packets(path):
    """The payload of each UDP packet to or from port 123."""
    with open(path, "rb") as fh:
        data = fh.read()
    end = "<" if data[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    pos = 24
    while pos + 16 <= len(data):
        cap = struct.unpack(end + "I", data[pos + 8:pos + 12])[0]
        ip = data[pos + 16:pos + 16 + cap][14:]
        pos += 16 + cap
        if len(ip) < 28 or ip[0] >> 4 != 4 or ip[9] != 17:
            continue
        udp = ip[(ip[0] & 15) * 4:struct.unpack(">H", ip[2:4])[0]]
        if 123 in struct.unpack(">HH", udp[:4]):
            yield udp[8:]


def describe(p):
    row = {"mode": {3: "client", 4: "server"}.get(p[0] & 7, str(p[0] & 7)), "ntpVersion": p[0] >> 3 & 7, "length": len(p), "fields": []}
    pos = 48
    while pos + 4 <= len(p):
        kind, n = struct.unpack(">HH", p[pos:pos + 4])
        if n < 4 or pos + n > len(p):
            row["malformed"] = True
            break
        body = p[pos + 4:pos + n]
        row["fields"].append(FIELDS.get(kind, "0x%04x" % kind))
        if kind == 0x0204:
            row["cookieLength"] = len(body)
            row["cookieAead"] = COOKIE_AEAD.get(len(body), "unknown")
        elif kind == 0x0404:
            row["nonceLength"], row["ciphertextLength"] = struct.unpack(">HH", body[:4])
        pos += n
    row["authenticated"] = "authenticator" in row["fields"]
    return row


def main(path):
    return [describe(p) for p in packets(path) if len(p) >= 48]


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1))
