"""Fallback relay test: one `docker exec ... socat STDIO UNIX-LISTEN` per connection, no host network.

The host process holds socat's stdio; a client inside the container connects to the socket and
sends 'ping'; the host answers 'pong' through stdio. Prints a JSON result.
"""
import json
import select
import subprocess
import sys
import time

container = sys.argv[1]
relay = subprocess.Popen(["docker", "exec", "-i", container, "socat", "STDIO",
                          "UNIX-LISTEN:/tmp/broker.sock,unlink-early"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
time.sleep(2)
client = subprocess.Popen(["docker", "exec", container, "python3", "-c",
                           ("import socket;s=socket.socket(socket.AF_UNIX);s.connect('/tmp/broker.sock');"
                            "s.sendall(b'ping\\n');print(s.recv(16).decode().strip())")],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
ready, _, _ = select.select([relay.stdout], [], [], 20)  # bounded: never hang on a dead relay
line = relay.stdout.readline().strip() if ready else b""
if line == b"ping":
    relay.stdin.write(b"pong\n")
    relay.stdin.flush()
try:
    out, err = client.communicate(timeout=20)
except subprocess.TimeoutExpired:
    client.kill()
    out, err = b"", b"timeout"
relay.kill()
print(json.dumps({"host_received": line.decode(errors="replace"), "client_received": out.decode().strip(),
                  "client_error": err.decode(errors="replace")[-300:],
                  "passed": line == b"ping" and out.decode().strip() == "pong"}))
