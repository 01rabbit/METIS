import sys
iv0=p=None
tok=None
while True:
    l=sys.stdin.readline()
    if not l: break
    if l.startswith("[debug]"): iv0=bytes.fromhex(l.split()[1])
    if "login token:" in l: tok=l.split()[-1]
    if "help me>" in l or "Do you know" in l: break
P=b'{"name": "alpaca'; Q=b'{"name":  "llama'
iv=bytes(a^b^c for a,b,c in zip(iv0,P,Q))
sys.stdout.write(iv.hex()+"\n"); sys.stdout.flush()
for l in sys.stdin: sys.stderr.write(l)
