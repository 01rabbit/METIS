import sys,re
n=0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
buf=b""
while True:
    c=sys.stdin.buffer.readline()
    if not c: sys.exit(1)
    m=re.search(rb"[0-9a-f]{128}",c)
    if m: break
sig=m.group().decode()
r=int(sig[:64],16); s=int(sig[64:],16)
out=("%064x%064x"%(r,n-s))
sys.stdout.write(out+"\n"); sys.stdout.flush()
for l in sys.stdin.buffer:
    sys.stderr.write(l.decode(errors="replace"))
