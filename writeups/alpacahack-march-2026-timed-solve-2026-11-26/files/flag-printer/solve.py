"""Keep socat's -T5 inactivity timer alive by sending a byte every second.

Usage: python3 -I solve.py HOST PORT
"""
import socket
import sys
import time

host, port = sys.argv[1], int(sys.argv[2])
s = socket.create_connection((host, port))
s.settimeout(1.0)
buf = b""
deadline = time.time() + 120
while time.time() < deadline:
    try:
        chunk = s.recv(1024)
        if not chunk:
            break
        buf += chunk
        print(buf.decode(errors="replace"), flush=True)
        if b"}" in buf:
            break
    except socket.timeout:
        pass
    s.sendall(b"\n")
print("FINAL:", buf.decode(errors="replace"))
