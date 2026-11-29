"""ACP 2-byte checksum.
cksum = CRC-16/CCITT-FALSE (poly 0x1021, init 0xFFFF, MSB-first, xorout 0) over the frame
(5A C3 .. varying byte) with the seq byte (frame[6]) replaced by 0x00, XOR
seq(x) * x^(8*N + 13638) mod (x^16+x^12+x^5+1), N=len(frame_without_cksum).
Independent of type/op/direction/IP (src_ip,dst_ip ignored)."""
POLY = 0x11021
def _crc(d, c=0xFFFF):
    for b in d:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c
def _mulx(v, k):
    k %= 32767
    for _ in range(k):
        v <<= 1
        if v & 0x10000: v ^= POLY
    return v
_cache = {}
def _seqmap(N):
    if N not in _cache:
        e = _mulx(1, 8 * N + 13638)
        t = []
        for i in range(8):
            t.append(e); e = _mulx(e, 1)
        _cache[N] = t
    return _cache[N]
def cksum(frame, src_ip=None, dst_ip=None):
    f = bytearray(frame); N = len(f)
    s = f[6]; f[6] = 0
    r = _crc(bytes(f))
    t = _seqmap(N)
    for i in range(8):
        if s >> i & 1: r ^= t[i]
    return r.to_bytes(2, 'big')
if __name__ == '__main__':
    import collections
    bad = collections.Counter(); tot = collections.Counter()
    for l in open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-25/t/frames.tsv'):
        h = bytes.fromhex(l.split('\t')[6]); k = (h[2], h[3], len(h)); tot[k] += 1
        if cksum(h[:-2]) != h[-2:]: bad[k] += 1
    print('total', sum(tot.values()), 'errors', sum(bad.values()))
    for k in tot: print(k, tot[k], bad[k])
