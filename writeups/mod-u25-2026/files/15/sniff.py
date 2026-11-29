import sys,os,time,select
fd=sys.stdin.fileno();end=time.time()+float(sys.argv[1]);buf=b''
while time.time()<end:
    r,_,_=select.select([fd],[],[],0.5)
    if r:
        d=os.read(fd,4096)
        if not d: break
        sys.stderr.write(f"{time.time():.3f} {d.hex()}\n");sys.stderr.flush()
