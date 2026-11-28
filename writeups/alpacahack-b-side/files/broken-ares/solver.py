#!/usr/bin/env python3
# Broken ARES solver: stdin/stdout talk to the service. Needs `sage` on PATH for the math (fr.py beside this file).
import sys, os, json, subprocess, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
buf=b""
def rd_until(tok):
    global buf
    while tok not in buf:
        ch=os.read(0,4096)
        if not ch: raise EOFError(buf)
        buf+=ch
    i=buf.index(tok)+len(tok); out,buf=buf[:i],buf[i:]; return out
def send(s): os.write(1,s.encode())
def dec(ct):
    send("2\n"); rd_until(b"c: "); send(ct.hex()+"\n")
    l=rd_until(b"\n") if False else None
    rd_until(b"m: "); return int(rd_until(b"\n").strip())
head=rd_until(b"> ").decode()
enc=bytes.fromhex(head.split("enc_flag:")[1].split()[0])
iv,blocks=enc[:16],[enc[i:i+16] for i in range(16,len(enc),16)]
C=blocks[0]
# first dec call: prompt "> " already consumed
def dec2(ct,first=False):
    if not first: rd_until(b"> ")
    send("2\n"); rd_until(b"c: "); send(ct.hex()+"\n")
    rd_until(b"m: "); return int(rd_until(b"\n").strip())
mF=dec2(enc,True)
# flip bit 0 of first plaintext byte ('A'=0x41 has it set) => F' = F - 2^(8*(len-1)*... )
k=len(blocks); L=16*k
iv2=bytes([iv[0]^1])+iv[1:]
mB=dec2(iv2+b"".join(blocks))
a=1<<(8*(L-1))
ms={}
for r in (1,2,3,4):
    ms[r]=dec2(C+C*r)
d={"ms":ms,"a":a,"mF":mF,"mB":mB}
with tempfile.TemporaryDirectory() as t:
    p=os.path.join(t,"in.json"); json.dump(d,open(p,"w"))
    o=subprocess.run(["sage",os.path.join(HERE,"fr.py"),p],capture_output=True,text=True)
    sys.stderr.write(o.stderr)
    res=json.loads(o.stdout.strip().splitlines()[-1])
F=int(res["F"],16).to_bytes(L,"big")
i=F.find(b"}")
print(F[:i+1].decode(errors="replace"),file=sys.stderr)
rd_until(b"> "); send("0\n")
print("FLAG:",F[:i+1].decode(errors="replace"),flush=True)
