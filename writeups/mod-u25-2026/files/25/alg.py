pairs = [
 (0x11223344,0x7c789564),
 (0xa5a5f00d,0xd8468f29),
 (0xcafe0001,0xabf57a17),
 (0x6e2d9a47,0x8d69a822),
 (0x93c10f58,0x21253098),
 (0x2b7f44e3,0xe4d76d45),
]
M = 1<<32

def egcd(a,b):
    if b==0: return (a,1,0)
    g,x,y = egcd(b,a%b)
    return (g,y,x-(a//b)*y)
def modinv(a,m):
    g,x,_=egcd(a,m)
    if g!=1: return None
    return x%m

# test r = a*c + b mod 2^32 using first two pairs, verify on rest
c0,r0 = pairs[0]; c1,r1=pairs[1]
dc = (c1-c0)%M
dr = (r1-r0)%M
inv = modinv(dc,M)
if inv:
    a = (dr*inv)%M
    b = (r0 - a*c0)%M
    ok=all(((a*c+b)%M)==r for c,r in pairs)
    print('affine mul test a,b=',hex(a),hex(b),'ok',ok)
else:
    print('dc not invertible', hex(dc))

# test r = c*a mod 2^32 (no add) using pair0
if pairs[0][0]!=0:
    a = (r0*modinv(c0,M))%M if modinv(c0,M) else None
    print('mul-only a', hex(a) if a else None, all(((a*c)%M)==r for c,r in pairs) if a else None)

# bytewise substitution: does same input byte value always map to a position-dependent output byte? check consistency
from collections import defaultdict
tables=[defaultdict(set) for _ in range(4)]
for c,r in pairs:
    cb=c.to_bytes(4,'big'); rb=r.to_bytes(4,'big')
    for i in range(4):
        tables[i][cb[i]].add(rb[i])
print('per-position byte determinism (same in-byte => same out-byte):')
for i,t in enumerate(tables):
    print(' pos',i, {hex(k):[hex(x) for x in v] for k,v in t.items()})

# nibble swap / byte reversal checks
def rev_bytes(x): return int.from_bytes(x.to_bytes(4,'big')[::-1],'big')
for c,r in pairs:
    print(hex(c), hex(r), 'c^r=',hex(c^r), 'rev(c)^r=',hex(rev_bytes(c)^r))
