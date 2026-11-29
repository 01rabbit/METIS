import random,re
from math import gcd
src=open('life-bugs/life-is-probably-full-of-bugs/output.txt').read()
N,e,c=[int(re.search(k+r' = (\d+)',src).group(1)) for k in 'Nec']
class F(Exception):
    def __init__(s,g): s.g=g
def inv(a):
    g=gcd(int(a)%N,N)
    if g!=1: raise F(g)
    return pow(int(a),-1,N)
def add(P,Q):
    if P is None: return Q
    if Q is None: return P
    if P[0]==Q[0]:
        if (P[1]+Q[1])%N==0 and P[1]%N!=0 and False: return None
        l=3*P[0]*P[0]*inv(2*P[1])%N
    else: l=(Q[1]-P[1])*inv(Q[0]-P[0])%N
    x=(l*l-P[0]-Q[0])%N
    return (x,(l*(P[0]-x)-P[1])%N)
def mul(k,P):
    R=None
    while k:
        if k&1:R=add(R,P)
        P=add(P,P);k>>=1
    return R
for i in range(300):
    x=random.randrange(N);y=random.randrange(N)
    P=(x,y)
    try: mul(N,P)
    except F as f:
        g=f.g
        if 1<g<N:
            q=N//g;d=pow(e,-1,(g-1)*(q-1))
            print(i,g);print(bytes.fromhex('%x'%pow(c,d,N)));break
