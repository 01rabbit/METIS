import os,sys,select,time
sys.path.insert(0,'/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-25')
from acp_cksum import cksum
LOG=open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-25/solo/log.txt','a')
def log(*a):
    s=' '.join(str(x) for x in a); print(s,file=sys.stderr,flush=True); LOG.write(s+'\n'); LOG.flush()
def fr(ty,op,payload,counter=0x00):
    body=bytes([0x5a,0xc3,ty,op])+len(payload).to_bytes(2,'big')+bytes(payload)+bytes([counter])
    return body+cksum(body)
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
        n=int.from_bytes(buf[4:6],'big'); size=9+n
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
                log('  FRAME ty=%02x op=%02x seq=%02x pl=%s tail=%s'%(f[2],f[3],f[6],f[6:6+n].hex(),f[6+n:].hex()))
                res.append(f)
    return res
def send(x,tag=''): os.write(1,x); log('>>',tag,x.hex())
def req_chal(seq):
    send(fr(0x10,0x3f,[seq,0,0,0,0]),'req 3f seq%02x'%seq); 
    for f in drain(0.6):
        if f[3]==0x3f: return f[7:10].hex()
    return None
def force(seq,val):
    send(fr(0x10,0x30,[seq,0x0f]+list(bytes.fromhex(val))),'0x30 seq%02x val=%s'%(seq,val))
    for f in drain(0.6):
        if f[3]==0xb0: return f[8:9].hex()  # pl=1(seq) at f[7], extra at f[8]
    return None
def poll(reg):
    send(fr(0x10,0x01,[0xc0+reg],counter=reg),'poll reg%02x'%reg)
    for f in drain(0.5):
        if f[3]==0x81: return f[8:11].hex()
    return None

log('=== SOLO arm-test',time.strftime('%H:%M:%S'),'===')
log('baseline reg0b=',poll(0x0b),'valve regs 0c/0d/0e/0f=',poll(0x0c),poll(0x0d),poll(0x0e),poll(0x0f))
send(fr(0x10,0x10,[0x50,0x0b,0xff,0xff,0xff]),'WRITE reg0b=FFFFFF (spoof sensorB out-of-range)'); drain(0.6)
log('after-write reg0b=',poll(0x0b))
c=req_chal(0x51); log('CHAL after arm=',c,'(nonzero => armed)')
e1=force(0x52,'deadbe'); log('RESULT armed+WRONG value extra=',e1)
c2=req_chal(0x53); log('CHAL2=',c2)
e2=force(0x54,c2 or '000000'); log('RESULT armed+ECHO-challenge extra=',e2)
log('valve after: 0c/0d/0e/0f=',poll(0x0c),poll(0x0d),poll(0x0e),poll(0x0f))
log('=== END arm-test ===')
