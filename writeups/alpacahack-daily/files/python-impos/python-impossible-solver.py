#!/usr/bin/env python3
# Solver for python-impossible.
# server.py reads "env> NAME=VALUE" and "arg> ARG", then runs chall.py with
# os.environ | {NAME: VALUE}. chall.py asserts n>0 and n<0 (impossible), but
# PYTHONOPTIMIZE=1 in the child environment strips asserts, so it prints FLAG.
import sys


def read_until(marker: bytes) -> bytes:
    buf = b""
    while marker not in buf:
        ch = sys.stdin.buffer.read(1)
        if not ch:
            return buf
        buf += ch
    return buf


read_until(b"env> ")
sys.stdout.write("PYTHONOPTIMIZE=1\n")
sys.stdout.flush()
read_until(b"arg> ")
sys.stdout.write("1\n")
sys.stdout.flush()

out = sys.stdin.buffer.read().decode(errors="replace")
for line in out.splitlines():
    line = line.strip()
    if line:
        sys.stderr.write(line + "\n")
