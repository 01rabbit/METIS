import itertools, struct

def ror(x,r,b=16): return ((x>>r)|(x<<(b-r)))&0xffff
def rol(x,r,b=16): return ((x<<r)|(x>>(b-r)))&0xffff

def speck_enc(pt, key):
    # pt: (x,y) 16-bit words ; key: list of 4 16-bit words
    x,y = pt
    k = list(key)
    rk = [k[0]]
    l = k[1:]
    for i in range(21):
        l_new = (rk[i] + ror(l[0],7)) & 0xffff
        l_new ^= i
        rk.append(l_new)
        l = l[1:] + [l_new]
    for i in range(22):
        x = (ror(x,7) + y) & 0xffff
        x ^= rk[i]
        y = rol(y,2) ^ x
    return (x,y)

pairs = [
 (0x11223344,0x7c789564),
 (0xa5a5f00d,0xd8468f29),
 (0xcafe0001,0xabf57a17),
 (0x6e2d9a47,0x8d69a822),
 (0x93c10f58,0x21253098),
 (0x2b7f44e3,0xe4d76d45),
]
nonces = [0x5a17c0de, 0x3c9e0b71, 0xd24b6a05]
pw = b"ThetaMaint2026!"
pwu = pw.ljust(8, b'\0')[:8]

def to_words(n, n16=4):
    # split into 16-bit words, various orders
    b = n.to_bytes(8,'big')
    return b

def test_key_64(keyint, order='be'):
    kb = keyint.to_bytes(8,'big')
    words = [int.from_bytes(kb[i:i+2],'big') for i in range(0,8,2)]
    ok=0
    for c,r in pairs:
        x = (c>>16)&0xffff; y=c&0xffff
        ex,ey = speck_enc((x,y), words)
        res = (ex<<16)|ey
        if res==r: ok+=1
    return ok

candidates = {}
# candidate keys: password-derived, nonce-derived combos
import hashlib
cands = []
cands.append(('pw64', int.from_bytes(pwu,'big')))
cands.append(('pw_sha256_first8', int.from_bytes(hashlib.sha256(pw).digest()[:8],'big')))
cands.append(('pw_md5', int.from_bytes(hashlib.md5(pw).digest()[:8],'big')))
for i,n in enumerate(nonces):
    cands.append((f'nonce{i}_rep', (n<<32)|n))
for i in range(3):
    for j in range(3):
        if i!=j:
            cands.append((f'nonce{i}{j}_cat', (nonces[i]<<32)|nonces[j]))
cands.append(('nonces_all3_pad0', (nonces[0]<<32)|(nonces[1]&0xffff0000)))

best=None
for name,kv in cands:
    for order in ('be',):
        score = test_key_64(kv&0xffffffffffffffff, order)
        if score>0:
            print('HIT', name, hex(kv), score)
        if best is None or score>best[0]:
            best=(score,name,kv)
print('best', best)
