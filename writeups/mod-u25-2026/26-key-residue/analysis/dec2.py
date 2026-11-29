import re,struct,subprocess
from collections import defaultdict
W='./.metis-state/work/ctf26-26/'
raw=open(W+'.metis-added_capture.pcap','rb').read()
en='<' if raw[:4] in (b'\xd4\xc3\xb2\xa1',b'\x4d\x3c\xb2\xa1') else '>'
off=24; streams=defaultdict(dict)
while off+16<=len(raw):
    ts,us,incl,orig=struct.unpack_from(en+'IIII',raw,off); off+=16
    p=raw[off:off+incl]; off+=incl
    if len(p)<34 or struct.unpack_from('>H',p,12)[0]!=0x0800: continue
    ihl=(p[14]&15)*4
    if p[14+9]!=6: continue
    src=p[26:30]; dst=p[30:34]; t=14+ihl
    sp,dp,seq=struct.unpack_from('>HHI',p,t)
    pl=p[t+(p[t+12]>>4)*4:]
    if pl: streams[(src,sp,dst,dp)].setdefault(seq,pl)
print('streams',len(streams))
KEY='c8b26a61afd37d08f0170a068ec4a3d0dc1dd43ca1f0dab647924afc30504b7b'
NONCE50='04e40b6ecbc7a60498aee14b52a570803142c31457150d3b50101324a149b8a5'
for key,segs in streams.items():
    base=min(segs); buf=b''
    for s in sorted(segs,key=lambda x:(x-base)&0xffffffff): buf+=segs[s]
    print('stream',key[1],key[3],'bytes',len(buf),'head',buf[:8].hex())
    i=0;n=0
    while i+4<=len(buf):
        L=struct.unpack_from('>I',buf,i)[0]
        if L<16 or i+4+L>len(buf): print('stop',i,L); break
        ct=buf[i+4:i+4+L-16]
        open(W+'ct.bin','wb').write(ct)
        icb='04e40b6ecbc7a60498aee14b'+'00000002'
        out=subprocess.run(['openssl','enc','-aes-256-ctr','-d','-K',KEY,'-iv',icb,'-in',W+'ct.bin'],capture_output=True).stdout
        print('rec',n,'L',L,'pt',out.hex()[:300])
        i+=4+L;n+=1
