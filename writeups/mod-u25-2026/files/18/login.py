import sys,os,time,select,re
def rd(t=2.0,until=b'maint> '):
    out=b'';end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([0],[],[],0.1)
        if r:
            d=os.read(0,65536)
            if not d:break
            out+=d
            if out.endswith(until):break
    return out.decode('latin1')
def cmd(c):
    os.write(1,(c+'\n').encode());o=rd();sys.stderr.write(f'> {c}\n{o}\n');return o
rd()
o=cmd('login');ch=int(re.search(r'challenge: ([0-9a-f]{8})',o).group(1),16)
cmd('login %08x'%(ch^0x5a6b7c8d))
cmd('status')
out=''
for i in range(0x14,0x40):
    o=cmd('setting %02x'%i)
    m=re.search(r'value: ([0-9a-f]+)',o)
    if not m: break
    out+=chr(int(m.group(1),16))
sys.stderr.write('PROT='+out+'\n')
