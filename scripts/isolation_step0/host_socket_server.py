"""Host side of the socket-mount test: answers 'pong' on a Unix socket, then exits."""
import os
import socket
import sys

path = sys.argv[1]
if os.path.exists(path):
    os.unlink(path)
server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
server.bind(path)
os.chmod(path, 0o666)
server.listen(1)
server.settimeout(60)
try:
    client, _ = server.accept()
    if client.recv(16).strip() == b"ping":
        client.sendall(b"pong\n")
    client.close()
except TimeoutError:
    pass
server.close()
