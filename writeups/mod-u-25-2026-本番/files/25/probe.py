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
        if i:
            del buf[:i]
        if len(buf)<6: break
        n=int.from_bytes(buf[4:6],'big'); size=9+n
        if len(buf)<size: break
        out.append(bytes(buf[:size])); del buf[:size]
    return out
def drain(t):
    res=[]
    end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([0],[],[],0.08)
        if r:
            c=os.read(0,8192)
            if not c: break
            buf.extend(c)
            for f in parse(buf):
                n=int.from_bytes(f[4:6],'big')
                log('  FRAME ty=%02x op=%02x seq=%02x pl=%s tail=%s'%(f[2],f[3],f[6],f[6:6+n].hex(),f[6+n:].hex()),f.hex())
                res.append(f)
    return res
def send(x,tag=''):
    os.write(1,x); log('>>',tag,x.hex())
def req_chal(seq):
    send(fr(0x10,0x3f,[seq,0,0,0,0]),'req 3f seq%02x'%seq)
    r=drain(0.6)
    for f in r:
        if f[3]==0x3f:
            return f[7:7+3].hex()
    return None
def force(seq,val):
    send(fr(0x10,0x30,[seq,0x0f]+list(bytes.fromhex(val))),'0x30 seq%02x val=%s'%(seq,val))
    r=drain(0.6)
    for f in r:
        if f[3]==0xb0:
            return f[7:8].hex()  # extra byte after 1-byte payload
    return None

log('=== SOLO probe graded-vs-consume',time.strftime('%H:%M:%S'),'===')
c1=req_chal(0x51); log('CHAL1=',c1)
e_wrong=force(0x52,'deadbe'); log('RESULT step2 wrong-value extra=',e_wrong,'(grading=>02, consume=>06 if armed)')
e_second=force(0x52,'112233'); log('RESULT step3 second-0x30 extra=',e_second,'(expect 02, nonce consumed)')
c2=req_chal(0x51); log('CHAL2=',c2)
e_wrong2=force(0x52,'cafe00'); log('RESULT step5 wrong-value-again extra=',e_wrong2)
e_echo=force(0x52,c2 or '000000'); log('RESULT step6 echo-after-consumed extra=',e_echo)
c3=req_chal(0x51); log('CHAL3=',c3)
e_echo_fresh=force(0x52,c3 or '000000'); log('RESULT step8 echo-correct-fresh extra=',e_echo_fresh,'(if differs from wrong-value on fresh nonce => GRADED)')
log('=== END SOLO ===')
