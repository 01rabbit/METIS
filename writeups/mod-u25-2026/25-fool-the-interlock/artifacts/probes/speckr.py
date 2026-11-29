import z3,sys
M=0xffff
def prr(x,r): return ((x>>r)|(x<<(16-r)))&M
def prl(x,r): return ((x<<r)|(x>>(16-r)))&M
def pks(K,R):
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(R-1):
        lv=((k[i]+prr(l[i],7))&M)^i; l.append(lv); k.append(prl(k[i],2)^lv)
    return k
def penc(x,y,rk):
    for ki in rk: x=((prr(x,7)+y)&M)^ki; y=prl(y,2)^x
    return x,y
def ks(K,R):
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(R-1):
        lv=(k[i]+z3.RotateRight(l[i],7))^z3.BitVecVal(i,16); l.append(lv); k.append(z3.RotateLeft(k[i],2)^lv)
    return k
def enc(x,y,rk):
    for ki in rk: x=(z3.RotateRight(x,7)+y)^ki; y=z3.RotateLeft(y,2)^x
    return x,y
T=[(0x11223344,0x7c789564),(0xa5a5f00d,0xd8468f29),(0xcafe0001,0xabf57a17),
   (0x6e2d9a47,0x8d69a822),(0x93c10f58,0x21253098),(0x2b7f44e3,0xe4d76d45)]
def sp(v): return (v>>16)&M,v&M
for R in range(1,15):
  for order in ('hl','lh'):
    for mode in ('enc','dec'):
      s=z3.Solver(); s.set("timeout",8000)
      K=[z3.BitVec('k%d'%i,16) for i in range(4)]; rk=ks(K,R)
      for c,r in T[:4]:
          cx,cy=sp(c); rx,ry=sp(r)
          if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
          a,b=((rx,ry),(cx,cy)) if mode=='dec' else ((cx,cy),(rx,ry))
          ex,ey=enc(z3.BitVecVal(a[0],16),z3.BitVecVal(a[1],16),rk); s.add(ex==b[0],ey==b[1])
      res=s.check()
      if res==z3.sat:
          m=s.model(); kv=[m[K[i]].as_long() for i in range(4)]; rkp=pks(kv,R); ok=True
          for c,r in T:
              cx,cy=sp(c); rx,ry=sp(r)
              if order=='lh': cx,cy=cy,cx; rx,ry=ry,rx
              a,b=((rx,ry),(cx,cy)) if mode=='dec' else ((cx,cy),(rx,ry))
              if penc(a[0],a[1],rkp)!=b: ok=False
          print("R",R,order,mode,"SAT key",[hex(x) for x in kv],"all6",ok); sys.stdout.flush()
          if ok: print("SOLVED"); sys.exit(0)
      else:
          print("R",R,order,mode,res); sys.stdout.flush()
