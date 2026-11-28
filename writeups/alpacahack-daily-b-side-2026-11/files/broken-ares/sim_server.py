import os, sys
from Crypto.Util.number import getStrongPrime
from Crypto.Cipher import AES
B=128
key=os.urandom(16); p=getStrongPrime(512); q=getStrongPrime(512); n=p*q; e=65537
d=pow(e,-1,(p-1)*(q-1))
FLAG=os.getenv("FLAG","⟦answer:alpacahack-daily-b-side-2026-11/files/broken-ares/sim_server.py#1⟧"%os.urandom(6).hex()).encode()
FLAG+=os.urandom(16+(16-len(FLAG)%16))
assert len(FLAG)<B
c=AES.new(key,AES.MODE_CBC,os.urandom(16))
print("enc_flag:",(c.iv+c.encrypt(FLAG)).hex(),flush=True)
print("1. Encrypt with ARES\n2. Decrypt with ARES",flush=True)
while True:
    ch=int(input('> '))
    if ch==2:
        x=bytes.fromhex(input('c: '))
        assert len(x)>16 and len(x)%16==0
        pt=AES.new(key,AES.MODE_CBC,x[:16]).decrypt(x[16:])
        print("m:",pow(int.from_bytes(pt,'big'),e,n),flush=True)
    elif ch==1: print("Broken feature",flush=True)
    else: break
