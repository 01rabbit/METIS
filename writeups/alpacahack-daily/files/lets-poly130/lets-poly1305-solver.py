import sys
P=(1<<130)-5
M=1<<128
def acc(r,m):
    r=int.from_bytes(r,'little')&0x0ffffffc0ffffffc0ffffffc0fffffff
    a=0
    for i in range(0,len(m),16):
        b=m[i:i+16]
        n=int.from_bytes(b+b'\x01','little')
        a=((a+n)*r)%P
    return a
def rl():
    while True:
        l=sys.stdin.buffer.readline()
        if not l: raise SystemExit("eof")
        return l.decode()
def readuntil(tok):
    buf=""
    while tok not in buf:
        c=sys.stdin.read(1)
        if not c: raise SystemExit("eof:"+buf)
        buf+=c
    return buf
b=readuntil("message: ")
r=bytes.fromhex(b.split("r: ")[1].split()[0])
m=b"a"
print(m.decode(),flush=True)
t=readuntil("tag: ")
tag=[x for x in t.split("\n") if len(x.strip().split()[-1:] and x.strip().split()[-1])==32 and all(c in "0123456789abcdef" for c in x.strip().split()[-1])][0].strip().split()[-1]
tm=int.from_bytes(bytes.fromhex(tag),'little')
s=(tm-acc(r,m))%M
tt=((acc(r,b"admin=true")+s)%M).to_bytes(16,'little').hex()
print(tt,flush=True)
sys.stderr.write(sys.stdin.read()+"\n")
