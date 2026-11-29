from collections import defaultdict
rows=[l.rstrip('\n').split('\t') for l in open('.metis-state/work/u25-25/t/frames.tsv')]
allf=[]
for r in rows:
    b=bytes.fromhex(r[-1])
    if len(b)<8 or b[0]!=0x5a or b[1]!=0xc3: continue
    allf.append(b)
def rb(x,n):
    r=0
    for i in range(n): r=(r<<1)|((x>>i)&1)
    return r
def crc_core(msg,poly,refin,refout):
    crc=0
    for by in msg:
        b=rb(by,8) if refin else by
        crc^= b<<8
        for _ in range(8):
            crc = ((crc<<1)^poly)&0xffff if crc&0x8000 else (crc<<1)&0xffff
    if refout: crc=rb(crc,16)
    return crc
# build same-length diff pairs from ALL frames (checksum is same func across types? test globally)
byL=defaultdict(list)
for b in allf: byL[len(b)].append(b)
# use type 0x10 frames primarily
def test(region_start):
    pairs=[]
    for L,fs in byL.items():
        fs=list({f for f in fs})
        for i in range(min(len(fs),40)):
            for j in range(i+1,min(len(fs),40)):
                a,b2=fs[i],fs[j]
                ma,mb=a[region_start:-2],b2[region_start:-2]
                if len(ma)!=len(mb): continue
                pairs.append((ma,mb,int.from_bytes(a[-2:],'big')^int.from_bytes(b2[-2:],'big')))
    if not pairs: return []
    good=[]
    for refin in (0,1):
      for refout in (0,1):
        for poly in range(1,0x10000):
            ok=True
            for ma,mb,dck in pairs[:60]:
                if crc_core(ma,poly,refin,refout)^crc_core(mb,poly,refin,refout)!=dck: ok=False;break
            if ok:
                # full check
                if all(crc_core(ma,poly,refin,refout)^crc_core(mb,poly,refin,refout)==dck for ma,mb,dck in pairs):
                    good.append((poly,refin,refout))
    return good
for rs in (0,2,4,6):
    g=test(rs)
    print('region_start',rs,'polys',g[:5],'count',len(g))
