from math import gcd
p=8751921425256563367579143227840921849402469143061750238936013324282215699146538047799233649294185141005855739102550788165605861428703197268970229186963997
e=65538
c=5947948986109551330433379864390441851954259789762156065124570979131577895849125770689468451948141963015046816934387597958310386264293643862965407787651953
g=gcd(e,p-1);print(g)
for q in (2,3,11,331): print(q,(p-1)%q==0,(p-1)%(q*q)==0)
import random
y=pow(c,pow(e//g,-1,(p-1)//g),p)
def trim(a):
    while a and a[-1]==0:a.pop()
    return a
def pmod(a,b):
    a=a[:];ib=pow(b[-1],-1,p)
    while len(a)>=len(b):
        f=a[-1]*ib%p;s=len(a)-len(b)
        for i in range(len(b)):a[s+i]=(a[s+i]-f*b[i])%p
        trim(a)
    return a
def mul(a,b,m):
    r=[0]*(len(a)+len(b)-1) if a and b else []
    for i,x in enumerate(a):
        for j,z in enumerate(b):r[i+j]=(r[i+j]+x*z)%p
    return pmod(trim(r),m)
def pw(a,n,m):
    r=[1];a=pmod(a,m)
    while n:
        if n&1:r=mul(r,a,m)
        a=mul(a,a,m);n>>=1
    return r
def pgcd(a,b):
    while b:a,b=b,pmod(a,b)
    ib=pow(a[-1],-1,p);return [x*ib%p for x in a]
def div(a,b):
    a=a[:];ib=pow(b[-1],-1,p);q=[0]*(len(a)-len(b)+1)
    while len(a)>=len(b):
        f=a[-1]*ib%p;s=len(a)-len(b);q[s]=f
        for i in range(len(b)):a[s+i]=(a[s+i]-f*b[i])%p
        trim(a)
        if not a:break
    return q
def roots(f):
    if len(f)==2:return [(-f[0])*pow(f[1],-1,p)%p]
    if len(f)<2:return []
    while True:
        a=random.randrange(p)
        h=pw([a,1],(p-1)//2,f);h=h[:]+[0]*(1-len(h)) if h else [0]
        h[0]=(h[0]-1)%p;trim(h)
        if not h:continue
        gg=pgcd(f,h)
        if 1<len(gg)<len(f):
            return roots(gg)+roots(div(f,gg))
f=[(-y)%p,0,0,0,0,0,1]
for r in roots(f):
    b=r.to_bytes(80,'big').lstrip(b'\0')
    print(b, pow(r,e,p)==c)
