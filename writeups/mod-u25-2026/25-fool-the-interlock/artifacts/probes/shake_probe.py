#!/usr/bin/env python3
import hashlib
import itertools

P=[(0x5a17c0de,0x11223344,0x51,0x7c789564),(0x5a17c0de,0xa5a5f00d,0x55,0xd8468f29),(0x3c9e0b71,0xcafe0001,0x59,0xabf57a17),(0x3c9e0b71,0x6e2d9a47,0x5d,0x8d69a822),(0xd24b6a05,0x93c10f58,0x61,0x21253098),(0xd24b6a05,0x2b7f44e3,0x65,0xe4d76d45)]
WORDS=[b"",b"ThetaMaint2026!",b"Theta",b"theta",b"th3ta_s4fety_",b"ACP",b"app",b"q8n3vx0d7kz2mb}"]

def forms(s,c,tx):
 out=[]
 for e in ("big","little"):
  sb=s.to_bytes(4,e);cb=c.to_bytes(4,e);tb=bytes((tx,));op=b"\x0f";w=bytes.fromhex("0b00002300")
  atoms=(sb,cb,tb,op,w)
  for n in range(1,5):
   for p in itertools.permutations(atoms,n):
    if cb in p:out.append(b"".join(p))
 return out

datasets=[forms(s,c,t) for s,c,t,_ in P]
for i in range(len(datasets[0])):
 for word in WORDS:
  for mode in ("prefix","suffix"):
   for alg in (hashlib.shake_128,hashlib.shake_256):
    ds=[]
    for row,msgs in zip(P,datasets):
     msg=(word+msgs[i]) if mode=="prefix" else (msgs[i]+word)
     ds.append((alg(msg).digest(64),row))
    for off in range(61):
     for e in ("big","little"):
      vals=[int.from_bytes(d[off:off+4],e) for d,_ in ds]
      for post in ("raw","xs","xc"):
       got=[v if post=="raw" else v^row[0] if post=="xs" else v^row[1] for v,(d,row) in zip(vals,ds)]
       if all(v==row[3] for v,(d,row) in zip(got,ds)):print("MATCH",i,word,mode,alg().name,off,e,post)
