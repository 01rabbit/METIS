import sys,math
from math import isqrt,gcd
ns={}
exec(open(sys.argv[1]).read(),{},ns)
n,e,phi,fl=ns['n'],ns['e'],ns['phi'],ns['flag']
s=phi-n-1
D=isqrt(s*s-4*n);assert D*D==s*s-4*n
p=(s+D)//2;q=(s-D)//2;assert p*q==n
d=pow(e,-1,phi)
mp=int.from_bytes(fl,'big')
ph=(p-1)*(q-1)
x=e*d
print(gcd(x,ph),gcd(x,p-1),gcd(x,q-1))
g=gcd(x,ph)
if g==1:
    m=pow(mp,pow(x,-1,ph),n);print(m.to_bytes(80,'big').lstrip(b'\0'))
