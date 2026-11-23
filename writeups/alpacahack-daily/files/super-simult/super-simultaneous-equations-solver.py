import re,itertools,sys
src=open('/Users/makoto.sugita/personal/METIS/.metis-state/.metis-artifacts-tetr8tz0/01-00-chall.sage').read()
line=[l for l in src.splitlines() if l.startswith('polynomials')][0]
terms=line[line.index('[')+1:line.rindex(']')].split(', ')
M=2**64
idx=[(0,0),(0,1),(1,1),(0,2),(1,2),(2,2),(0,3),(1,3),(2,3),(3,3),(0,4),(1,4),(2,4),(3,4),(4,4)]
names={'x0^2':(0,0),'x0*x1':(0,1),'x1^2':(1,1),'x0*x2':(0,2),'x1*x2':(1,2),'x2^2':(2,2),'x0*x3':(0,3),'x1*x3':(1,3),'x2*x3':(2,3),'x3^2':(3,3),'x0*x4':(0,4),'x1*x4':(1,4),'x2*x4':(2,4),'x3*x4':(3,4),'x4^2':(4,4)}
polys=[]
for t in terms[:-1]:
    d={};c0=0
    for part in t.split(' + '):
        m=re.match(r'(\d+)\*(.*)',part)
        if m: d[names[m.group(2)]]=int(m.group(1))
        else: c0=int(part)
    polys.append((d,c0))
x0=(-18428328970297319045)%M
def ev(p,x,mod):
    d,c=p
    return (sum(v*x[i]*x[j] for (i,j),v in d.items())+c)%mod
level=[(x0%2,)]
sols=[[x0%2]]
cur=[]
for t in itertools.product(range(2),repeat=4): cur.append((x0%2,)+t)
def ok(x,k):
    return all(ev(p,x,2**k)==0 for p in polys)
cur=[x for x in cur if ok(x,1)]
for k in range(1,64):
    nxt=[]
    for x in cur:
        for t in itertools.product(range(2),repeat=4):
            y=(x0%2**(k+1),)+tuple(x[i+1]+(t[i]<<k) for i in range(4))
            if ok(y,k+1): nxt.append(y)
    cur=nxt
    if len(cur)>200000: print('blowup',k,len(cur));break
print(len(cur))
for x in cur:
    x=(x0,)+x[1:]
    if all(ev(p,x,M)==0 for p in polys):
        b=b"".join(v.to_bytes(8,'big') for v in x); print(b)
