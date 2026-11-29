import hashlib,hmac,itertools
P=[(0x5a17c0de,0x11223344,0x7c789564),(0x5a17c0de,0xa5a5f00d,0xd8468f29),(0x3c9e0b71,0xcafe0001,0xabf57a17),(0x3c9e0b71,0x6e2d9a47,0x8d69a822),(0xd24b6a05,0x93c10f58,0x21253098),(0xd24b6a05,0x2b7f44e3,0xe4d76d45)]
keys=[b'ThetaMaint2026!',b'th3ta_s4fety_',b'th3ta_s4fety',b'FLAG{th3ta_s4fety_',b'FLAG{th3ta_s4fety',b'Theta',b'theta',b'ACP',b'acp',b'isolation',b'kakuri']
hfs=[hashlib.md5,hashlib.sha1,hashlib.sha224,hashlib.sha256,hashlib.sha384,hashlib.sha512,hashlib.blake2s,hashlib.blake2b,hashlib.sha3_256,hashlib.sha3_512]
def forms(s,c):
 out=[]
 for sf in (f'{s:08x}',f'{s:08X}',str(s)):
  for cf in (f'{c:08x}',f'{c:08X}',str(c)):
   for sep in ('',':','|',',','-','_'):
    out += [(sf+sep+cf).encode(),(cf+sep+sf).encode()]
 out += [c.to_bytes(4,'big'),c.to_bytes(4,'little'),s.to_bytes(4,'big')+c.to_bytes(4,'big'),c.to_bytes(4,'big')+s.to_bytes(4,'big')]
 return out
count=len(forms(P[0][0],P[0][1]))
for key in keys:
 for hf in hfs:
  for mode in ('hmac','prefix','suffix'):
   for mi in range(count):
    digs=[]
    for s,c,r in P:
     msg=forms(s,c)[mi]
     if mode=='hmac':d=hmac.new(key,msg,hf).digest()
     elif mode=='prefix':d=hf(key+msg).digest()
     else:d=hf(msg+key).digest()
     digs.append((d,r))
    for off in range(len(digs[0][0])-3):
     for re in ('big','little'):
      if all(int.from_bytes(d[off:off+4],re)==r for d,r in digs):print('MATCH',key,hf().name,mode,mi,off,re,forms(P[0][0],P[0][1])[mi])
