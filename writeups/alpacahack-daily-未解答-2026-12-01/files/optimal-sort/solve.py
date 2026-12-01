"""Pipe solver for optimal-sort: zero every element with swap(i, i - n) (negative index aliases i).

Ops are pipelined while the unzeroed suffix is long (a random suffix of 8+ is sorted with
probability <= 1/8!); the last 8 ops go one at a time and stop as soon as the server reports sorted.
"""
import re
import sys

inp = sys.stdin.buffer
out = sys.stdout


def line() -> str:
    data = inp.readline()
    if not data:
        sys.stderr.write("EOF\n")
        sys.exit(1)
    return data.decode(errors="replace")


def wait_sorted_lines(count: int) -> list[bool]:
    seen = []
    while len(seen) < count:
        text = line()
        if "is_sorted = " in text:
            seen.append("True" in text)
    return seen


while True:
    text = line()
    if "flag" in text.lower() or "Alpaca{" in text:
        sys.stderr.write(text)
        for rest in inp:
            sys.stderr.write(rest.decode(errors="replace"))
        break
    if "failed" in text:
        sys.stderr.write(text)
        break
    match = re.search(r"size = (\d+)", text)
    if not match:
        continue
    n = int(match.group(1))
    sys.stderr.write(f"round size {n}\n")
    tail = min(8, n)
    burst = n - tail
    if burst:
        out.write("".join(f"{i}\n{i - n}\n" for i in range(burst)))
        out.flush()
        if any(wait_sorted_lines(burst)):
            sys.stderr.write("round ended early inside the burst; aborting\n")
            sys.exit(1)
    for i in range(burst, n):
        out.write(f"{i}\n{i - n}\n")
        out.flush()
        if wait_sorted_lines(1)[0]:
            break
