#!/usr/bin/env python3
# Second pass: frame = 5a c3 | type | func | len(2B BE) | txid | body(len) | check(1B)?
import sys, zlib, collections, functools
sys.path.insert(0, './.metis-state/work/x25')
import analyze as A

M32 = 0xFFFFFFFF


def crcn(data, width, poly, init, ri, ro, xo):
    mask = (1 << width) - 1
    top = 1 << (width - 1)
    crc = init
    for b in data:
        if ri:
            b = int('{:08b}'.format(b)[::-1], 2)
        crc ^= b << (width - 8)
        for _ in range(8):
            crc = ((crc << 1) ^ poly) & mask if crc & top else (crc << 1) & mask
    if ro:
        crc = int(('{:0%db}' % width).format(crc)[::-1], 2)
    return (crc ^ xo) & mask


def main():
    frames = A.load_frames()
    # Re-slice each frame under the 1-byte-check layout.
    for fr in frames:
        raw = fr['raw']
        fr['txid'] = raw[6]
        fr['body1'] = raw[7:-1]
        fr['chk1'] = raw[-1]
    print("frames:", len(frames))

    # 8-bit check search over the last byte
    polys = [0x07, 0x31, 0x1D, 0x2F, 0x39, 0x9B, 0xD5, 0x4D, 0x8D, 0xA7, 0x1B, 0x5E, 0x83]
    ranges = {
        'raw[:-1]': lambda r: r[:-1],
        'raw[2:-1]': lambda r: r[2:-1],
        'raw[3:-1]': lambda r: r[3:-1],
        'raw[4:-1]': lambda r: r[4:-1],
        'raw[6:-1]': lambda r: r[6:-1],
        'raw[7:-1]': lambda r: r[7:-1],
        'raw[2:4]+raw[6:-1]': lambda r: r[2:4] + r[6:-1],
    }
    found = []
    best = (0, None)
    for p in polys:
        for init in (0x00, 0xFF):
            for ri, ro in [(False, False), (True, True), (True, False), (False, True)]:
                for xo in (0x00, 0xFF):
                    for rn, rf in ranges.items():
                        cnt = 0
                        ok = True
                        for fr in frames:
                            v = crcn(rf(fr['raw']), 8, p, init, ri, ro, xo)
                            if v == fr['chk1']:
                                cnt += 1
                            else:
                                ok = False
                                if cnt < 3 and len(frames) > 20:
                                    # keep scanning only a little for partial stats
                                    pass
                        if ok:
                            found.append(('crc8', hex(p), init, ri, ro, xo, rn))
                        if cnt > best[0]:
                            best = (cnt, ('crc8', hex(p), init, ri, ro, xo, rn))
    for name, fn in [
        ('sum8', lambda d: sum(d) & 0xFF),
        ('negsum8', lambda d: (-sum(d)) & 0xFF),
        ('xor8', lambda d: functools.reduce(lambda a, b: a ^ b, d, 0)),
        ('sum8_plus1', lambda d: (sum(d) + 1) & 0xFF),
    ]:
        for rn, rf in ranges.items():
            cnt = sum(1 for fr in frames if fn(rf(fr['raw'])) == fr['chk1'])
            if cnt == len(frames):
                found.append((name, rn))
            if cnt > best[0]:
                best = (cnt, (name, rn))
    print("8-bit check FULL:", found if found else "none", "| best", best, "of", len(frames))

    # Challenge / response pairs
    P = []
    for i, fr in enumerate(frames):
        if fr['type'] == 0x12 and fr['func'] == 0x3F and len(fr['body1']) == 4:
            chal = int.from_bytes(fr['body1'], 'big')
            for fr2 in frames[i + 1:i + 8]:
                if fr2['type'] == 0x10 and fr2['func'] == 0x30 and fr2['flow'][0] == fr['flow'][2]:
                    b = fr2['body1']
                    if len(b) == 5 and b[0] == 0x0F:
                        P.append((chal, int.from_bytes(b[1:5], 'big'), fr['txid'], fr2['txid'], fr['file']))
                    break
    uniq = []
    for p in P:
        if (p[0], p[1]) not in [(q[0], q[1]) for q in uniq]:
            uniq.append(p)
    print("challenge-response uniq pairs:", len(uniq), "raw pairs:", len(P))
    A.test_pairs(uniq)

    # extra: crc32-based relations
    if uniq:
        def be(x):
            return x.to_bytes(4, 'big')
        tests = {
            'crc32(chal_be)': lambda c, t: zlib.crc32(be(c)) & M32,
            'crc32(chal_le)': lambda c, t: zlib.crc32(be(c)[::-1]) & M32,
            'crc32(txid+chal)': lambda c, t: zlib.crc32(bytes([t]) + be(c)) & M32,
        }
        for name, fn in tests.items():
            xs = {fn(c, t) ^ r for c, r, t, *_ in uniq}
            ys = {fn(c, t) == r for c, r, t, *_ in uniq}
            print(name, "xor-const" if len(xs) == 1 else "", "eq" if all(ys) else "")


if __name__ == '__main__':
    main()
