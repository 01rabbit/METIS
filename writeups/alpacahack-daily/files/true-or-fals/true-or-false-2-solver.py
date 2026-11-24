"""true-or-false-2: recover a 44-bit secret in 17 boolean evals via timing.

Each eval leaks 3 bits: one through True/False and two through runtime.
The runtime comes from 3**(w(c)*K), where c is a 2-bit chunk of `a`.
CPython big-int squaring is Karatsuba (time ~ n**1.585), so the exponent goes
through w(c) = 202c - 61c^2 + 9c^3 (w = 0, 150, 232, 300), which makes the four
time levels roughly equally spaced.

Round plan (17 evals):
  0      baseline: chunk forced to 0, leaks bit 0
  1      calibration: chunk forced to 3, leaks bit 1
  2..15  data: chunk bits (2+3i, 3+3i) by time, bit 4+3i by bool
  16     spare: settles the most ambiguous chunk with an exact comparison

Usage: metis remote pipe RUN latest -- python3 -I true-or-false-2.py
Tuning: K below (time of the top level grows as K**1.585).
"""
import os
import sys
import time

K = 40000
IN = sys.stdin.buffer.fileno()
OUT = sys.stdout.buffer.fileno()
buf = b""


def read_until(token):
    global buf
    while token not in buf:
        chunk = os.read(IN, 4096)
        if not chunk:
            raise SystemExit("connection closed; got %r" % buf[-200:])
        buf += chunk
    head, _, buf = buf.partition(token)
    return head


def bit(j):
    return "((a>>%d)-((a>>%d)<<1))" % (j, j + 1)


def chunk(k):
    return "((a>>%d)-((a>>%d)<<2))" % (k, k + 2)


def weight(c):
    return "(202*%s-61*%s*%s+9*%s*%s*%s)" % ((c,) * 6)


def ask(code):
    os.write(OUT, code.encode() + b"\n")
    start = time.perf_counter()
    line = read_until(b"\n")
    elapsed = time.perf_counter() - start
    answer = line.strip().split()[-1].decode()
    if answer not in ("True", "False"):
        raise SystemExit("unexpected answer %r for %s" % (answer, code[:60]))
    return answer == "True", elapsed


def timed_query(chunk_expr, bit_index):
    return "3**(%s*%d)*0+%s==1" % (weight(chunk_expr), K, bit(bit_index))


def main():
    bits = {}
    read_until(b"Eval > ")
    b0, base = ask(timed_query("0", 0))
    bits[0] = int(b0)
    read_until(b"Eval > ")
    b1, top = ask(timed_query("3", 1))
    bits[1] = int(b1)
    span = top - base
    sys.stderr.write("base=%.3f top=%.3f\n" % (base, top))
    if span < 0.15:
        sys.stderr.write("warning: levels are close; raise K\n")

    chunks = {}
    margins = {}
    for i in range(14):
        k = 2 + 3 * i
        read_until(b"Eval > ")
        bv, t = ask(timed_query(chunk(k), k + 2))
        bits[k + 2] = int(bv)
        x = 3 * (t - base) / span
        c = min(3, max(0, round(x)))
        chunks[k] = c
        margins[k] = (x, abs(x - c))
        sys.stderr.write("chunk@%d t=%.3f x=%.2f -> %d\n" % (k, t, x, c))

    # Spare eval: the chunk whose level was closest to a threshold.
    k = max(margins, key=lambda key: margins[key][1])
    x = margins[k][0]
    low = min(2, max(0, int(x)))  # ambiguity between low and low+1
    read_until(b"Eval > ")
    above, _ = ask("%s>%d" % (chunk(k), low))
    fixed = low + 1 if above else low
    if fixed != chunks[k]:
        sys.stderr.write("spare fixed chunk@%d: %d -> %d\n" % (k, chunks[k], fixed))
    chunks[k] = fixed

    a = sum(v << j for j, v in bits.items())
    for k, c in chunks.items():
        a |= c << k
    read_until(b"Guess > ")
    os.write(OUT, b"%d\n" % a)
    rest = b""
    while True:
        part = os.read(IN, 4096)
        if not part:
            break
        rest += part
    text = (buf + rest).decode(errors="replace")
    sys.stderr.write("guess=%d\n%s\n" % (a, text.strip()))


if __name__ == "__main__":
    main()
