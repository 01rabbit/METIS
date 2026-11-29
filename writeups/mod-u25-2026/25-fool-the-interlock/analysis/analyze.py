#!/usr/bin/env python3
# Offline analysis of ACP frames in the x25 pcaps (read-only use).
import glob, os, struct, sys, collections

CAP_DIR = "$SCRATCH/x25/captures"
M32 = 0xFFFFFFFF


def read_pcap(data):
    magic = data[:4]
    pkts = []
    if magic in (b'\xd4\xc3\xb2\xa1', b'\xa1\xb2\xc3\xd4', b'\x4d\x3c\xb2\xa1', b'\xa1\xb2\x3c\x4d'):
        e = '>' if magic in (b'\xa1\xb2\xc3\xd4', b'\xa1\xb2\x3c\x4d') else '<'
        lt = struct.unpack(e + 'I', data[20:24])[0]
        off = 24
        while off + 16 <= len(data):
            _, _, incl, _ = struct.unpack(e + 'IIII', data[off:off + 16])
            off += 16
            pkts.append((lt, data[off:off + incl]))
            off += incl
        return pkts
    if data[:4] == b'\x0a\x0d\x0d\x0a':
        e = '<' if data[8:12] == b'\x4d\x3c\x2b\x1a' else '>'
        off = 0
        lts = []
        while off + 12 <= len(data):
            btype, blen = struct.unpack(e + 'II', data[off:off + 8])
            if blen < 12:
                break
            body = data[off + 8:off + blen - 4]
            if btype == 0x0A0D0D0A:
                lts = []
            elif btype == 1:
                lts.append(struct.unpack(e + 'H', body[0:2])[0])
            elif btype == 6:
                iface, _, _, caplen, _ = struct.unpack(e + 'IIIII', body[0:20])
                pkts.append((lts[iface] if iface < len(lts) else 1, body[20:20 + caplen]))
            elif btype == 3:
                pkts.append((lts[0] if lts else 1, body[4:]))
            off += blen
        return pkts
    return []


def to_ip(lt, pkt):
    if lt == 1:
        if len(pkt) < 14:
            return None
        et = struct.unpack('>H', pkt[12:14])[0]
        off = 14
        while et in (0x8100, 0x88A8) and len(pkt) >= off + 4:
            et = struct.unpack('>H', pkt[off + 2:off + 4])[0]
            off += 4
        return pkt[off:] if et == 0x0800 else None
    if lt in (101, 228):
        return pkt
    if lt == 0:
        return pkt[4:]
    if lt == 113:
        return pkt[16:] if len(pkt) > 16 and struct.unpack('>H', pkt[14:16])[0] == 0x0800 else None
    return None


def parse_tcp(ip):
    if len(ip) < 20 or (ip[0] >> 4) != 4 or ip[9] != 6:
        return None
    ihl = (ip[0] & 0xF) * 4
    src = '.'.join(str(b) for b in ip[12:16])
    dst = '.'.join(str(b) for b in ip[16:20])
    tcp = ip[ihl:]
    if len(tcp) < 20:
        return None
    sport, dport = struct.unpack('>HH', tcp[:4])
    doff = (tcp[12] >> 4) * 4
    payload = tcp[doff:] if 20 <= doff <= len(tcp) else tcp[20:]
    return src, sport, dst, dport, payload


def extract_frames(buf):
    out = []
    i = 0
    while True:
        j = buf.find(b'\x5a\xc3', i)
        if j < 0 or j + 6 > len(buf):
            break
        if buf[j + 2] not in (0x10, 0x12):
            i = j + 1
            continue
        plen = struct.unpack('>H', buf[j + 4:j + 6])[0]
        end = j + 6 + plen + 2
        if end > len(buf):
            i = j + 1
            continue
        out.append(buf[j:end])
        i = end
    return out


def load_frames():
    frames = []
    files = sorted(f for f in glob.glob(os.path.join(CAP_DIR, '**', '*'), recursive=True) if os.path.isfile(f))
    print("files:", [os.path.relpath(f, CAP_DIR) for f in files])
    for f in files:
        data = open(f, 'rb').read()
        pkts = read_pcap(data)
        streams = collections.OrderedDict()
        npay = 0
        for lt, p in pkts:
            ip = to_ip(lt, p)
            if ip is None:
                continue
            t = parse_tcp(ip)
            if t is None:
                continue
            src, sp, dst, dp, pay = t
            if pay:
                npay += 1
            key = (src, sp, dst, dp)
            streams.setdefault(key, bytearray())
            streams[key] += pay
        print(os.path.relpath(f, CAP_DIR), "pkts", len(pkts), "tcp-with-payload", npay, "streams", len(streams))
        for key, buf in streams.items():
            for raw in extract_frames(bytes(buf)):
                frames.append(dict(file=os.path.relpath(f, CAP_DIR), flow=key, raw=raw,
                                   type=raw[2], func=raw[3], payload=raw[6:-2], check=raw[-2:]))
    return frames


# ---------- checksum candidates ----------
def crc16(data, poly, init, refin, refout, xorout):
    crc = init
    for b in data:
        if refin:
            b = int('{:08b}'.format(b)[::-1], 2)
        crc ^= b << 8
        for _ in range(8):
            crc = ((crc << 1) ^ poly) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    if refout:
        crc = int('{:016b}'.format(crc)[::-1], 2)
    return crc ^ xorout


def internet_sum(d):
    if len(d) % 2:
        d = d + b'\x00'
    s = sum(struct.unpack('>%dH' % (len(d) // 2), d))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


def fletcher16(d):
    s1 = s2 = 0
    for b in d:
        s1 = (s1 + b) % 255
        s2 = (s2 + s1) % 255
    return (s2 << 8) | s1


def candidates():
    polys = [0x1021, 0x8005, 0x3D65, 0x0589, 0x6F63, 0x5935, 0x755B, 0x8BB7, 0x1DCF, 0xC867,
             0x9EB2, 0x4599, 0xA097, 0x800D, 0x2F15, 0x8BB7, 0x7D3F]
    inits = [0x0000, 0xFFFF, 0x1D0F, 0xB2AA, 0x89EC, 0x3791, 0x6363, 0x0001]
    refs = [(False, False), (True, True), (True, False), (False, True)]
    for p in polys:
        for i in inits:
            for ri, ro in refs:
                for xo in (0x0000, 0xFFFF):
                    yield ('crc16 p=%04x i=%04x ri=%d ro=%d xo=%04x' % (p, i, ri, ro, xo)), \
                        (lambda p=p, i=i, ri=ri, ro=ro, xo=xo: (lambda d: crc16(d, p, i, ri, ro, xo)))
    yield 'internet_sum', internet_sum
    yield 'neg_internet_sum_of_sum', (lambda d: (~sum(d)) & 0xFFFF)
    yield 'sum16', (lambda d: sum(d) & 0xFFFF)
    yield 'neg_sum16', (lambda d: (-sum(d)) & 0xFFFF)
    yield 'xor16', (lambda d: __import__('functools').reduce(lambda a, b: a ^ b, d, 0))
    yield 'fletcher16', fletcher16


RANGES = {
    'raw[:-2]': lambda r: r[:-2],
    'raw[2:-2]': lambda r: r[2:-2],
    'raw[3:-2]': lambda r: r[3:-2],
    'raw[4:-2]': lambda r: r[4:-2],
    'raw[6:-2]': lambda r: r[6:-2],
    'type+func+payload': lambda r: r[2:4] + r[6:-2],
    'raw[:-2] no sync': lambda r: r[2:-2],
}


def search_checks(frames):
    if not frames:
        print("no frames")
        return
    print("checksum search over", len(frames), "frames")
    found = []
    best = (0, None)
    for name, fn in candidates():
        for rname, rf in RANGES.items():
            ok_be = ok_le = True
            cnt_be = cnt_le = 0
            for k, fr in enumerate(frames):
                v = fn(rf(fr['raw']))
                if v == int.from_bytes(fr['check'], 'big'):
                    cnt_be += 1
                else:
                    ok_be = False
                if v == int.from_bytes(fr['check'], 'little'):
                    cnt_le += 1
                else:
                    ok_le = False
                if not ok_be and not ok_le:
                    break
            if ok_be or ok_le:
                found.append((name, rname, 'BE' if ok_be else 'LE'))
            if cnt_be > best[0]:
                best = (cnt_be, (name, rname, 'BE'))
            if cnt_le > best[0]:
                best = (cnt_le, (name, rname, 'LE'))
    print("FULL MATCHES:", found if found else "none")
    print("best partial (count, cand):", best)


# ---------- challenge / response ----------
def extract_pairs(frames):
    pairs = []
    for i, fr in enumerate(frames):
        if fr['type'] == 0x12 and fr['func'] == 0x3F and len(fr['payload']) >= 5:
            tx = fr['payload'][0]
            chal = int.from_bytes(fr['payload'][1:5], 'big')
            for fr2 in frames[i + 1:i + 6]:
                if fr2['type'] == 0x10 and fr2['func'] == 0x30 and len(fr2['payload']) >= 6 and fr2['flow'][0] == fr['flow'][2]:
                    resp = int.from_bytes(fr2['payload'][2:6], 'big')
                    pairs.append((chal, resp, tx, fr2['payload'][0], fr['file']))
                    break
    return pairs


def rotl(x, k):
    k %= 32
    return ((x << k) | (x >> (32 - k))) & M32 if k else x


def test_pairs(P):
    print("pairs:", len(P))
    for c, r, t, t2, f in P:
        print("  chal=%08x resp=%08x txc=%02x txr=%02x %s" % (c, r, t, t2, f))
    if len(P) < 2:
        return
    tests = {
        'r^c': lambda c, r, t: r ^ c,
        'r-c': lambda c, r, t: (r - c) & M32,
        'r+c': lambda c, r, t: (r + c) & M32,
        'r^c^t': lambda c, r, t: r ^ c ^ t,
        'r-c-t': lambda c, r, t: (r - c - t) & M32,
        'r^c^t2': lambda c, r, t: r ^ c ^ (t + 1),
    }
    for k in range(32):
        tests['r^rotl(c,%d)' % k] = (lambda k: lambda c, r, t: r ^ rotl(c, k))(k)
        tests['c^rotl(r,%d)' % k] = (lambda k: lambda c, r, t: c ^ rotl(r, k))(k)
        tests['r-rotl(c,%d)' % k] = (lambda k: lambda c, r, t: (r - rotl(c, k)) & M32)(k)
    for name, fn in tests.items():
        vals = {fn(c, r, t) for c, r, t, _, _ in P}
        if len(vals) == 1:
            print("CONST MATCH:", name, hex(vals.pop()))
    # affine mod 2^32: r = a*c + b
    sols = []
    for i in range(len(P)):
        for j in range(i + 1, len(P)):
            ci, ri = P[i][0], P[i][1]
            cj, rj = P[j][0], P[j][1]
            dc = (ci - cj) & M32
            dr = (ri - rj) & M32
            if dc == 0:
                continue
            v = (dc & -dc).bit_length() - 1
            if v > 12 or dr & ((1 << v) - 1):
                continue
            mod = 1 << (32 - v)
            dcs = dc >> v
            drs = dr >> v
            inv = pow(dcs, -1, mod)
            a0 = (drs * inv) % mod
            for t in range(1 << v):
                a = a0 + t * mod
                a &= M32
                b = (ri - a * ci) & M32
                if all(((a * c + b) & M32) == r for c, r, *_ in P):
                    sols.append((a, b))
    print("AFFINE mod2^32 solutions:", sorted(set(sols))[:5] if sols else "none")


def main():
    frames = load_frames()
    kinds = collections.Counter((fr['file'], fr['flow'][0], fr['flow'][2], fr['type'], fr['func']) for fr in frames)
    for k, v in sorted(kinds.items()):
        print("frames", k, v)
    seen = set()
    for fr in frames:
        key = (fr['type'], fr['func'], len(fr['payload']))
        if key not in seen:
            seen.add(key)
            print("sample", hex(fr['type']), hex(fr['func']), fr['raw'].hex())
    P = extract_pairs(frames)
    uniq = []
    for p in P:
        if (p[0], p[1]) not in [(q[0], q[1]) for q in uniq]:
            uniq.append(p)
    test_pairs(uniq)
    search_checks(frames[:400])


if __name__ == '__main__':
    main()
