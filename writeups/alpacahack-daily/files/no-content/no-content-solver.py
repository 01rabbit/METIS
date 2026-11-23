import sys,socket,urllib.parse
u=urllib.parse.urlparse(sys.argv[1]); s=socket.create_connection((u.hostname,u.port or 80),timeout=10)
s.sendall(f"GET / HTTP/1.1\r\nHost: {u.netloc}\r\nConnection: close\r\n\r\n".encode())
d=b""
try:
    while (c:=s.recv(4096)): d+=c
except Exception: pass
print(d.decode(errors="replace"))
