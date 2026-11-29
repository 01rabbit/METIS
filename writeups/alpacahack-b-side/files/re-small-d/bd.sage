import sys
exec(open('re-small-d/re-small-d/output.txt').read())
long_to_bytes=lambda v: int(v).to_bytes((int(v).bit_length()+7)//8,'big')
m=int(sys.argv[1]); t=int(sys.argv[2])
X=2^276; Y=2^513
A=n+1
PR.<x,y>=PolynomialRing(ZZ)
f=1+x*(A+y)
mons=[]
# shifts: x^(i-k) f^k e^(m-k), y^j f^k e^(m-k)
polys=[]
for k in range(m+1):
    for i in range(k, m+1):
        polys.append(x^(i-k)*f^k*e^(m-k))
for k in range(m+1):
    for j in range(1,t+1):
        polys.append(y^j*f^k*e^(m-k))
monos=sorted(set(mm for p in polys for mm in p.monomials()), key=lambda u:(u.degree(),u.exponents()[0]))
B=matrix(ZZ,len(polys),len(monos))
for r,p in enumerate(polys):
    for c_,mm in enumerate(monos):
        B[r,c_]=p.monomial_coefficient(mm)*mm(X,Y)
# triangularise order: sort polys so matrix is nearly triangular; LLL anyway
B=B.LLL()
print("lll done",B.dimensions(),flush=True)
# reduce polys
red=[]
for r in range(B.nrows()):
    p=sum(B[r,c_]//monos[c_](X,Y)*monos[c_] for c_ in range(len(monos)))
    red.append(p)
# find roots: resultants of pairs
Pz.<z>=PolynomialRing(ZZ)
for a in range(min(8,len(red))):
  for b in range(a+1,min(8,len(red))):
    try:
        r=red[a].resultant(red[b],x)
        if r==0: continue
        r=Pz(r.subs(y=z)) if False else r
        rr=r.univariate_polynomial()
        for yr,_ in rr.roots():
            s=-yr
            disc=s*s-4*n
            if disc>=0 and disc.isqrt()^2==disc:
                pp=(s+disc.isqrt())//2; q=n//pp
                d=inverse_mod(e,(pp-1)*(q-1))
                print("p",pp,"d",d,long_to_bytes(int(pow(c,d,n))));sys.exit()
    except Exception as ex: pass
print("fail")
