import re,math,sys
def isprime(n):
    if n<2:return False
    for p in (2,3,5,7,11,13):
        if n%p==0:return n==p
    d=n-1;r=0
    while d%2==0:d//=2;r+=1
    for a in (2,3,5,7,11,13,17,19,23,29):
        x=pow(a,d,n)
        if x in(1,n-1):continue
        for _ in range(r-1):
            x=x*x%n
            if x==n-1:break
        else:return False
    return True
s=open('output.txt').read()
ys=[int(b) for a,b in re.findall(r'\((\d+), (\d+)\)',s)]
ds=[ys[i+3]-3*ys[i+2]+3*ys[i+1]-ys[i] for i in range(7)]
g=0
for d in ds:g=math.gcd(g,d)
g=abs(g);print(g.bit_length())
for k in range(1,100000):
    if g%k==0 and isprime(g//k) and (g//k).bit_length()==512:
        P=g//k;break
print(P)
# lagrange at 0 with x=1,2,3
from fractions import Fraction
xs=[1,2,3]
f0=0
for i in xs:
    n=1;d=1
    for j in xs:
        if i!=j:n*=-j;d*=i-j
    f0+=ys[i-1]*n*pow(d,-1,P)
f0%=P
print(f0.to_bytes(70,'big').lstrip(b'\0'))
