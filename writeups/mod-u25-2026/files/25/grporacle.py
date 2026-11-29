from collections import defaultdict
rows=[l.rstrip('\n').split('\t') for l in open('.metis-state/work/u25-25/t/frames.tsv')]
grp=defaultdict(set)
for r in rows:
    b=bytes.fromhex(r[-1])
    if len(b)<8 or b[0]!=0x5a or b[1]!=0xc3: continue
    grp[(len(b),b[2],b[3])].add(b)
def feat(m):
    v=1
    for i,by in enumerate(m):
        for bit in range(8):
            if (by>>bit)&1: v|=1<<(1+i*8+bit)
    return v
def solveL(S):
    pa=[]
    for ob in range(16):
        piv={};inc=False
        for m,c in S:
            cur=feat(m);cy=(int.from_bytes(c,'big')>>ob)&1
            while cur:
                col=cur.bit_length()-1
                if col in piv: pr,py=piv[col];cur^=pr;cy^=py
                else: piv[col]=(cur,cy);break
            if cur==0 and cy: inc=True;break
        pa.append(None if inc else piv)
    return pa
def pred(pa,m):
    out=0
    for ob,piv in enumerate(pa):
        if piv is None:return None
        w=feat(m);acc=0
        while w:
            col=w.bit_length()-1
            if col in piv: pr,py=piv[col];w^=pr;acc^=py
            else: w^=(1<<col)
        out|=(acc&1)<<ob
    return out.to_bytes(2,'big')
# Leave-one-out on the big group 0x12/0x81 len14
big=[(b[:-2],b[-2:]) for b in grp[(14,0x12,0x81)]]
import random; random.seed(0)
miss=0; tested=0
for i in range(0,len(big),4):  # test subset
    te=big[i]; tr=big[:i]+big[i+1:]
    pa=solveL(tr)
    if any(p is None for p in pa): miss+=1; tested+=1; continue
    if pred(pa,te[0])!=te[1]: miss+=1
    tested+=1
print('0x12/0x81 LOO tested',tested,'miss',miss)
# Does the 0x12/0x81 affine map also predict the 0x12/0x90 and 0x10/0x10 groups? (same CRC?)
pa=solveL(big)
for k in [(14,0x12,0x90),(14,0x10,0x10),(14,0x10,0x30),(25,0x12,0xb0),(10,0x10,0x1)]:
    S=[(b[:-2],b[-2:]) for b in grp.get(k,[])]
    if not S: continue
    # only same msglen comparable
    bad=sum(1 for m,c in S if len(m)==len(big[0][0]) and pred(pa,m)!=c)
    n=sum(1 for m,c in S if len(m)==len(big[0][0]))
    print('predict',k,'with 0x81 map: bad',bad,'of',n)
