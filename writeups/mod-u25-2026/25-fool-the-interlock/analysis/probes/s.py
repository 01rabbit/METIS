from z3 import *
T=[(0x11223344,0x5a17c0de,0x7c789564),(0xa5a5f00d,0x5a17c0de,0xd8468f29),(0xcafe0001,0x3c9e0b71,0xabf57a17),(0x6e2d9a47,0x3c9e0b71,0x8d69a822),(0x93c10f58,0xd24b6a05,0x21253098),(0x2b7f44e3,0xd24b6a05,0xe4d76d45)]
def rl(x,r):return RotateLeft(x,r)
def rr(x,r):return RotateRight(x,r)
def speck(x,y,K,rounds,a=7,b=2):
    k=list(K[:4]);l=k[1:];ks=[k[0]]
    for i in range(rounds-1):
        n=(ks[i]+rr(l[i],a))^BitVecVal(i,16)
        l.append(n^0 if False else (n))
        ks.append(rl(ks[i],b)^n)
    for i in range(rounds):
        x=(rr(x,a)+y)^ks[i]; y=rl(y,b)^x
    return x,y
def run(mode,order,useNonce):
    s=Solver();s.set("timeout",120000)
    K=[BitVec('k%d'%i,16) for i in range(4)]
    for c,n,r in T:
        inp=c
        if useNonce: K2=[K[0]^(n&0xffff),K[1]^(n>>16),K[2],K[3]]
        else: K2=K
        if order==0:x,y=inp>>16,inp&0xffff;t=(r>>16,r&0xffff)
        else:x,y=inp&0xffff,inp>>16;t=(r&0xffff,r>>16)
        X,Y=speck(BitVecVal(x,16),BitVecVal(y,16),K2,22)
        s.add(X==t[0],Y==t[1])
    print(mode,order,useNonce,s.check())
    if s.check()==sat:print(s.model())
for o in (0,1):
  for u in (0,1):run('speck',o,u)
