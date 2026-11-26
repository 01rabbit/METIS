"""Interactive solver for `metis remote pipe RUN latest -- python3 -I pipe_solve.py`.

stdin/stdout are the service. Logs go to stderr.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solve import predict  # noqa: E402


def read_until(token):
    buf = b""
    while token not in buf:
        c = sys.stdin.buffer.read(1)
        if not c:
            break
        buf += c
    return buf.decode(errors="replace")


def send(line):
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


read_until(b"> ")
send("1\n" * 623 + "1")
outs = []
while len(outs) < 624:
    chunk = read_until(b"> ")
    outs += [int(v) for v in re.findall(r"\[present #\d+\] (\d+)", chunk)]
send("2")
txt = read_until(b"omen > ")
i = int(re.search(r"i = (\d+)", txt).group(1))
guess = predict(outs, i)
print(f"i={i} guess={guess}", file=sys.stderr)
send(str(guess))
rest = sys.stdin.buffer.read().decode(errors="replace")
print(rest, file=sys.stderr)
