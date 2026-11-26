"""bloom pipe solver: `metis remote pipe RUN latest -- python3 -I bloom_pipe.py`.

Key bytes are in [1,255], so cipher[i] != flag[i] always. After enough samples,
flag[i] is the only byte value never seen at position i.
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


def main():
    p = Pipe()
    seen = None
    for n in range(1, 5000):
        send(b"\n")
        while True:
            line = p.readline(timeout=30.0)
            if not line.endswith(b"\n") and (p.eof or not line):
                log(f"EOF/timeout after {n} samples; last={line!r}")
                return 1
            if b"Encrypted flag:" in line:
                break
        c = bytes.fromhex(line.split(b":")[1].strip().decode())
        if seen is None:
            seen = [set() for _ in c]
        for i, b in enumerate(c):
            seen[i].add(b)
        if n % 250 == 0:
            log(f"n={n} min_seen={min(len(x) for x in seen)}")
        if all(len(x) == 255 for x in seen):
            flag = bytes((set(range(256)) - x).pop() for x in seen)
            log(n, "FLAG:", flag.decode(errors="replace"))
            return 0
    log("gave up after 5000 samples")
    return 1


if __name__ == "__main__":
    sys.exit(main())
