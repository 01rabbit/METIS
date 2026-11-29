import hashlib
import itertools
from cryptography.hazmat.primitives.cmac import CMAC
from cryptography.hazmat.primitives.ciphers import algorithms

P=[(0x5a17c0de,0x11223344,0x7c789564),(0x5a17c0de,0xa5a5f00d,0xd8468f29),(0x3c9e0b71,0xcafe0001,0xabf57a17),(0x3c9e0b71,0x6e2d9a47,0x8d69a822),(0xd24b6a05,0x93c10f58,0x21253098),(0xd24b6a05,0x2b7f44e3,0xe4d76d45)]
materials=[b'ThetaMaint2026!',b'th3ta_s4fety_',b'⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/artifacts/probes/mac_probe.py#1⟧',b'ACP',b'']
for se,ce,re in itertools.product(('big','little'),repeat=3):
 for base in materials:
  for kd in ('pad','md5','sha256','session-repeat','md5-base-session','sha-base-session'):
   for order in ('c','sc','cs','csc','scc'):
    digs=[]
    for s,c,r in P:
     sb=s.to_bytes(4,se);cb=c.to_bytes(4,ce)
     msg={'c':cb,'sc':sb+cb,'cs':cb+sb,'csc':cb+sb+cb,'scc':sb+cb+cb}[order]
     if kd=='pad':key=base.ljust(16,b'\0')[:16]
     elif kd=='md5':key=hashlib.md5(base).digest()
     elif kd=='sha256':key=hashlib.sha256(base).digest()
     elif kd=='session-repeat':key=sb*4
     elif kd=='md5-base-session':key=hashlib.md5(base+sb).digest()
     else:key=hashlib.sha256(base+sb).digest()
     m=CMAC(algorithms.AES(key));m.update(msg);digs.append((m.finalize(),r.to_bytes(4,re)))
    for off in range(13):
     if all(d[off:off+4]==r for d,r in digs):print('MATCH',se,ce,re,base,kd,order,off)
