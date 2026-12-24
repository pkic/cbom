#!/usr/bin/env python3
"""Read a tcpdump capture of the PostgreSQL port and list each connection's TLS negotiation.

Standard library only. It reads only what a passive observer sees without any key: the
PostgreSQL SSLRequest and its answer, the ClientHello, the ServerHello, and in TLS 1.2 the
ServerKeyExchange. In TLS 1.3 the certificate is encrypted, so it is not reported.

Usage: python3 parse_capture.py <capture.pcap>      (loopback or Ethernet, IPv4, one server port)
"""
import json
import struct
import sys

PORT = 5432
SSL_REQUEST = struct.pack(">II", 8, 80877103)
GROUPS = {0x001D: "x25519", 0x0017: "secp256r1", 0x0018: "secp384r1", 0x0019: "secp521r1", 0x001E: "x448",
          0x11EC: "X25519MLKEM768", 0x11EB: "SecP256r1MLKEM768", 0x11ED: "SecP384r1MLKEM1024",
          0x0200: "MLKEM512", 0x0201: "MLKEM768", 0x0202: "MLKEM1024", 0x0100: "ffdhe2048", 0x0101: "ffdhe3072"}
SUITES = {0x1301: "TLS_AES_128_GCM_SHA256", 0x1302: "TLS_AES_256_GCM_SHA384",
          0x1303: "TLS_CHACHA20_POLY1305_SHA256", 0xC02C: "TLS_ECDHE_ECDSA_WITH_AES_256_GCM_SHA384"}
VERSIONS = {0x0304: "1.3", 0x0303: "1.2", 0x0302: "1.1"}
HRR = bytes.fromhex("cf21ad74e59a6111be1d8c021e65b891c2a211167abb8c5e079e09e2c8a8339c")


def name(table, v):
    return table.get(v, "0x%04x" % v)


def streams(path):
    """Payload bytes per direction of each TCP connection, in order of first packet."""
    data = open(path, "rb").read()
    end = "<" if data[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
    link = struct.unpack(end + "I", data[20:24])[0]
    conns, pos = {}, 24
    while pos + 16 <= len(data):
        sec, _, cap, _ = struct.unpack(end + "IIII", data[pos:pos + 16])
        pkt = data[pos + 16:pos + 16 + cap]
        pos += 16 + cap
        ip = pkt[14:] if link == 1 else pkt
        if not ip or ip[0] >> 4 != 4 or ip[9] != 6:
            continue
        ihl, total = (ip[0] & 15) * 4, struct.unpack(">H", ip[2:4])[0]
        tcp = ip[ihl:total]
        sport, dport, seq = struct.unpack(">HHI", tcp[:8])
        body, flags = tcp[(tcp[12] >> 4) * 4:], tcp[13]
        client, side = (sport, "c") if dport == PORT else (dport, "s")
        c = conns.setdefault(client, {"t": sec, "c": {}, "s": {}, "base": {}})
        if flags & 2:
            c["base"][side] = seq + 1
        elif body:
            c[side].setdefault((seq - c["base"].get(side, seq)) & 0xFFFFFFFF, body)
    for port, c in conns.items():
        out = {}
        for side in "cs":
            buf = b""
            for off in sorted(c[side]):
                if off <= len(buf):
                    buf += c[side][off][len(buf) - off:]
            out[side] = buf
        yield port, c["t"], out["c"], out["s"]


def records(buf):
    pos = 0
    while pos + 5 <= len(buf):
        kind, _, n = struct.unpack(">BHH", buf[pos:pos + 5])
        yield kind, buf[pos + 5:pos + 5 + n]
        pos += 5 + n


def handshakes(buf):
    """Plaintext handshake messages and the first plaintext alert."""
    hs, alert = b"", None
    for kind, body in records(buf):
        if kind == 22:
            hs += body
        elif kind == 21 and alert is None and len(body) == 2:
            alert = body[1]
        elif kind in (20, 23):
            break
    out, pos = [], 0
    while pos + 4 <= len(hs):
        n = int.from_bytes(hs[pos + 1:pos + 4], "big")
        if pos + 4 + n > len(hs):
            break
        out.append((hs[pos], hs[pos + 4:pos + 4 + n]))
        pos += 4 + n
    return out, alert


def extensions(body, pos):
    end = pos + 2 + struct.unpack(">H", body[pos:pos + 2])[0]
    pos, out = pos + 2, {}
    while pos + 4 <= end:
        t, n = struct.unpack(">HH", body[pos:pos + 4])
        out[t] = body[pos + 4:pos + 4 + n]
        pos += 4 + n
    return out


def client_hello(body):
    pos = 34 + 1 + body[34]
    pos += 2 + struct.unpack(">H", body[pos:pos + 2])[0]
    pos += 1 + body[pos]
    ext = extensions(body, pos)
    groups = [struct.unpack(">H", ext[10][i:i + 2])[0] for i in range(2, len(ext.get(10, b"")), 2)]
    shares, ks, i = [], ext.get(51, b""), 2
    while i + 4 <= len(ks):
        g, n = struct.unpack(">HH", ks[i:i + 4])
        shares.append(g)
        i += 4 + n
    return [name(GROUPS, g) for g in groups], [name(GROUPS, g) for g in shares]


def server_hello(body):
    pos = 34 + 1 + body[34]
    suite = struct.unpack(">H", body[pos:pos + 2])[0]
    ext = extensions(body, pos + 3) if len(body) > pos + 3 else {}
    version = struct.unpack(">H", ext[43])[0] if 43 in ext else struct.unpack(">H", body[:2])[0]
    group = struct.unpack(">H", ext[51][:2])[0] if 51 in ext else None
    return name(VERSIONS, version), name(SUITES, suite), group and name(GROUPS, group), body[2:34] == HRR


def main(path):
    result = []
    for port, t, c, s in streams(path):
        row = {"clientPort": port}
        if not c.startswith(SSL_REQUEST):
            row["negotiation"] = "no TLS requested: the client sent a plaintext startup message"
            result.append(row)
            continue
        row["serverAnswer"] = {b"S": "TLS accepted", b"N": "TLS not available"}.get(s[:1], "?")
        if s[:1] == b"S":
            chs, _ = handshakes(c[8:])
            shs, alert = handshakes(s[1:])
            hellos = [client_hello(b) for k, b in chs if k == 1]
            if hellos:
                row["groupsOffered"], row["keyShares"] = hellos[0]
            for k, b in shs:
                if k == 2:
                    version, suite, group, retry = server_hello(b)
                    if retry:
                        row["helloRetryRequest"] = group
                        continue
                    row.update(version=version, cipherSuite=suite)
                    if group:
                        row["group"] = group
                elif k == 12:
                    row["group"] = name(GROUPS, struct.unpack(">H", b[1:3])[0])
            if alert is not None and "version" not in row:
                row["alert"] = alert
        result.append(row)
    return result


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1))
