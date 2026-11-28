# run with: sage fr.py in.json  -> prints JSON {"F":hex}
import sys, json
from sage.all import ZZ, Zmod, gcd as sgcd, PolynomialRing
d=json.load(open(sys.argv[1])); e=65537
def R(r): return (ZZ(2)**(128*r)-1)//(ZZ(2)**128-1)
m={int(k):ZZ(v) for k,v in d['ms'].items()}   # r -> m_r
Ds=[m[r]-m[1]*R(r)**e for r in sorted(m) if r>1]
g=ZZ(0)
for D in Ds: g=sgcd(g,D)
g=ZZ(g)
from sage.all import primes
for pr in primes(2,200000):
    while g%pr==0 and g.nbits()>1024: g//=pr
n=g
assert 1020<=n.nbits()<=1024, n.nbits()
print("n bits",n.nbits(),file=sys.stderr)
a=ZZ(d['a']); mF=ZZ(d['mF']); mB=ZZ(d['mB'])   # F' = F - a
import time; t=time.time()
from sage.all import ntl
ctx=ntl.ZZ_pContext(n)
def powlin(c):   # (x+c)^e as ZZ_pX via square-multiply
    base=ntl.ZZ_pX([c,1],ctx); r=ntl.ZZ_pX([1],ctx)
    for bit in bin(e)[2:]:
        r=r*r
        if bit=='1': r=r*base
    return r
f1=powlin(a)-ntl.ZZ_pX([mF],ctx)
f2=powlin(0)-ntl.ZZ_pX([mB],ctx)
print("built",time.time()-t,file=sys.stderr)
G=f2.gcd(f1) if hasattr(f2,'gcd') else ntl.ZZ_pX.xgcd(f2,f1)[0]
print("gcd deg",G.degree(),time.time()-t,file=sys.stderr)
co=G.list() if hasattr(G,'list') else [G[i] for i in range(G.degree()+1)]
lead=ZZ(co[-1]); c0=ZZ(co[0])
Fp=ZZ((-c0*pow(lead,-1,n))%n)
F=Fp+a
print(json.dumps({"F":hex(int(F)),"n":hex(int(n))}))
