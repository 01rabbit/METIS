import sys, os, re
U=0x80000000; L=0x7fffffff; M=0x9908b0df
def untemper(y):
    y ^= y>>18
    y ^= (y<<15)&0xefc60000
    t=y
    for _ in range(5): t = y ^ ((t<<7)&0x9d2c5680)
    y=t
    t=y
    for _ in range(3): t = y ^ (t>>11)
    return t & 0xffffffff
def temper(y):
    y^=y>>11; y^=(y<<7)&0x9d2c5680; y^=(y<<15)&0xefc60000; y^=y>>18
    return y&0xffffffff
def ycalc(t):
    if t&U: t^=M; return ((t<<1)|1)&0xffffffff
    return (t<<1)&0xffffffff
def recover_past(outs):  # outs: outputs at positions 128..751
    x={128+j:untemper(o) for j,o in enumerate(outs)}
    past=[]
    for n in range(128):
        up=ycalc(x[n+624]^x[n+397])&U
        lo=ycalc(x[n+623]^x[n+396])&L
        past.append(temper(up|lo))
    return past
def forward(outs,k):
    x=[untemper(o) for o in outs]  # indices 128..
    while len(x)<624+k+1:
        n=len(x)-624  # x_new idx = 128+len(x); needs x[idx-624], x[idx-623], x[idx-227]
        a,b,c=x[n],x[n+1],x[n+397]
        y=(a&U)|(b&L)
        x.append(c^(y>>1)^(M if y&1 else 0))
    return [temper(v) for v in x]
def rd(prompt):
    buf=b""
    while not buf.endswith(prompt):
        c=os.read(0,65536)
        if not c: break
        buf+=c
    return buf.decode()
def send(s):
    sys.stdout.write(s); sys.stdout.flush()
def main():
    rd(b"> ")
    send("1\n"*624)
    got=""; 
    while len(re.findall(r"\[present\] (\d+)",got))<624:
        got+=rd(b"> ")
    outs=[int(v) for v in re.findall(r"\[present\] (\d+)",got)][:624]
    past=recover_past(outs)
    send("2\n")
    r=rd(b"omen > ")
    i=int(re.search(r"i = (\d+)",r).group(1))
    # outputs idx 128+624=752 -> list position 624 in forward list; skip i, take i-th
    f=forward(outs,i+2)
    send(f"{f[624+i]}\n")
    r=rd(b"past > ")
    j=int(re.findall(r"i = (\d+)",r)[-1])
    send(f"{past[j]}\n")
    rest=b""
    while True:
        c=os.read(0,65536)
        if not c: break
        rest+=c
    t=rest.decode()
    m=re.search(r"\S*\{.*\}",t)
    sys.stderr.write("RESULT:"+(m.group(0) if m else t.strip())+"\n")
main()
