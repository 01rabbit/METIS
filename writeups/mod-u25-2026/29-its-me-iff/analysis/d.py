import os,zipfile,json,re,hashlib,struct
from Crypto.Cipher import AES
z=zipfile.ZipFile(os.environ['METIS_TARGET'])
pc=z.read('dist/auth_capture.pcap');fe=json.loads(z.read('dist/flag.enc'))
d=0x00ea82b2c8d859ca886b2538b150bf17be03da649d55c389c2f85ac425ad3b4b
K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]
M=0xffffffff
rr=lambda x,n:((x>>n)|(x<<(32-n)))&M
def comp(H,blk):
    w=list(struct.unpack('>16I',blk))
    for i in range(16,64):
        s0=rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>3);s1=rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>10)
        w.append((w[i-16]+s0+w[i-7]+s1)&M)
    a,b,c,dd,e,f,g,h=H
    for i in range(64):
        S1=rr(e,6)^rr(e,11)^rr(e,25);ch=(e&f)^(~e&g&M);t1=(h+S1+ch+K[i]+w[i])&M
        S0=rr(a,2)^rr(a,13)^rr(a,22);mj=(a&b)^(a&c)^(b&c);t2=(S0+mj)&M
        h,g,f,e,dd,c,b,a=g,f,e,(dd+t1)&M,c,b,a,(t1+t2)&M
    return [(x+y)&M for x,y in zip(H,[a,b,c,dd,e,f,g,h])]
def pad(l):return b'\x80'+b'\0'*((55-l)%64)+struct.pack('>Q',l*8)
def ext(tag,total,add):
    H=list(struct.unpack('>8I',tag));m=add+pad(total+len(pad(total))+len(add))
    for i in range(0,len(m),64):H=comp(H,m[i:i+64])
    return struct.pack('>8I',*H)
assert ext(hashlib.sha256(b'k'*16+b'abc').digest(),19,b'xyz')==hashlib.sha256(b'k'*16+b'abc'+pad(19)+b'xyz').digest()
dec=json.JSONDecoder()
txt=pc.decode('latin1')
for m in re.finditer(r'\{"command"',txt):
    try:j,_=dec.raw_decode(txt[m.start():])
    except Exception:continue
    pass
for j in [{'command':'cmd=iff_handshake;id=7F3A;role=guest','tag':'bc6e401586a1ed3a27fd050a3350165df8d91ba1bb3ed8bf14c68733da582414','secret_len':20}]:
    c=j['command'].encode();t=bytes.fromhex(j['tag']);sl=j['secret_len']
    print(j['command'],j['tag'][:8],sl,len(t))
    if len(t)!=32:continue
    for sl in range(1,80):
     nt=ext(t,sl+len(c),b';role=master')
     key=hashlib.sha256(d.to_bytes(32,'big')+nt).digest()
     try:
         pt=AES.new(key,AES.MODE_GCM,nonce=bytes.fromhex(fe['nonce'])).decrypt_and_verify(bytes.fromhex(fe['ciphertext']),bytes.fromhex(fe['tag']))
         print("OK",sl,pt)
     except Exception as ex:pass
 