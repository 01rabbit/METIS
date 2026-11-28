from math import gcd
from Crypto.Util.number import long_to_bytes
n=3824285698879494134357686342703215412032678268914632159283
e=65537
c=(1656365636000604753217345256743048680199241083598544856864, 2614329834823602692469489358488649157330691937097719404460)
fs=[60885988035082696101316833527,62810604250618858209102981029]
def mul(a,b,p): return ((a[0]*b[0]-a[1]*b[1])%p,(a[0]*b[1]+a[1]*b[0])%p)
def pw(a,k,p):
    r=(1,0)
    while k:
        if k&1:r=mul(r,a,p)
        a=mul(a,a,p);k>>=1
    return r
def inv(a,p):
    nm=(a[0]**2+a[1]**2)%p; ni=pow(nm,-1,p); return (a[0]*ni%p,-a[1]*ni%p)
res=[]
for p in fs:
    cc=(c[0]%p,c[1]%p)
    N=p+1 if p%4==3 else p-1
    print(p%4,gcd(e,N))
    d=pow(e,-1,N)
    z=pw(cc,d,p)
    # m=(z-1)/(i(z+1)) : (z-1)*inv(i*(z+1))
    num=((z[0]-1)%p,z[1]); w=((z[0]+1)%p,z[1]); iw=(-w[1]%p,w[0])
    mm=mul(num,inv(iw,p),p); print(mm); res.append(mm[0])
m=(res[0]*fs[1]*pow(fs[1],-1,fs[0])+res[1]*fs[0]*pow(fs[0],-1,fs[1]))%n; print(m)
