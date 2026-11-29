import re,struct,sys
from collections import defaultdict
W='./.metis-state/work/ctf26-26/'
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
except Exception as e:
    print('NO_CRYPTO',e); sys.exit(0)
raw=open(W+'.metis-added_capture.pcap','rb').read()
magic=raw[:4]
en='<' if magic in (b'\xd4\xc3\xb2\xa1',b'\x4d\x3c\xb2\xa1') else '>'
off=24; streams=defaultdict(dict)
while off+16<=len(raw):
    ts,us,incl,orig=struct.unpack_from(en+'IIII',raw,off); off+=16
    p=raw[off:off+incl]; off+=incl
    if len(p)<34: continue
    et=struct.unpack_from('>H',p,12)[0]
    if et!=0x0800: continue
    ihl=(p[14]&15)*4; proto=p[14+9]
    if proto!=6: continue
    src=p[26:30]; dst=p[30:34]
    t=14+ihl
    sp,dp,seq=struct.unpack_from('>HHI',p,t)
    doff=(p[t+12]>>4)*4
    pl=p[t+doff:]
    if not pl: continue
    key=(src,sp,dst,dp)
    streams[key].setdefault(seq,pl)
print('streams',len(streams))
KEY=bytes.fromhex('c8b26a61afd37d08f0170a068ec4a3d0dc1dd43ca1f0dab647924afc30504b7b')
IV=bytes.fromhex('04e40b6ecbc7a60498aee14b')
aes=AESGCM(KEY)
for key,segs in streams.items():
    base=min(segs)
    buf=b''
    for s in sorted(segs,key=lambda x:(x-base)&0xffffffff):
        buf+=segs[s]
    print('stream',key,'bytes',len(buf))
    i=0; n=0
    while i+4<=len(buf):
        L=struct.unpack_from('>I',buf,i)[0]
        if L<16 or i+4+L>len(buf): print('stop at',i,'L',L); break
        ct=buf[i+4:i+4+L]
        try:
            pt=aes.decrypt(IV,ct,None)
            print('rec',n,'len',len(pt),'hex',pt.hex()[:400])
        except Exception as e:
            print('rec',n,'decrypt fail')
            break
        i+=4+L; n+=1
