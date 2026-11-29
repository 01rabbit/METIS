import sys
M=(1<<64)-1
perm=[31,23,48,46,43,37,12,14,57,44,24,4,55,16,8,56,62,27,63,26,25,59,21,17,51,39,61,3,41,11,47,33,54,38,58,9,35,7,29,19,34,2,60,0,40,22,50,5,13,32,36,30,1,20,18,6,45,10,42,28,52,53,15,49]
K=0x3d61108f81f034e3
s0=0x1e30cbb2d857f90b
c0=0x054a2fb1
def step(s):
    r=0
    for i in range(64): r|=((s>>i)&1)<<perm[i]
    return r^K
# affine map as (f(s)=L(s)^K) ; compose via function on basis
def apply(m,s):  # m=(cols,const)
    cols,c=m;r=c
    for i in range(64):
        if (s>>i)&1: r^=cols[i]
    return r
base=([1<<perm[i] for i in range(64)],K)
def comp(a,b): # a after b
    return ([apply(a,b[0][i])^a[1] for i in range(64)] if False else [apply((a[0],0),b[0][i]) for i in range(64)], apply(a,b[1]))
def power(m,n):
    res=([1<<i for i in range(64)],0)
    while n:
        if n&1: res=comp(m,res)
        m=comp(m,m);n>>=1
    return res
N=(1<<64)-1-c0
s=apply(power(base,N),s0)
print(hex(s))
ct=bytes.fromhex("b71bc3b9e1f21bcc5c14d50a0dfd229010235a21c9cdb19f6017e7d8cc77f87f7a1d48426d831bfc877730855489f7fb5709eae283deaca538086bafcc0a33202896b8b2639a55e27606c5ee756eba4fcfd8a962158ee959b28ac78f103265b1e4f2cf737808fd1f9f7a114b844550d017f4bebf0a1c36f319ec4b82295176dc6e7499125dbfcf1de0b68cffe8cce373b7898e906a0d05279e2328aa1dd2a5a0c1aefde95aebe40142dbb7d58e210fd0d203b95afbe7824639d1c0088e397a92ed37858f8b7ed1a97f189aad6bc46d0a75ccf2b7")[:0xd4]
G=0x9E3779B97F4A7C15;D=0xD1B54A32D192ED03;C1=0xBF58476D1CE4E5B9;C2=0x94D049BB133111EB
def mix(x):
    x=((x^(x>>30))*C1)&M;x=((x^(x>>27))*C2)&M;return x
out=b''
rot=((s<<29)|(s>>35))&M
for off in range(0,0xd4,8):
    k=off//8+1
    A=mix(((k*G)&M)^s);B=mix(((k*D)+rot)&M)
    ks=(A^(A>>31))^(B^(B>>31))
    for i in range(min(8,0xd4-off)):
        out+=bytes([((ks>>(8*i))&255)^ct[off+i]])
print(out.decode('utf8','replace'))
