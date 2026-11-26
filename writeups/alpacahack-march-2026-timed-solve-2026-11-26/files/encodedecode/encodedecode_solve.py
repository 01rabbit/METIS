#!/usr/bin/env python3
"""encodedecode solver: usage python3 encodedecode_solve.py HOST PORT"""
import socket, sys
host, port = sys.argv[1], int(sys.argv[2])
s = socket.create_connection((host, port), timeout=10)
s.sendall(b"\x1b$B\n")
s.sendall(b"iso2022_jp\n")
out = b""
while True:
    try:
        d = s.recv(4096)
    except socket.timeout:
        break
    if not d:
        break
    out += d
print(out.decode(errors="replace"))
