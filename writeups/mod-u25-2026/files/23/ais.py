import sys,math,glob,collections,datetime
def cs(s):
    x=0
    for ch in s: x^=ord(ch)
    return '%02X'%x
def bits(p):
    b=''
    for ch in p:
        v=ord(ch)-48
        if v>40: v-=8
        b+=format(v,'06b')
    return b
def u(b,s,n): return int(b[s:s+n],2)
def i(b,s,n):
    v=int(b[s:s+n],2)
    return v-(1<<n) if b[s]=='1' else v
recs=set(); bad=collections.Counter()
for f in sorted(glob.glob('ais_*.nmea')):
    for line in open(f):
        line=line.strip()
        if not line.startswith('\\'): bad['fmt']+=1; continue
        _,tag,sent=line.split('\\',2)
        tb,tc=tag.rsplit('*',1)
        if cs(tb)!=tc.upper(): bad['tagcs']+=1; continue
        body,sc=sent[1:].rsplit('*',1)
        if cs(body)!=sc.upper(): bad['nmeacs']+=1; continue
        kv=dict(p.split(':',1) for p in tb.split(','))
        t=int(kv['c'])
        fl=body.split(',')
        if fl[1]!='1' or fl[2]!='1': bad['frag']+=1; continue
        b=bits(fl[5])
        if len(b)<168: bad['len']+=1; continue
        if u(b,0,6)!=1: bad['type']+=1; continue
        mmsi=u(b,8,30); lon=i(b,61,28)/600000; lat=i(b,89,27)/600000
        if abs(lon)>180 or abs(lat)>90: bad['nopos']+=1; continue
        recs.add((mmsi,t,round(lat,6),round(lon,6)))
print(len(recs),dict(bad))
def nm(a,b):
    la1,lo1,la2,lo2=map(math.radians,(a[0],a[1],b[0],b[1]))
    h=math.sin((la2-la1)/2)**2+math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*3440.065*math.asin(math.sqrt(h))
by=collections.defaultdict(list)
for m,t,la,lo in recs: by[m].append((t,la,lo))
for m,L in by.items():
    L.sort()
    hits=[]
    for a,c in zip(L,L[1:]):
        dt=c[0]-a[0]
        if dt<=0:
            if (a[1],a[2])!=(c[1],c[2]): hits.append(('dt0',c))
            continue
        kn=nm(a[1:],c[1:])/(dt/3600)
        if kn>45: hits.append((round(kn,1),c))
    if hits: print(m,len(L),hits[:5])
