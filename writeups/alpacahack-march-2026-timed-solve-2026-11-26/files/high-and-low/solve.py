"""high-and-low solver: invert the tempering, rebuild the 624-word state, predict every round.

Usage: python3 solve.py HOST PORT   (remote)
       python3 solve.py              [SERVER_PY]  (local)
"""
import re
import socket
import subprocess
import sys

N, M = 624, 397
MASK = 0xFFFFFFFF


def untemper(y):
    z = y ^ 0xDEADBEEF
    return ((z << 11) | (z >> 21)) & MASK


def temper(x):
    return ((x >> 11) | ((x << 21) & 0xFFFFF800)) ^ 0xDEADBEEF


class Clone:
    def __init__(self, state):
        self.state, self.p = list(state), 0

    def next_value(self):
        p, q, r = self.p, (self.p + 1) % N, (self.p + M) % N
        x = ((self.state[p] & 0x80000000) | (self.state[q] & 0x7FFFFFFF)) ^ self.state[r]
        self.state[p] = x
        self.p = q
        return temper(x)


def open_io():
    if len(sys.argv) == 3:
        s = socket.create_connection((sys.argv[1], int(sys.argv[2])))
        f = s.makefile("rwb")
        return f, f
    proc = subprocess.Popen([sys.executable, sys.argv[1] if len(sys.argv) == 2 else "server.py"], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    return proc.stdin, proc.stdout


def main():
    w, r = open_io()
    rounds = N // 2
    w.write(b"h\n" * rounds)
    w.flush()
    outs = []
    while len(outs) < N:
        line = r.readline()
        if not line:
            raise SystemExit("connection closed early")
        m = re.match(rb"(?:value|next): (\d+)", line)
        if m:
            outs.append(int(m.group(1)))
    clone = Clone([untemper(y) for y in outs])
    choices = []
    for _ in range(1200):
        v, nv = clone.next_value(), clone.next_value()
        choices.append(b"h\n" if v < nv else b"l\n")
    w.write(b"".join(choices))
    w.flush()
    wins = losses = 0
    for line in r:
        if b"you win" in line:
            wins += 1
        elif b"you lose" in line:
            losses += 1
        elif b"money" not in line and b"value" not in line and b"next" not in line:
            sys.stdout.write(line.decode(errors="replace"))
    print(f"predicted rounds: wins={wins} losses={losses}")


main()
