# usage: metis remote pipe RUN latest -- python3 -I this.py   (stdlib + openssl CLI)
import sys, hashlib, re, subprocess
p = int.from_bytes(bytes.fromhex("FFFFFFFFFFFFFFFFC90FDAA22168C234C4C6628B80DC1CD129024E088A67CC74020BBEA63B139B22514A08798E3404DDEF9519B3CD3CB093FFFFFFFFFFFFFFFF"),"big")
h = pow(2, (p-1)//3, p)          # order 3 element
assert h != 1 and pow(h,3,p) == 1
def l2b(x): return x.to_bytes((x.bit_length()+7)//8,'big')
def dec(key, data):
    r = subprocess.run(["openssl","enc","-d","-aes-256-cbc","-K",hashlib.sha256(l2b(key)).hexdigest(),"-iv",data[:16].hex()],
                       input=data[16:],capture_output=True)
    if r.returncode: raise ValueError
    return r.stdout
buf = ""
while "gb = " not in buf:
    ch = sys.stdin.read(1)
    if not ch: break
    buf += ch
print(h, flush=True)
rest = sys.stdin.read()
data = bytes.fromhex(re.search(r"flag_enc = ([0-9a-f]+)", rest).group(1))
for k in (1, h, h*h % p):
    try:
        print(dec(k, data).decode(), file=sys.stderr); break
    except Exception: pass
