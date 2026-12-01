"""Pipe helper: one form POST with Connection: close; the whole response goes to stderr."""
import sys
host, path, body = sys.argv[1], sys.argv[2], sys.argv[3]
sys.stdout.write(f"POST {path} HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n"
                 f"Content-Type: application/x-www-form-urlencoded\r\nContent-Length: {len(body)}\r\n\r\n{body}")
sys.stdout.flush()
sys.stderr.write(sys.stdin.buffer.read().decode(errors="replace"))
