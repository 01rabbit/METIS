"""flag-printer pipe solver: `metis remote pipe RUN latest -- python3 -I fp_pipe.py`.

Keep socat's -T5 inactivity timer alive by sending a newline about every second
for up to ~70 s, echoing everything received to stderr.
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
    deadline = time.monotonic() + 70
    next_tick = time.monotonic()
    while time.monotonic() < deadline and not p.eof:
        now = time.monotonic()
        if now >= next_tick:
            send(b"\n")
            next_tick = now + 1.0
        before = len(p.buf)
        if p.fill(max(0.0, min(next_tick, deadline) - time.monotonic())):
            sys.stderr.buffer.write(p.buf[before:])
            sys.stderr.buffer.flush()
            if b"}" in p.buf:
                break
    log("\nFINAL:", p.buf.decode(errors="replace"), "eof" if p.eof else "")
    report_flag(p.buf)
    return 0 if FLAG_RE.search(p.buf) else 1


if __name__ == "__main__":
    sys.exit(main())
