"""Read a packet capture (Ethernet, IPv4, UDP 500 and 4500) and report what an observer sees of IKEv2 without any key."""
import struct, sys, json
XCH = {34: "IKE_SA_INIT", 35: "IKE_AUTH", 36: "CREATE_CHILD_SA", 37: "INFORMATIONAL", 43: "IKE_INTERMEDIATE", 44: "IKE_FOLLOWUP_KE"}
TYPE = {1: "encr", 2: "prf", 3: "integ", 4: "ke", 6: "ake1", 7: "ake2"}
KE = {0: "NONE", 14: "MODP_2048", 15: "MODP_3072", 16: "MODP_4096", 17: "MODP_6144", 18: "MODP_8192", 19: "ECP_256", 20: "ECP_384", 21: "ECP_521",
      28: "ECP_256_BP", 29: "ECP_384_BP", 30: "ECP_512_BP", 31: "CURVE_25519", 32: "CURVE_448", 35: "ML_KEM_512", 36: "ML_KEM_768", 37: "ML_KEM_1024"}
NOTIFY = {14: "NO_PROPOSAL_CHOSEN", 17: "INVALID_KE_PAYLOAD", 24: "AUTHENTICATION_FAILED", 16438: "INTERMEDIATE_EXCHANGE_SUPPORTED", 16443: "SUPPORTED_AUTH_METHODS", 16430: "IKEV2_FRAGMENTATION_SUPPORTED"}

def packets(path):
    b = open(path, "rb").read(); e = "<" if b[:4] in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"; p = 24
    while p + 16 <= len(b):
        n = struct.unpack(e + "I", b[p + 8:p + 12])[0]; yield b[p + 16:p + 16 + n]; p += 16 + n

def proposals(d):
    out, p = [], 0
    while p < len(d):
        more, _, ln, num, proto, spi, nt = struct.unpack(">BBHBBBB", d[p:p + 8]); q, t = p + 8 + spi, {}
        for _ in range(nt):
            _, _, tl, ty, _, tid = struct.unpack(">BBHBBH", d[q:q + 8]); a = d[q + 8:q + tl]
            bits = struct.unpack(">H", a[2:4])[0] if a[:2] == b"\x80\x0e" else None
            v = KE.get(tid, tid) if ty in (4, 6, 7) else (tid if bits is None else "%d/%d" % (tid, bits))
            t.setdefault(TYPE.get(ty, ty), []).append(v); q += tl
        out.append(t); p += ln
        if not more: break
    return out

def read(path):
    seq, esp, frag, clear = [], 0, 0, 0
    for f in packets(path):
        if f[12:14] != b"\x08\0": continue
        ip = f[14:]; h = (ip[0] & 15) * 4; src = ".".join(map(str, ip[12:16]))
        if ip[9] == 50: esp += 1; continue
        if ip[9] == 1: clear += 1; continue                  # ICMP in clear: the test traffic outside the tunnel
        if struct.unpack(">H", ip[6:8])[0] & 0x3fff: frag += 1
        if ip[9] != 17 or struct.unpack(">H", ip[6:8])[0] & 0x1fff: continue
        sp, dp = struct.unpack(">HH", ip[h:h + 4]); u = ip[h + 8:]
        if 4500 in (sp, dp):
            if u[:4] != b"\0\0\0\0": esp += len(u) > 1; continue
            u = u[4:]
        elif 500 not in (sp, dp): continue
        nxt, _, xt, fl, mid, tot = struct.unpack(">BBBBII", u[16:28]); resp = bool(fl & 0x20)
        m = {"from": "responder" if resp else "requester", "src": src, "exchange": XCH.get(xt, xt), "messageId": mid, "bytes": len(u)}
        if nxt == 53:                                   # an encrypted fragment (RFC 7383): number and total are readable
            m["fragment"] = "%d of %d" % struct.unpack(">HH", u[32:36])
        if xt == 34:
            p, pt = 28, nxt
            while pt and p < len(u):
                n2, _, ln = struct.unpack(">BBH", u[p:p + 4]); d = u[p + 4:p + ln]
                if pt == 33: m["proposals"] = proposals(d)
                if pt == 34: m["keyShare"] = {"method": KE.get(struct.unpack(">H", d[:2])[0]), "bytes": len(d) - 4}
                if pt == 41: 
                    n = struct.unpack(">H", d[2:4])[0]
                    if n in NOTIFY: m.setdefault("notify", []).append(NOTIFY[n])
                pt, p = n2, p + ln
        seq.append(m)
    return {"messages": seq, "espPackets": esp, "clearPackets": clear, "ipFragments": frag}
if __name__ == "__main__": print(json.dumps(read(sys.argv[1]), indent=1))
