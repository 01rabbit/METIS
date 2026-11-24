import sys, socket, struct, re
# h2c prior-knowledge client. Usage: site2.py HOST PORT  (raw socket)
#   or via `metis remote pipe RUN latest -- python3 -I site2.py` (stdin/stdout, no args)
def fr(t, f, sid, p): return struct.pack(">I", len(p))[1:] + bytes([t, f]) + struct.pack(">I", sid) + p
req = (b"PRI * HTTP/2.0\r\n\r\nSM\r\n\r\n" + fr(4, 0, 0, b"")
       + fr(1, 5, 1, bytes([0x82, 0x86, 0x84, 0x41, 0x09]) + b"localhost"))  # GET http / ; END_STREAM|END_HEADERS
def parse(buf):
    out = b""
    while len(buf) >= 9:
        n = int.from_bytes(buf[:3], "big"); t = buf[3]
        if t == 0: out += buf[9:9+n]
        buf = buf[9+n:]
    return out
if len(sys.argv) >= 3:
    s = socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=10)
    s.sendall(req); data = b""
    try:
        while True:
            c = s.recv(65536)
            if not c: break
            data += c
    except socket.timeout: pass
    print(parse(data).decode(errors="replace"), file=sys.stderr)
else:
    sys.stdout.buffer.write(req); sys.stdout.buffer.flush()
    data = sys.stdin.buffer.read()
    print(parse(data).decode(errors="replace"), file=sys.stderr)
