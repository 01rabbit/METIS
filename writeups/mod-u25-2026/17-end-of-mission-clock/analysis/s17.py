import sys
d=open('himorogi.exe','rb').read()
# pe: rdata VA 0xa000 base 0x140000000; find section offsets
import struct
pe=struct.unpack_from('<I',d,0x3c)[0]; ns=struct.unpack_from('<H',d,pe+6)[0]; so=struct.unpack_from('<H',d,pe+20)[0]
secs=[]
for i in range(ns):
    o=pe+24+so+40*i; vs,va,rs,rp=struct.unpack_from('<IIII',d,o+8); secs.append((va,vs,rp))
def rd(va,n):
    for a,vs,rp in secs:
        if a<=va<a+vs: return d[rp+va-a:rp+va-a+n]
base=0
tab=list(rd(0xa520,64)); blob=rd(0xa440,0xd4)
s0=struct.unpack('<Q',rd(0x9000,8))[0]; c0=struct.unpack('<Q',rd(0x9008,8))[0]
M=(1<<64)-1; C=0x3d61108f81f034e3
def f(s):
    r=0
    for i in range(64): r|=((s>>i)&1)<<tab[i]
    return r^C
# affine pow via doubling on function composition using linear columns
def lin(s):
    r=0
    for i in range(64): r|=((s>>i)&1)<<tab[i]
    return r
def comp(A,B): # apply A then B ; A,B=(cols list,const)
    cA,kA=A; cB,kB=B
    def ap(X,v):
        cols,k=X; r=k
        for i in range(64):
            if (v>>i)&1: r^=cols[i]
        return r
    return ([ap(B,cA[i]^kA)^kB^ap(B,kA)^ap(B,kA) if False else 0 for i in range(0)],0)
# simpler: represent as (cols for linear part L, const k): f(v)=L v ^ k
def ap(X,v):
    L,k=X; r=k
    for i in range(64):
        if (v>>i)&1: r^=L[i]
    return r
def compose(A,B): # B after A
    LA,kA=A; LB,kB=B
    L=[ap((LB,0),LA[i]) for i in range(64)]
    k=ap((LB,kB),kA)
    return (L,k)
F=([1<<tab[i] for i in range(64)],C)
assert ap(F,0x123456789)==f(0x123456789)
N=M-c0
R=([1<<i for i in range(64)],0); P=F
while N:
    if N&1: R=compose(R,P)
    P=compose(P,P); N>>=1
s=ap(R,s0); print(hex(s))
def mix(x):
    x&=M; x=((x>>30)^x)*0xbf58476d1ce4e5b9&M; x=((x>>27)^x)*0x94d049bb133111eb&M; return x
out=bytearray()
for b in range(27):
    k=b+1
    u14=(k*(-0x2e4ab5cd2e6d12fd)+(((s<<29)|(s>>35))&M))&M
    u11=((k*(-0x61c8864680b583eb))&M)^s
    u11=mix(u11); u14=mix(u14)
    ks=((u11>>31)^u11^u14^(u14>>31))&M
    for j in range(8):
        i=8*b+j
        if i<0xd4: out.append(((ks>>(8*j))&0xff)^blob[i])
print(bytes(out))
