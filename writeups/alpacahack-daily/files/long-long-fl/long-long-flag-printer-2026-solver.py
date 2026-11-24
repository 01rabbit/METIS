"""Read the 1024-char flag fast by interrupting each `sleep i` with Ctrl-C.

The server runs under socat with a pty and controlling tty, so a \\x03 byte on
the connection sends SIGINT to the foreground process group. os.system()
ignores SIGINT in the Python parent while the child runs, so only `sleep` dies
and the next character is printed at once. We only send \\x03 when no new
character has arrived for a short while, so sleep has surely started.
"""
import os
import select
import sys

IN = sys.stdin.buffer.fileno()
OUT = sys.stdout.buffer.fileno()
QUIET = 0.2
SLOW_AFTER = 1000
SLOW_QUIET = 1.2

buf = b""
while True:
    n = len(buf.replace(b"\r", b"").replace(b"\n", b""))
    ready, _, _ = select.select([IN], [], [], SLOW_QUIET if n >= SLOW_AFTER else QUIET)
    if ready:
        chunk = os.read(IN, 4096)
        if not chunk:
            break
        buf += chunk
        text = buf.replace(b"\r", b"").replace(b"\n", b"").replace(b"^C", b"")
        if len(text) >= 1024 and text.endswith(b"}"):
            break
        continue
    os.write(OUT, b"\x03")

text = buf.replace(b"\r", b"").replace(b"\n", b"").replace(b"^C", b"")
sys.stderr.write(f"len={len(text)}\n")
start = text.find(b"Alpaca{")
end = text.find(b"}", start)
sys.stderr.write(text[start:end + 1].decode("latin-1") + "\n")
