import re
from math import isqrt
t=open('output.txt').read()
n,e,c=[int(x) for x in re.findall(r'= (\d+)',t)]
def cf(a,b):
    while b: q=a//b; yield q; a,b=b,a-q*b
h0,h1,k0,k1=0,1,1,0
for q in cf(e,n):
    h0,h1=h1,q*h1+h0; k0,k1=k1,q*k1+k0
    k,d=h1,k1
    if k and (e*d-1)%k==0:
        phi=(e*d-1)//k; s=n-phi+1; D=s*s-4*n
        if D>=0 and isqrt(D)**2==D:
            print('wiener',d.bit_length()); m=pow(c,d,n); print(m.to_bytes(200,'big').lstrip(b'\0')); break
else: print('no wiener')
