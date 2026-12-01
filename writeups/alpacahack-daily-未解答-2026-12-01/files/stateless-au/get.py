"""Pipe helper: one GET (with optional Cookie), Connection: close; the whole response goes to stderr."""
import sys
host, path = sys.argv[1], sys.argv[2]
cookie = sys.argv[3] if len(sys.argv) > 3 else ""
extra = f"Cookie: {cookie}\r\n" if cookie else ""
sys.stdout.write(f"GET {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n{extra}\r\n")
sys.stdout.flush()
sys.stderr.write(sys.stdin.buffer.read().decode(errors="replace"))
