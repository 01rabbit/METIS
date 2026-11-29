P=[(0x5a17c0de,0x11223344,0x7c789564),(0x5a17c0de,0xa5a5f00d,0xd8468f29),(0x3c9e0b71,0xcafe0001,0xabf57a17),(0x3c9e0b71,0x6e2d9a47,0x8d69a822),(0xd24b6a05,0x93c10f58,0x21253098),(0xd24b6a05,0x2b7f44e3,0xe4d76d45)]
M=0xffff
def rol(x,n):return ((x<<n)|(x>>(16-n)))&M
def ror(x,n):return ((x>>n)|(x<<(16-n)))&M
def skey(k,r):
 l=[k[1],k[2],k[3]];ks=[k[0]]
 for i in range(r-1):
  z=((ks[i]+ror(l[i],7))&M)^i;l.append(z);ks.append(rol(ks[i],2)^z)
 return ks
def senc(x,y,ks):
 for k in ks:x=((ror(x,7)+y)&M)^k;y=rol(y,2)^x
 return x,y
def sdec(x,y,ks):
 for k in reversed(ks):y=ror(y^x,2);x=rol(((x^k)-y)&M,7)
 return x,y
Z=[int(c) for c in '11111010001001010110000111001101111101000100101011000011100110']
def simkey(k,r):
 k=list(k)
 for i in range(4,r):
  t=ror(k[i-1],3)^k[i-3];t^=ror(t,1);k.append(((~k[i-4])^t^Z[(i-4)%62]^3)&M)
 return k
def simenc(x,y,ks):
 for k in ks:x,y=(y^(rol(x,1)&rol(x,8))^rol(x,2)^k)&M,x
 return x,y
def simdec(x,y,ks):
 for k in reversed(ks):x,y=y,(x^(rol(y,1)&rol(y,8))^rol(y,2)^k)&M
 return x,y
patterns=[lambda h,l:(h,l,h,l),lambda h,l:(l,h,l,h),lambda h,l:(h,h,l,l),lambda h,l:(l,l,h,h),lambda h,l:(h,l,l,h),lambda h,l:(l,h,h,l),lambda h,l:(h^l,h,l,h^l),lambda h,l:(h,l,0,0),lambda h,l:(l,h,0,0)]
materials=[b'ThetaMaint2026!',b'th3ta_s4fety_',b'FLAG{th3ta_s4fety_',b'ACP',b'Theta']
for raw in materials:
 for endian in ('big','little'):
  ws=[int.from_bytes(raw[i:i+2].ljust(2,b'\0'),endian) for i in range(0,len(raw),2)]
  for a in ws:
   for b in ws:
    patterns += [lambda h,l,a=a,b=b:(h,l,a,b),lambda h,l,a=a,b=b:(a,b,h,l),lambda h,l,a=a,b=b:(h,a,l,b),lambda h,l,a=a,b=b:(a,h,b,l)]
  base=(raw.ljust(8,b'\0')[:8])
  bw=[int.from_bytes(base[i:i+2],endian) for i in range(0,8,2)]
  patterns += [lambda h,l,bw=bw:tuple((x^([h,l,h,l][i]))&M for i,x in enumerate(bw)),lambda h,l,bw=bw:tuple((x+([h,l,h,l][i]))&M for i,x in enumerate(bw))]
for cname,ksf,enc,dec,maxr in [('speck',skey,senc,sdec,32),('simon',simkey,simenc,simdec,40)]:
 for pi,pat in enumerate(patterns):
  for r in range(1,maxr+1):
   for order in range(2):
    for mode,crypt in [('enc',enc),('dec',dec)]:
     ok=True
     for s,c,out in P:
      h,l=s>>16,s&M;k=pat(h,l);ks=ksf(k,r)
      x,y=(c>>16,c&M) if order==0 else (c&M,c>>16)
      a,b=crypt(x,y,ks);got=(a<<16|b) if order==0 else (b<<16|a)
      if got!=out:ok=False;break
     if ok:print('MATCH',cname,pi,r,order,mode)
