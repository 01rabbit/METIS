import zlib, hashlib, struct, itertools
# session nonce -> [(challenge, response)]
S = {
 0x5a17c0de: [(0x11223344,0x7c789564),(0xa5a5f00d,0xd8468f29)],
 0x3c9e0b71: [(0xcafe0001,0xabf57a17),(0x6e2d9a47,0x8d69a822)],
 0xd24b6a05: [(0x93c10f58,0x21253098),(0x2b7f44e3,0xe4d76d45)],
}
M=1<<32
def b4(x,e='big'): return x.to_bytes(4,e)
def ror32(x,r): return ((x>>r)|(x<<(32-r)))&0xffffffff
def rol32(x,r): return ((x<<r)|(x>>(32-r)))&0xffffffff

# --- Speck32/64 and Simon32/64 ---
def ror16(x,r): return ((x>>r)|(x<<(16-r)))&0xffff
def rol16(x,r): return ((x<<r)|(x>>(16-r)))&0xffff
def speck(pt,key):
    x,y=pt; k=list(key); rk=[k[0]]; l=k[1:]
    for i in range(21):
        ln=(rk[i]+ror16(l[0],7))&0xffff; ln^=i; rk.append(ln); l=l[1:]+[ln]
    for i in range(22):
        x=(ror16(x,7)+y)&0xffff; x^=rk[i]; y=rol16(y,2)^x
    return (x,y)
def speck_dec(ct,key):
    x,y=ct; k=list(key); rk=[k[0]]; l=k[1:]
    for i in range(21):
        ln=(rk[i]+ror16(l[0],7))&0xffff; ln^=i; rk.append(ln); l=l[1:]+[ln]
    for i in reversed(range(22)):
        y=ror16(y^x,2); x=rol16((x^rk[i]-y)&0xffff,7)
    return (x,y)
Z0=[1,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,0,1,1,0,0,0,0,1,1,1,0,0,1,1,0,1,1,1,1,1,0,1,0,0,0,1,0,0,1,0,1,0,1,1,0,0,0,0,1,1,1,0,0,1,1,0]
def simon(pt,key):
    x,y=pt; k=list(key)[::-1]  # k[0]=k0
    rk=k[:]
    for i in range(4,32):
        tmp=ror16(rk[i-1],3); tmp^=rk[i-3]; tmp^=ror16(tmp,1)
        rk.append((~rk[i-4])&0xffff ^ tmp ^ Z0[(i-4)%62] ^ 3)
    for i in range(32):
        tmp=x
        x=y ^ (rol16(x,1)&rol16(x,8)) ^ rol16(x,2) ^ rk[i]
        y=tmp
    return (x,y)
def words(b): return [int.from_bytes(b[i:i+2],'big') for i in range(0,8,2)]
def wordsle(b): return [int.from_bytes(b[i:i+2],'little') for i in range(0,8,2)]

def try_cipher(name,fn):
    for nonce,prs in S.items():
        keys={
          'n|n':b4(nonce)+b4(nonce),'n|0':b4(nonce)+b'\0'*4,'0|n':b'\0'*4+b4(nonce),
          'nle|nle':b4(nonce,'little')*2,'n|~n':b4(nonce)+b4(nonce^0xffffffff),
        }
        for kn,kb in keys.items():
            for wf,wl in (('be',words),('le',wordsle)):
                for cf in ('big','little'):
                    ok=0
                    for c,r in prs:
                        cb=b4(c,cf); x=int.from_bytes(cb[:2],cf); y=int.from_bytes(cb[2:],cf)
                        ex,ey=fn((x,y),wl(kb))
                        out=int.from_bytes(ex.to_bytes(2,cf)+ey.to_bytes(2,cf),cf) if False else None
                        rb=ex.to_bytes(2,'big')+ey.to_bytes(2,'big') if cf=='big' else ex.to_bytes(2,'little')+ey.to_bytes(2,'little')
                        if int.from_bytes(rb,cf)==r or int.from_bytes(rb,'big')==r: ok+=1
                    if ok: print('HIT',name,hex(nonce),kn,wf,cf,ok)
try_cipher('speck',speck); try_cipher('simon',simon)

# --- hash / crc keyed ---
hits=0
for nonce,prs in S.items():
    for c,r in prs:
        cands={}
        for e1 in ('big','little'):
          for e2 in ('big','little'):
            nb=b4(nonce,e1); cb=b4(c,e2)
            for order,msg in (('n|c',nb+cb),('c|n',cb+nb)):
                cands[f'crc32({order},{e1},{e2})']=zlib.crc32(msg)&0xffffffff
                cands[f'adler({order})']=zlib.adler32(msg)&0xffffffff
                for hn in ('md5','sha1','sha256'):
                    d=hashlib.new(hn,msg).digest()
                    cands[f'{hn}[:4]({order},{e1},{e2})']=int.from_bytes(d[:4],'big')
                    cands[f'{hn}[-4:]({order},{e1},{e2})']=int.from_bytes(d[-4:],'big')
                    cands[f'{hn}[:4]le({order},{e1},{e2})']=int.from_bytes(d[:4],'little')
                import hmac
                for hn in ('md5','sha1','sha256'):
                    d=hmac.new(nb,cb,hn).digest()
                    cands[f'hmac-{hn}(k=n)[:4]({e1},{e2})']=int.from_bytes(d[:4],'big')
                    d=hmac.new(cb,nb,hn).digest()
                    cands[f'hmac-{hn}(k=c)[:4]({e1},{e2})']=int.from_bytes(d[:4],'big')
        # arithmetic combos
        for rot in range(32):
            cands[f'c^rol(n,{rot})']=c^rol32(nonce,rot)
            cands[f'rol(c,{rot})^n']=rol32(c,rot)^nonce
            cands[f'(c+n)rol{rot}']=rol32((c+nonce)%M,rot)
            cands[f'(c*n)rol{rot}']=rol32((c*nonce)%M,rot)
        cands['c^n^rev']=c^int.from_bytes(b4(nonce)[::-1],'big')
        for k,v in cands.items():
            if v==r:
                print('HIT',hex(nonce),hex(c),k); hits+=1
print('keyed hits',hits)
