import subprocess
W='./.metis-state/work/ctf26-26/'
KEY='c8b26a61afd37d08f0170a068ec4a3d0dc1dd43ca1f0dab647924afc30504b7b'
icb='04e40b6ecbc7a60498aee14b'+'00000002'
ct=open(W+'ct.bin','rb').read()
pt=subprocess.run(['openssl','enc','-aes-256-ctr','-d','-K',KEY,'-iv',icb,'-in',W+'ct.bin'],capture_output=True).stdout
print('plain len',len(pt))
i=0
while i<len(pt):
    t=pt[i]; i+=1
    ln=0; sh=0
    while True:
        b=pt[i]; i+=1
        ln|=(b&0x7f)<<sh; sh+=7
        if not b&0x80: break
    v=pt[i:i+ln]; i+=ln
    if t==0x04:
        print('TYPE4 len',ln,'value',v.hex(), repr(v[:200]))
    elif t==0x01:
        print('name',v.decode(errors='replace'))
    else:
        print('type',t,'len',ln, v[:40].hex())
