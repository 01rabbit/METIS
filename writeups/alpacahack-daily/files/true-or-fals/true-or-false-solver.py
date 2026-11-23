"""Ternary search for a in [0, 2**44) with 28 True/False/Error queries.

Each query `(a<m1)*(1/((a<m1)+(a>=m2)))` answers True when a < m1, False when
a >= m2, and raises ZeroDivisionError (printed as Error) when m1 <= a < m2.
3**28 > 2**44, so 28 queries pin a down exactly.
"""
import sys


def read_until(token):
    buf = ""
    while token not in buf:
        ch = sys.stdin.read(1)
        if not ch:
            raise EOFError(buf)
        buf += ch
    return buf


def ask(expr):
    read_until("Eval > ")
    sys.stdout.write(expr + "\n")
    sys.stdout.flush()
    line = sys.stdin.readline()
    for word in ("True", "False", "Error"):
        if word in line:
            return word
    raise ValueError(line)


lo, hi = 0, 2 ** 44
for _ in range(28):
    n = hi - lo
    third = -(-n // 3)
    m1 = min(lo + third, hi)
    m2 = min(m1 + third, hi)
    r = ask(f"(a<{m1})*(1/((a<{m1})+(a>={m2})))")
    if r == "True":
        hi = m1
    elif r == "Error":
        lo, hi = m1, m2
    else:
        lo = m2

read_until("Guess > ")
sys.stdout.write(f"{lo}\n")
sys.stdout.flush()
rest = sys.stdin.read()
sys.stderr.write(f"range=[{lo},{hi}) {rest}\n")
