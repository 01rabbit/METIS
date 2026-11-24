n=521;mask=(1<<n)-1
exp=bytes.fromhex("01dadc95cc4ad53980f0bfa25eb55bbea8590cc11c12f9922fd3783e0b4ba33846cd11520a0a3fb8b4905c996d")
def nxt(s):
    s^=s<<105&mask; s^=s>>53; s^=s<<0o521&mask; return s
# matrix as columns: col[i]=T(e_i); apply to vector v
cols=[nxt(1<<i) for i in range(n)]
def app(c,v):
    r=0;i=0
    while v:
        if v&1:r^=c[i]
        v>>=1;i+=1
    return r
def mul(a,b): return [app(a,x) for x in b]  # a∘b
def pw(c,e):
    r=[1<<i for i in range(n)]
    while e:
        if e&1:r=mul(c,r)
        c=mul(c,c);e>>=1
    return r
M=(1<<521)-1
assert pw(cols,M)==[1<<i for i in range(n)]
N=pow(521,521*521,M)
P=pw(cols,N)
s=app(P,521)
out=[]
for b in exp:
    out.append(b^(s&0xff)); s=nxt(s)
print(bytes(out))
