"""Decimal float 101.0: send a different cohort member of 0.1dd (BID64 coefficient 10, exponent -2).

The hint prints 0.1dd as BID64 (exponent field 397 = -1 + 398, coefficient 1).
10 x 10^-2 compares equal but has a different bit pattern.
usage: metis remote pipe RUN latest -- python3 -I decimal-float-101-0.py
"""
import re, sys
hint = int(re.search(r"hint: ([0-9A-F]{16})", sys.stdin.readline()).group(1), 16)
exp = (hint >> 53) & 0x3FF
coef = hint & ((1 << 53) - 1)
sys.stdout.write(format(((exp - 1) << 53) | (coef * 10), "X") + "\n"); sys.stdout.flush()
sys.stderr.write(sys.stdin.read() + "\n")
