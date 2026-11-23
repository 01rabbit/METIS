import sys, re
CH=b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz{}_"
def rl():
    l=sys.stdin.readline()
    if not l: raise EOFError
    return l.strip()
def rd(prefix):
    while True:
        l=rl()
        if prefix in l: return bytes.fromhex(l.rsplit(prefix+":",1)[1].strip())
iv=rd("iv(hex)"); ct=rd("ciphertext(hex)")
blocks=[ct[i:i+16] for i in range(0,len(ct),16)]
def enc(p):
    sys.stdout.write(p.hex()+"\n"); sys.stdout.flush()
    rd("iv(hex)"); return rd("ciphertext(hex)")
xor=lambda a,b: bytes(x^y for x,y in zip(a,b))
known=bytearray(b"FLAG IS:Alpaca{")  # msg positions 0..14
idx={(16*k)%39:k for k in range(39)}
for s in range(0,24):
    # block starting at s covers s..s+15; new unknown at s+15 (if >=15)
    k=idx[s]; prev=iv if k==0 else blocks[k-1]
    pos=s+15
    
    base=bytes(known[s:s+15])
    for c in CH:
        if pos==38 and c!=ord("}"): continue
        p=base+bytes([c])
        if enc(xor(xor(p,prev),iv))==blocks[k]:
            known.append(c); break
    else: raise SystemExit("fail at %d"%s)
msg=bytes(known)
sys.stderr.write(msg[8:].decode()+"\n")
