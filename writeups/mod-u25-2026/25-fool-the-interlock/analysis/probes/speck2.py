import z3
M=0xffff
def rr(x,r): return z3.RotateRight(x,r)
def rl(x,r): return z3.RotateLeft(x,r)
def ks(K,rounds=22):
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(rounds-1):
        lv=z3.simplify((k[i]+rr(l[i],7))^z3.BitVecVal(i,16)); l.append(lv); k.append(z3.simplify(rl(k[i],2)^lv))
    return k
def enc(x,y,rk):
    for ki in rk: x=z3.simplify((rr(x,7)+y)^ki); y=z3.simplify(rl(y,2)^x)
    return x,y
def dec(x,y,rk):
    for ki in reversed(rk):
        y=rr(z3.simplify(y^x),2); x=z3.simplify((rl((x^ki),9)-y)&0xffff) if False else z3.simplify(rl(((x^ki)-y)&0xffff,7))
    return x,y
# verify dec in python
MASK=0xffff
def prr(x,r): return ((x>>r)|(x<<(16-r)))&MASK
def prl(x,r): return ((x<<r)|(x>>(16-r)))&MASK
def pks(K,rounds=22):
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(rounds-1):
        lv=((k[i]+prr(l[i],7))&MASK)^i; l.append(lv); k.append(prl(k[i],2)^lv)
    return k
def penc(x,y,rk):
    for ki in rk: x=((prr(x,7)+y)&MASK)^ki; y=prl(y,2)^x
    return x,y
def pdec(x,y,rk):
    for ki in reversed(rk):
        y=prr(y^x,2); x=prr(((x^ki)-y)&MASK,7)
    return x,y
rk=pks([0x0100,0x0908,0x1110,0x1918]); import sys
assert penc(0x6574,0x694c,rk)==(0xa868,0x42f2)
T=[(0x11223344,0x7c789564),(0xa5a5f00d,0xd8468f29),(0xcafe0001,0xabf57a17),
   (0x6e2d9a47,0x8d69a822),(0x93c10f58,0x21253098),(0x2b7f44e3,0xe4d76d45)]
def sp(v): return (v>>16)&M, v&M
for order in ('hl',):
  for mode in ('enc',):
    s=z3.Solver(); s.set("timeout",270000)
    K=[z3.BitVec('k%d'%i,16) for i in range(4)]
    rkz=ks(K)
    for c,r in T[:3]:
        cx,cy=sp(c); rx,ry=sp(r)
        if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
        # cipher maps challenge->response as enc, or response->challenge (client decrypts) as dec
        if mode=='enc': ex,ey=enc(z3.BitVecVal(cx,16),z3.BitVecVal(cy,16),rkz); tx,ty=rx,ry
        else: ex,ey=enc(z3.BitVecVal(rx,16),z3.BitVecVal(ry,16),rkz); tx,ty=cx,cy
        s.add(ex==tx, ey==ty)
    res=s.check()
    print(order,mode,res)
    if res==z3.sat:
        m=s.model(); kv=[m[K[i]].as_long() for i in range(4)]
        rkp=pks(kv); allok=True
        for c,r in T:
            cx,cy=sp(c); rx,ry=sp(r)
            if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
            if mode=='enc': got=penc(cx,cy,rkp); exp=(rx,ry)
            else: got=penc(rx,ry,rkp); exp=(cx,cy)
            if got!=exp: allok=False
        print("  KEY",[hex(x) for x in kv],"verify_all6",allok)
        if allok: print("SOLVED", order, mode, [hex(x) for x in kv]); sys.exit(0)
