import os,zipfile,json,bisect,statistics as st,hashlib,sys
from fpylll import IntegerMatrix,LLL,BKZ
z=zipfile.ZipFile(os.environ['METIS_TARGET'])
rd=lambda n:z.read('dist/'+n)
p=0xA9FB57DBA1EEA9BC3E660A909D838D726E3BF623D52620282013481D1F6E5377
a=0x7D5A0975FC2C3057EEF67530417AFFE7FB8055C126DC5C6CE94A4B44F330B5D9
b=0x26DC5C6CE94A4B44F330B5D9BBD77CBF958416295CF7E1CE6BCCDC18FF8C07B6
G=(0x8BD2AEB9CB7E57CB2C4B482FFC81B7AFB9DE27E1E3BD23C23A4453BD9ACE3262,0x547EF835C3DAC4FD97F8461A14611DC9C27745132DED8E545C1D54C72F046997)
n=0xA9FB57DBA1EEA9BC3E660A909D838D718C397AA3B561A6F7901E0E82974856A7
assert (G[1]**2-G[0]**3-a*G[0]-b)%p==0
def add(P,Q):
    if P is None:return Q
    if Q is None:return P
    if P[0]==Q[0]:
        if (P[1]+Q[1])%p==0:return None
        l=(3*P[0]**2+a)*pow(2*P[1],-1,p)%p
    else:l=(Q[1]-P[1])*pow(Q[0]-P[0],-1,p)%p
    x=(l*l-P[0]-Q[0])%p;return (x,(l*(P[0]-x)-P[1])%p)
def mul(k,P):
    R=None
    while k:
        if k&1:R=add(R,P)
        P=add(P,P);k>>=1
    return R
import base64
pem=rd('pubkey.pem').decode();der=base64.b64decode(''.join(pem.split('\n')[1:-2] if 'END' in pem.split('\n')[-2] else pem.split('\n')[1:-1]))
i=der.rfind(b'\x04\x8b') if False else len(der)-65
assert der[i]==4
Q=(int.from_bytes(der[i+1:i+33],'big'),int.from_bytes(der[i+33:],'big'))
assert (Q[1]**2-Q[0]**3-a*Q[0]-b)%p==0
D=[json.loads(l) for l in rd('intercept.jsonl').decode().splitlines()]
T=[json.loads(l) for l in rd('track.jsonl').decode().splitlines()]
tt=[t['ts'] for t in T];rr=[t['range_m'] for t in T]
def interp(x):
    i=min(max(bisect.bisect(tt,x),1),len(tt)-1)
    return rr[i-1]+(rr[i]-rr[i-1])*(x-tt[i-1])/(tt[i]-tt[i-1])
N=len(D)
S=[d['t_sign'] for d in D]
dh=[d['t_hash']-2*interp(d['ts'])/299792458*1e6 for d in D]
W=60
hb=[]
for i in range(N):
    w=sorted(dh[max(0,i-W):i+W]);q=len(w)//4;hb.append(st.mean(w[q:3*q]))
k0=st.median([S[i]/hb[i] for i in range(N)])
R=[S[i]-k0*hb[i] for i in range(N)]
order=sorted(range(N),key=lambda i:R[i])
def prep(i):
    d=D[i];ch=bytes.fromhex(d['msg']);r=int(d['r'],16);s=int(d['s'],16)
    h=int.from_bytes(hashlib.sha256(ch).digest(),'big')%n
    A=int.from_bytes(hashlib.sha512(b"IFF-NONCE-SALT/v1"+ch).digest(),'big')%n
    si=pow(s,-1,n);return r*si%n,(si*h-A)%n,r,s,h,A
def attempt(m,j):
    idx=order[:m];P=[prep(i) for i in idx]
    B=2**(256-j)
    M=IntegerMatrix(m+2,m+2)
    for x in range(m):
        M[x,x]=n*1
        M[m,x]=P[x][0]*1; M[m+1,x]=(P[x][1]-B//2)%n
    # scale
    K=1
    M2=IntegerMatrix(m+2,m+2)
    for x in range(m+2):
        for y in range(m+2):M2[x,y]=M[x,y]*(1 if y<m else 0)
    M2[m,m]=B//n+1 if False else 0
    # use scaling: multiply lattice cols by n//? -> use integer scale
    sc=n//B*1 if n//B>0 else 1
    M3=IntegerMatrix(m+2,m+2)
    for x in range(m):M3[x,x]=n*sc
    for x in range(m):
        M3[m,x]=P[x][0]*sc;M3[m+1,x]=((P[x][1]-B//2)%n)*sc
    M3[m,m]=1;M3[m+1,m+1]=n  # last col weight: row m+1 -> n(=B*sc approx)
    LLL.reduction(M3);BKZ.reduction(M3,BKZ.Param(block_size=20))
    for row in M3:
        if abs(row[m+1])==n:
            dd=(row[m]*(1 if row[m+1]>0 else -1))
            for cand in (dd%n,(-dd)%n):
                if cand and mul(cand,G)==Q:return cand
        # also try any row last coordinate small
    for row in M3:
        for cand in (row[m]%n,(-row[m])%n):
            if cand and mul(cand,G)==Q:return cand
    return None
for m in (50,70,90,120,160):
    for j in (3,4,5,6):
        r=attempt(m,j);print(m,j,r,flush=True)
        if r:
            print("D=%064x"%r);sys.exit()
