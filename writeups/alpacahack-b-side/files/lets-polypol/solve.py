import sys
P=(1<<130)-5
M=1<<128
T=b"admin=true"
def c(m): return int.from_bytes(m,'little')+(1<<(8*len(m)))
def clamped(r):
    return r < (1<<124) and all(((r>>(8*i))&0xf0)==0 for i in (3,7,11,15)) is False or False
def okr(r):
    if r>=1<<128: return False
    for i in (3,7,11,15):
        if (r>>(8*i))&0xf0: return False
    for i in (4,8,12):
        if (r>>(8*i))&3: return False
    return True
def forge(m1,m2,t1,t2):
    c1,c2,cT=c(m1),c(m2),c(T)
    inv=pow(c1-c2,-1,P)
    base=(t1-t2)%M
    for j in range(-5,6):
        d=base+j*M
        if not -P<d<P: continue
        r=d*inv%P
        if okr(r):
            s=(t1-c1*r%P)%M
            return ((cT*r%P+s)%M).to_bytes(16,'little').hex()
def rd():
    l=sys.stdin.readline()
    if not l: raise SystemExit("eof")
    return l.rstrip("\n")
def main():
    m1,m2=b"a",b"b"
    ts=[]
    for m in (m1,m2):
        sys.stdout.write(m.decode()+"\n");sys.stdout.flush()
        ts.append(int.from_bytes(bytes.fromhex(rd().split()[-1]),'little'))
    tag=forge(m1,m2,*ts)
    if tag is None: sys.stderr.write("RESULT:fail\n");return
    sys.stdout.write(tag+"\n");sys.stdout.flush()
    l=rd()
    if l.startswith("tag: "): l=l[5:]
    sys.stderr.write("RESULT:"+l+"\n")
if __name__=="__main__": main()
