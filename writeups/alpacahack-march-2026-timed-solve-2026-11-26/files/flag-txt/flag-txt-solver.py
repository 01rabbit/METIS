"""Locate the flag in the 8 EiB virtual flag.txt via HTTP Range requests.

Usage: python3 -I flag-txt-solver.py http://HOST:PORT/flag.txt
Bytes before ⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/files/flag-txt/flag-txt-solver.py#1⟧ are '.', bytes after the flag are '!'.
"""
import sys
import urllib.request

FILE_SIZE = 0x7FFFFFFFFFFFFFFF
URL = sys.argv[1]


def read(start: int, length: int) -> bytes:
    req = urllib.request.Request(URL, headers={"Range": f"bytes={start}-{start + length - 1}"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read(length)


def first_non_dot() -> int:
    lo, hi = 8, FILE_SIZE - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if read(mid, 1) == b".":
            lo = mid + 1
        else:
            hi = mid
    return lo


offset = first_non_dot()
data = read(offset, 512)
print(hex(offset), data.rstrip(b"!").decode(errors="replace"))
