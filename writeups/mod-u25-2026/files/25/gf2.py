pairs = [
 (0x11223344,0x7c789564),
 (0xa5a5f00d,0xd8468f29),
 (0xcafe0001,0xabf57a17),
 (0x6e2d9a47,0x8d69a822),
 (0x93c10f58,0x21253098),
 (0x2b7f44e3,0xe4d76d45),
]
c0,r0 = pairs[0]
ds = [c^c0 for c,r in pairs[1:]]
es = [r^r0 for c,r in pairs[1:]]
print('ds', [hex(x) for x in ds])
# Gaussian elimination over GF2 on ds to find dependency, track combination via augmented tracking
import itertools
n=len(ds)
# try all subsets to find XOR=0 subset (dependency)
found=False
for r in range(2,n+1):
    for combo in itertools.combinations(range(n), r):
        x=0
        for i in combo: x^=ds[i]
        if x==0:
            ex=0
            for i in combo: ex^=es[i]
            print('DEP: ds subset', combo, '-> XOR=0; corresponding es XOR =', hex(ex), 'LINEAR' if ex==0 else 'NONLINEAR (breaks GF2-affine hypothesis)')
            found=True
if not found:
    print('no small dependency found among', n, 'diffs (need more data to conclude)')
