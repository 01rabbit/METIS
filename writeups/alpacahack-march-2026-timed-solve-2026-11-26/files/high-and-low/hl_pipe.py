"""high-and-low pipe solver: `metis remote pipe RUN latest -- python3 -I hl_pipe.py`.

Invert the tempering, rebuild the 624-word state, predict every round.
stdout -> service, service -> stdin. All logs go to stderr.
"""
import re
import select
import sys
import time

IN = sys.stdin.buffer
OUT = sys.stdout.buffer
FLAG_RE = re.compile(rb"Alpaca\{[^}\n]*\}")


def log(*args):
    print(*args, file=sys.stderr, flush=True)


def send(data):
    OUT.write(data)
    OUT.flush()


class Pipe:
    """Buffered reader over stdin with select timeouts. EOF sets self.eof."""

    def __init__(self):
        self.buf = b""
        self.eof = False

    def fill(self, timeout):
        if self.eof:
            return False
        r, _, _ = select.select([IN], [], [], timeout)
        if not r:
            return False
        chunk = IN.read1(65536)
        if not chunk:
            self.eof = True
            return False
        self.buf += chunk
        return True

    def recvuntil(self, marker, timeout=30.0):
        deadline = time.monotonic() + timeout
        while marker not in self.buf:
            left = deadline - time.monotonic()
            if self.eof or left <= 0:
                data, self.buf = self.buf, b""
                return data
            self.fill(left)
        i = self.buf.index(marker) + len(marker)
        data, self.buf = self.buf[:i], self.buf[i:]
        return data

    def readline(self, timeout=30.0):
        return self.recvuntil(b"\n", timeout)

    def drain(self, idle=10.0, total=60.0):
        """Read until EOF, idle timeout, or a complete flag is seen."""
        deadline = time.monotonic() + total
        while not self.eof and time.monotonic() < deadline:
            if FLAG_RE.search(self.buf):
                self.fill(0.5)
                break
            if not self.fill(min(idle, deadline - time.monotonic())):
                break
        data, self.buf = self.buf, b""
        return data


def report_flag(data):
    for m in FLAG_RE.findall(data):
        log("FLAG:", m.decode(errors="replace"))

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


def main():
    p = Pipe()
    rounds = N // 2
    send(b"h\n" * rounds)
    outs = []
    while len(outs) < N:
        line = p.readline(timeout=30.0)
        if not line.endswith(b"\n") and (p.eof or not line):
            log(f"connection closed early after {len(outs)} outputs; last={line!r}")
            return 1
        m = re.match(rb"(?:value|next): (\d+)", line)
        if m:
            outs.append(int(m.group(1)))
    log(f"collected {len(outs)} outputs; cloning state")
    clone = Clone([untemper(y) for y in outs])
    choices = []
    for _ in range(1200):
        v, nv = clone.next_value(), clone.next_value()
        choices.append(b"h\n" if v < nv else b"l\n")
    send(b"".join(choices))
    wins = losses = 0
    flag_seen = False
    while True:
        line = p.readline(timeout=20.0)
        if not line:
            break
        if b"you win" in line:
            wins += 1
        elif b"you lose" in line:
            losses += 1
        elif b"money" not in line and b"value" not in line and b"next" not in line:
            sys.stderr.write(line.decode(errors="replace"))
        if FLAG_RE.search(line):
            report_flag(line)
            flag_seen = True
            break
        if not line.endswith(b"\n"):
            break
    log(f"predicted rounds: wins={wins} losses={losses} flag_seen={flag_seen}")
    return 0 if flag_seen else 1


if __name__ == "__main__":
    sys.exit(main())
