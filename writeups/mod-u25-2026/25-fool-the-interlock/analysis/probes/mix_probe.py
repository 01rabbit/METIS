P=[(0x5a17c0de,0x11223344,0x7c789564),(0x5a17c0de,0xa5a5f00d,0xd8468f29),(0x3c9e0b71,0xcafe0001,0xabf57a17),(0x3c9e0b71,0x6e2d9a47,0x8d69a822),(0xd24b6a05,0x93c10f58,0x21253098),(0xd24b6a05,0x2b7f44e3,0xe4d76d45)]
M=0xffffffff
def xs(x,a,b,c,form):
    if form==0:
        x^=(x<<a)&M;x^=x>>b;x^=(x<<c)&M
    else:
        x^=x>>a;x^=(x<<b)&M;x^=x>>c
    return x&M
combos={
 'xor':lambda s,c:(s^c)&M,'add':lambda s,c:(s+c)&M,'sub':lambda s,c:(c-s)&M,
 'mul':lambda s,c:(s*c)&M,'c':lambda s,c:c,'s':lambda s,c:s,
 'xoradd':lambda s,c:((s^c)+s)&M,'addxor':lambda s,c:((s+c)^s)&M,
}
for name,fn in combos.items():
  for form in range(2):
   for a in range(1,32):
    for b in range(1,32):
     for c in range(1,32):
      if all(xs(fn(s,ch),a,b,c,form)==r for s,ch,r in P): print('XORSHIFT',name,form,a,b,c)

def wang(x):
 x=(x^61)^(x>>16);x=(x+(x<<3))&M;x^=x>>4;x=(x*0x27d4eb2d)&M;x^=x>>15;return x&M
def fmix(x):
 x^=x>>16;x=(x*0x85ebca6b)&M;x^=x>>13;x=(x*0xc2b2ae35)&M;x^=x>>16;return x&M
def split(x):
 x=(x+0x9e3779b9)&M;x=(x^(x>>16))*0x21f0aaad&M;x=(x^(x>>15))*0x735a2d97&M;return (x^(x>>15))&M
def lowbias(x):
 x^=x>>16;x=x*0x7feb352d&M;x^=x>>15;x=x*0x846ca68b&M;return (x^(x>>16))&M
for hname,h in [('wang',wang),('fmix',fmix),('split',split),('lowbias',lowbias)]:
 for name,fn in combos.items():
  if all(h(fn(s,c))==r for s,c,r in P): print('MIX',hname,name)
