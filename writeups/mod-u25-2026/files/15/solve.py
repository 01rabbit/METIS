import sys,os,time,select
PASS=bytes.fromhex('7b2ec491')
def crc(d):
    c=0xffff
    for b in d:
        c^=b
        for _ in range(8): c=(c>>1)^0xa001 if c&1 else c>>1
    return c
def frame(seq,fn,pl):
    f=bytes([0xa5,seq,len(pl),fn])+pl
    return f+crc(f).to_bytes(2,'little')
buf=b''
def log(*a): sys.stderr.write(' '.join(map(str,a))+'\n');sys.stderr.flush()
def frames():
    global buf
    out=[]
    while True:
        i=buf.find(b'\xa5')
        if i<0: buf=b'';break
        buf=buf[i:]
        if len(buf)<4: break
        n=4+buf[2]+2
        if len(buf)<n: break
        out.append(buf[:n]);buf=buf[n:]
    return out
def pump(t):
    global buf
    r,_,_=select.select([0],[],[],t)
    if r:
        d=os.read(0,4096)
        if not d: raise SystemExit('closed')
        buf+=d
    return frames()
def transact(fn,pl,seq):
    # wait for a master->RTU response (0x80) to finish, then send in the gap
    end=time.time()+20
    while time.time()<end:
        for f in pump(0.2):
            log('bus',f.hex())
            if f[3]==0x80:
                time.sleep(0.05)
                req=frame(seq,fn,pl);os.write(1,req);log('sent',req.hex())
                t2=time.time()+3
                while time.time()<t2:
                    for g in pump(0.2):
                        log('bus',g.hex())
                        if g[1]==seq and g[3]==0x80: return g
                return None
    return None
seq=0xC0
lo,hi=0x0100,0x01FF
while lo<hi:
    mid=(lo+hi)//2
    r=transact(0x1D,PASS+lo.to_bytes(2,'little')+mid.to_bytes(2,'little'),seq);seq+=1
    log('LOCATE',hex(lo),hex(mid),r.hex() if r else None)
    if not r or r[4]!=0: log('bad');break
    if r[5]==1: hi=mid
    else: lo=mid+1
log('ADDR',hex(lo))
r=transact(0x1B,PASS+lo.to_bytes(2,'little'),seq)
log('PROT_READ',r.hex() if r else None, r[5:-2] if r else None)
