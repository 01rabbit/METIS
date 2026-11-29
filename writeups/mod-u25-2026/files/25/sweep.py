import os,sys,select,time
sys.path.insert(0,'/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-25/solo')
from acp2 import frame
LOG=open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-25/solo/log.txt','a')
def log(*a):
    s=' '.join(str(x) for x in a); print(s,file=sys.stderr,flush=True); LOG.write(s+'\n'); LOG.flush()
buf=bytearray()
def parse(buf):
    out=[]
    while True:
        i=buf.find(b'\x5a\xc3')
        if i<0:
            if len(buf)>1: del buf[:-1]
            break
        if i: del buf[:i]
        if len(buf)<6: break
        n=int.from_bytes(buf[4:6],'big'); size=8+n  # header6 + (len includes txid) n + crc2 ; total=n+8
        if len(buf)<size: break
        out.append(bytes(buf[:size])); del buf[:size]
    return out
def drain(t):
    res=[]; end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([0],[],[],0.08)
        if r:
            c=os.read(0,8192)
            if not c: break
            buf.extend(c)
            for f in parse(buf):
                n=int.from_bytes(f[4:6],'big')
                res.append(f)
    return res
def send(h,tag=''): os.write(1,h); log('>>',tag,h.hex())
def sr(h,tag,t=0.6):
    send(h,tag); return drain(t)
def wr_reg0b(txid,c0,c1,pres,flag):
    return frame(0x10,0x10,txid,[0x0b,c0,c1,pres,flag])
def rd_reg(txid,reg):
    return frame(0x10,0x01,txid,[reg])
def chal(txid):
    return frame(0x10,0x3f,txid,[0,0,0,0])
def resp(txid,val4):
    return frame(0x10,0x30,txid,[0x0f]+list(val4))

def read0b(txid):
    for f in sr(rd_reg(txid,0x0b),'read0b',0.5):
        if f[3]==0x81: return f[7:7+int.from_bytes(f[4:6],'big')][1:].hex()
    return '?'
def getchal(txid):
    for f in sr(chal(txid),'chal',0.5):
        if f[3]==0x3f: return f[7:].hex()[:-4]  # data after txid minus crc? parse properly
    return None
def b0status(txid,val4):
    r=sr(resp(txid,val4),'resp',0.6)
    for f in r:
        if f[3]==0xb0:
            n=int.from_bytes(f[4:6],'big'); data=f[7:6+n+1]  # bytes after txid, before crc
            return data.hex(), f.hex()
    return None,None

log('=== SWEEP flag/calib',time.strftime('%H:%M:%S'),'===')
log('baseline reg0b=',read0b(0x20))
GARB=bytes([0xde,0xad,0xbe,0xef])
# flag byte sweep, out-of-range pressure 0xff, calib kept 00 00
tx=0x30
for flag in [0x00,0x01,0x02,0x04,0x08,0x10,0x20,0x40,0x80,0xff]:
    sr(wr_reg0b(tx,0x00,0x00,0xff,flag),'WR flag=%02x'%flag,0.5); tx+=1
    rb=read0b(tx); tx+=1
    # fresh challenge then garbage response
    c=None
    for f in sr(chal(tx),'chal',0.5):
        if f[3]==0x3f: c=f.hex()
    tx+=1
    st,fh=b0status(tx,GARB); tx=(tx+1)&0xff or 0x30
    log('  flag=%02x readback=%s chal=%s b0data=%s | %s'%(flag,rb,c,st,fh))
# calib-record sweep with out-of-range pressure, flag 00
for c0,c1 in [(0x74,0x68),(0xff,0xff),(0x54,0x68)]:
    sr(wr_reg0b(tx,c0,c1,0xff,0x00),'WR calib=%02x%02x'%(c0,c1),0.5); tx+=1
    rb=read0b(tx); tx+=1
    for f in sr(chal(tx),'chal',0.5):
        if f[3]==0x3f: pass
    tx+=1
    st,fh=b0status(tx,GARB); tx+=1
    log('  calib=%02x%02x readback=%s b0data=%s | %s'%(c0,c1,rb,st,fh))
# restore normal pressure
sr(wr_reg0b(tx,0x00,0x00,0x19,0x00),'restore',0.5)
log('=== END SWEEP ===')
