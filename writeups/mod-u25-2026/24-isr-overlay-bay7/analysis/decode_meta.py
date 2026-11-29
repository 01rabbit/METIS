import pathlib, re, json, hashlib, hmac, collections, itertools

BASE = pathlib.Path('./.metis-state/work/ov')
REC = BASE / 'meta2' / '.metis-remote_22f2620a575547d7b914f7f44c0de2a2.recv'

# ---------- AES (encrypt only) ----------
SBOX = []
def _build_sbox():
    p = q = 1
    sbox = [0] * 256
    while True:
        p = p ^ ((p << 1) & 0xff) ^ (0x1b if p & 0x80 else 0)
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xff
        if q & 0x80: q ^= 0x09
        x = q ^ (((q << 1) | (q >> 7)) & 0xff) ^ (((q << 2) | (q >> 6)) & 0xff) ^ (((q << 3) | (q >> 5)) & 0xff) ^ (((q << 4) | (q >> 4)) & 0xff)
        sbox[p] = x ^ 0x63
        if p == 1: break
    sbox[0] = 0x63
    return sbox
SBOX = _build_sbox()

def xtime(a):
    a <<= 1
    return (a ^ 0x11b) & 0xff if a & 0x100 else a

def mul(a, b):
    r = 0
    while b:
        if b & 1: r ^= a
        a = xtime(a); b >>= 1
    return r

def expand_key(key):
    nk = len(key) // 4; nr = nk + 6
    w = [list(key[4*i:4*i+4]) for i in range(nk)]
    rcon = 1
    for i in range(nk, 4 * (nr + 1)):
        t = list(w[i-1])
        if i % nk == 0:
            t = t[1:] + t[:1]
            t = [SBOX[b] for b in t]
            t[0] ^= rcon
            rcon = xtime(rcon)
        elif nk > 6 and i % nk == 4:
            t = [SBOX[b] for b in t]
        w.append([w[i-nk][j] ^ t[j] for j in range(4)])
    return [sum(w[4*r:4*r+4], []) for r in range(nr + 1)], nr

def aes_block(rk, nr, block):
    s = [block[i] ^ rk[0][i] for i in range(16)]
    for rnd in range(1, nr + 1):
        s = [SBOX[b] for b in s]
        # shift rows (column-major state: index = col*4 + row)
        s = [s[(c*4 + r) % 16 if False else ((c + r) % 4) * 4 + r] for c in range(4) for r in range(4)]
        if rnd != nr:
            n = []
            for c in range(4):
                a = s[c*4:c*4+4]
                n += [mul(a[0],2)^mul(a[1],3)^a[2]^a[3], a[0]^mul(a[1],2)^mul(a[2],3)^a[3],
                      a[0]^a[1]^mul(a[2],2)^mul(a[3],3), mul(a[0],3)^a[1]^a[2]^mul(a[3],2)]
            s = n
        s = [s[i] ^ rk[rnd][i] for i in range(16)]
    return bytes(s)

def aes_enc(key, block):
    rk, nr = expand_key(key)
    return aes_block(rk, nr, block)

def ctr_xor(key, counter16, data):
    rk, nr = expand_key(key)
    out = bytearray(); ctr = int.from_bytes(counter16, 'big')
    for i in range(0, len(data), 16):
        ks = aes_block(rk, nr, (ctr & ((1 << 128) - 1)).to_bytes(16, 'big'))
        blk = data[i:i+16]
        out += bytes(a ^ b for a, b in zip(blk, ks))
        ctr += 1
    return bytes(out)

# ---------- GHASH / GCM ----------
def gmul(x, y):
    z = 0; v = y
    for i in range(127, -1, -1):
        if (x >> i) & 1: z ^= v
        if v & 1: v = (v >> 1) ^ (0xE1 << 120)
        else: v >>= 1
    return z

def ghash(h, data):
    x = 0
    for i in range(0, len(data), 16):
        blk = data[i:i+16].ljust(16, b'\x00')
        x = gmul(x ^ int.from_bytes(blk, 'big'), h)
    return x

def gcm_decrypt(key, iv, sealed):
    h = int.from_bytes(aes_enc(key, b'\x00' * 16), 'big')
    if len(iv) == 12:
        j0 = int.from_bytes(iv + b'\x00\x00\x00\x01', 'big')
    else:
        lenblk = (0).to_bytes(8, 'big') + (len(iv) * 8).to_bytes(8, 'big')
        j0 = ghash(h, iv.ljust((len(iv) + 15) // 16 * 16, b'\x00') + lenblk)
    ct, tag = sealed[:-16], sealed[-16:]
    s = ghash(h, ct.ljust((len(ct) + 15) // 16 * 16, b'\x00') + (0).to_bytes(8, 'big') + (len(ct) * 8).to_bytes(8, 'big'))
    ej0 = int.from_bytes(aes_enc(key, j0.to_bytes(16, 'big')), 'big')
    expect = (s ^ ej0).to_bytes(16, 'big')
    ok = expect == tag
    inc = (j0 & ~0xffffffff) | (((j0 & 0xffffffff) + 1) & 0xffffffff)
    pt = ctr_xor(key, inc.to_bytes(16, 'big'), ct)
    return ok, pt

# ---------- load capture ----------
b = REC.read_bytes()
b = b[b.find(b'\r\n\r\n') + 4:]
k = 0; frames = []
while k + 2 <= len(b):
    op = b[k] & 0x0f; ln = b[k+1] & 0x7f; j = k + 2
    if ln == 126: ln = int.from_bytes(b[j:j+2], 'big'); j += 2
    elif ln == 127: ln = int.from_bytes(b[j:j+8], 'big'); j += 8
    if j + ln > len(b): break
    frames.append(b[j:j+ln]); k = j + ln
hello = json.loads(frames[0].decode())
session = hello['session']
print('session', session)

recs = []
for p in frames[1:]:
    for off in range(0, len(p) - 11):
        if p[off:off+3] == b'\x01\x0a\x00' and off >= 28:
            r = p[off:off+13]
            if len(r) < 12: continue
            recs.append((int.from_bytes(r[4:8], 'big'), r[3], int.from_bytes(r[8:10], 'big'), int.from_bytes(r[10:12], 'big')))
print('records', len(recs))
tss = collections.Counter(r[0] for r in recs)
print('ts', tss.most_common(3))
ts = tss.most_common(1)[0][0]

per_id = collections.defaultdict(collections.Counter)
for t, idn, x, y in recs:
    if t != ts: continue
    per_id[idn][((x & 15) << 4) | (y & 15)] += 1
summary = {i: per_id[i].most_common(3) for i in sorted(per_id)}
print('ids', len(per_id), 'max id', max(per_id))
maj = {i: per_id[i].most_common(1)[0][0] for i in per_id}
print('majority bytes', ''.join(f'{i}:{maj[i]:02x}({per_id[i].most_common(1)[0][1]}/{sum(per_id[i].values())}) ' for i in sorted(per_id)))

# candidate messages: ids 0..63
N = max(per_id) + 1
stream = bytes(maj.get(i, 0) for i in range(N))
print('stream len', N, stream.hex())
json.dump({'session': session, 'ts': ts, 'stream': stream.hex(), 'N': N}, open(BASE / 'stream.json', 'w'))

# ---------- decrypt attempts ----------
from hashlib import sha256
buildFp = b'3fa9c7e14b8d02f6e5a1c93b7d4e0682'
CAL = b'b7e2c05139a4f8d6'
calvars = {'null': b'null', 'empty': b'', 'CAL': CAL}
infos = [b'overlay-exfil/v1', b'overlay-exfil', b'overlay-exfil/v1 ', b'st0601-klv', b'overlay-exfil/v2']

def hkdf(ikm, salt, info, L=32):
    prk = hmac.new(salt, ikm, sha256).digest()
    out = b''; t = b''; i = 1
    while len(out) < L:
        t = hmac.new(prk, t + info + bytes([i]), sha256).digest()
        out += t; i += 1
    return out[:L]

def package_inverse(stream_bytes):
    body, tail = stream_bytes[:-16], stream_bytes[-16:]
    k2 = bytes(a ^ b for a, b in zip(tail, sha256(body).digest()[:16]))
    sealed = ctr_xor(k2, b'\x00' * 16, body)
    return sealed

sealed_candidates = {'all': package_inverse(stream)}
for nm, sb in sealed_candidates.items():
    print('sealed', nm, len(sb), sb.hex())
    for cvn, cv in calvars.items():
        for info in infos:
            ikm = buildFp + session.encode() + str(ts).encode() + cv
            key = hkdf(ikm, b'st0601-klv', info, 32)
            iv = session.encode() + str(ts).encode()
            ok, pt = gcm_decrypt(key, iv, sb)
            if ok:
                print('TAG OK', cvn, info, pt)
            else:
                pass
print('done')
