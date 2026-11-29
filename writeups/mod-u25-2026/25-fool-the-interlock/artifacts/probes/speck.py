import sys
MASK=0xffff
def rotr(x,r): return ((x>>r)|(x<<(16-r)))&MASK
def rotl(x,r): return ((x<<r)|(x>>(16-r)))&MASK
def keysched(K, rounds=22):  # K = [K0,K1,K2,K3] with K0 least significant
    a,b=7,2
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(rounds-1):
        lv=((k[i]+rotr(l[i],a))&MASK)^i
        l.append(lv)
        k.append(rotl(k[i],b)^lv)
    return k
def enc(x,y,rk):
    a,b=7,2
    for ki in rk:
        x=((rotr(x,a)+y)&MASK)^ki
        y=rotl(y,b)^x
    return x,y
# validate test vector: key words [K0..K3]=[0x0100,0x0908,0x1110,0x1918], pt (0x6574,0x694c)->ct(0xa868,0x42f2)
rk=keysched([0x0100,0x0908,0x1110,0x1918])
print("TESTVEC", "%04x %04x"%enc(0x6574,0x694c,rk), "expect a868 42f2")

triples=[(0x11223344,0x5a17c0de,0x7c789564),(0xa5a5f00d,0x5a17c0de,0xd8468f29),
         (0xcafe0001,0x3c9e0b71,0xabf57a17),(0x6e2d9a47,0x3c9e0b71,0x8d69a822),
         (0x93c10f58,0xd24b6a05,0x21253098),(0x2b7f44e3,0xd24b6a05,0xe4d76d45)]
try:
    import z3
except ImportError:
    print("NO_Z3"); sys.exit(0)
def rr(x,r): return z3.RotateRight(x,r)
def rl(x,r): return z3.RotateLeft(x,r)
def ksched_z3(K,rounds=22):
    a,b=7,2
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(rounds-1):
        lv=(k[i]+rr(l[i],a))^z3.BitVecVal(i,16)
        l.append(z3.simplify(lv)); k.append(z3.simplify(rl(k[i],b)^lv))
    return k
def enc_z3(x,y,rk):
    a,b=7,2
    for ki in rk:
        x=z3.simplify((rr(x,a)+y)^ki); y=z3.simplify(rl(y,b)^x)
    return x,y
def split(v): return (v>>16)&MASK, v&MASK
for order in ('hl','lh'):
    for usenonce in (None,'xor01','key'):
        s=z3.Solver()
        K=[z3.BitVec('k%d'%i,16) for i in range(4)]
        ok=True
        for c,n,r in triples:
            cx,cy=split(c); rx,ry=split(r)
            if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
            kk=list(K)
            if usenonce=='xor01':
                nx,ny=split(n); kk=[K[0]^z3.BitVecVal(ny,16),K[1]^z3.BitVecVal(nx,16),K[2],K[3]]
            rk=ksched_z3(kk)
            ex,ey=enc_z3(z3.BitVecVal(cx,16),z3.BitVecVal(cy,16),rk)
            s.add(ex==rx, ey==ry)
        res=s.check()
        if res==z3.sat:
            m=s.model(); kv=[m[K[i]].as_long() for i in range(4)]
            print("SAT order=%s nonce=%s key=%s"%(order,usenonce,[hex(x) for x in kv]))
            # verify
            allok=True
            for c,n,r in triples:
                cx,cy=split(c)
                if order=='lh': cx,cy=cy,cx
                kk=list(kv)
                rk=keysched(kk); ex,ey=enc(cx,cy,rk)
                got=(ex<<16)|ey if order=='hl' else (ey<<16)|ex
                if got!=r: allok=False
            print("  verify",allok)
        else:
            print("UNSAT order=%s nonce=%s"%(order,usenonce))
