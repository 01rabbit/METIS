import z3,sys
M=0xffff
# Simon32/64
Z0=[int(c) for c in "11111010001001010110000111001101111101000100101011000011100110"]
def prl(x,r): return ((x<<r)|(x>>(16-r)))&M
def pks(K):
    k=list(K); # K[0..3], k0 least sig (k[0] used first)
    for i in range(4,32):
        tmp=prl(k[i-1],-3 if False else (16-3))  # ror3
        tmp=((k[i-1]>>3)|(k[i-1]<<13))&M
        tmp^=k[i-3]
        tmp^=((tmp>>1)|(tmp<<15))&M
        kk=(~k[i-4])&M ^ tmp ^ Z0[(i-4)%62] ^ 3
        k.append(kk&M)
    return k
def penc(x,y,rk):
    for ki in rk:
        f=(prl(x,1)&prl(x,8))^prl(x,2)
        x,y=(y^f^ki)&M, x
    return x,y
def rr3(x): return ((x>>3)|(x<<13))&M
def rr1(x): return ((x>>1)|(x<<15))&M
def ks_z3(K):
    k=list(K)
    for i in range(4,32):
        t=z3.LShR(k[i-1],3)|(k[i-1]<<13)
        t=t^k[i-3]
        t=t^(z3.LShR(t,1)|(t<<15))
        kk=(~k[i-4])^t^z3.BitVecVal(Z0[(i-4)%62]^3,16)
        k.append(z3.simplify(kk))
    return k
def enc_z3(x,y,rk):
    for ki in rk:
        f=(z3.RotateLeft(x,1)&z3.RotateLeft(x,8))^z3.RotateLeft(x,2)
        x,y=z3.simplify(y^f^ki),x
    return x,y
T=[(0x11223344,0x7c789564),(0xa5a5f00d,0xd8468f29),(0xcafe0001,0xabf57a17),
   (0x6e2d9a47,0x8d69a822),(0x93c10f58,0x21253098),(0x2b7f44e3,0xe4d76d45)]
def sp(v): return (v>>16)&M,v&M
for order in ('hl','lh'):
  for mode in ('enc','dec'):
    s=z3.Solver(); s.set("timeout",65000)
    K=[z3.BitVec('k%d'%i,16) for i in range(4)]; rk=ks_z3(K)
    for c,r in T[:3]:
        cx,cy=sp(c); rx,ry=sp(r)
        if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
        a=(rx,ry) if mode=='dec' else (cx,cy); b=(cx,cy) if mode=='dec' else (rx,ry)
        ex,ey=enc_z3(z3.BitVecVal(a[0],16),z3.BitVecVal(a[1],16),rk)
        s.add(ex==b[0],ey==b[1])
    res=s.check(); print(order,mode,res); sys.stdout.flush()
    if res==z3.sat:
        m=s.model(); kv=[m[K[i]].as_long() for i in range(4)]; rkp=pks(kv); ok=True
        for c,r in T:
            cx,cy=sp(c); rx,ry=sp(r)
            if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
            a=(rx,ry) if mode=='dec' else (cx,cy); b=(cx,cy) if mode=='dec' else (rx,ry)
            if penc(a[0],a[1],rkp)!=b: ok=False
        print("KEY",[hex(x) for x in kv],"all6",ok)
        if ok: print("SOLVED_SIMON",order,mode,[hex(x) for x in kv]); sys.exit(0)
