import sys, re
P=(1<<130)-5
M=b"A"*16
T=b"admin=true"
def rl(prefix):
    while True:
        l=sys.stdin.readline()
        if not l: raise SystemExit("eof")
        sys.stderr.write(l)
        i=l.find(prefix)
        if i>=0: return l[i+len(prefix):].strip()
def valid(r):
    if r>>128: return False
    b=r.to_bytes(16,'little')
    return all(b[i]&0xf0==0 for i in (3,7,11,15)) and all(b[i]&3==0 for i in (4,8,12))
def blk(m): return int.from_bytes(m+b"\x01","little")
def solve(s,tag):
    t=(int.from_bytes(bytes.fromhex(tag),"little")-s)%(1<<128)
    cm=blk(M); out=[]
    for k in range(4):
        acc=t+(k<<128)
        if acc>=P: continue
        r=acc*pow(cm,-1,P)%P
        if valid(r): out.append(r)
    return out
def main():
    s=int.from_bytes(bytes.fromhex(rl("s:")),"little")
    sys.stdout.write(M.decode()+"\n"); sys.stdout.flush()
    tag=rl("") if False else None
    # tag line is plain hex 32 chars
    while True:
        l=sys.stdin.readline(); sys.stderr.write(l)
        m=re.search(r"[0-9a-f]{32}",l)
        if m: tag=m.group(0); break
    rs=solve(s,tag); assert rs, "no r"
    r=rs[0]
    mine=((blk(T)*r%P)+s)%(1<<128)
    sys.stdout.write(mine.to_bytes(16,"little").hex()+"\n"); sys.stdout.flush()
    for l in sys.stdin: sys.stderr.write(l)
if __name__=="__main__": main()
