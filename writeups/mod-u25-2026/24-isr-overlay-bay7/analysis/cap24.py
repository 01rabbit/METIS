"""Capture /ws and /video WebSocket streams concurrently (same wall-clock window) via two metis remote connect bridges."""
import os, select, subprocess, time

MET = "./.venv/bin/metis"
WD = "./"
OUT = "./.metis-state/work/ov/cap"
os.makedirs(OUT, exist_ok=True)
REQ = ("GET /{p} HTTP/1.1\r\nHost: forensics-04.ctfd.contest\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
       "Sec-WebSocket-Key: {k}\r\nSec-WebSocket-Version: 13\r\n\r\n")
streams = {
    "ws": ("b6d99c2134a245d596d1c842c62a80e2", "ws", "dGhlIHNhbXBsZSBub25jZQ=="),
    "video": ("bae9ffc7901943a5bd476118d2963ec6", "video", "MDEyMzQ1Njc4OWFiY2RlZg=="),
}
procs, files = {}, {}
for name, (run, path, key) in streams.items():
    p = subprocess.Popen([MET, "remote", "connect", run, "0"], cwd=WD,
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    p.stdin.write(REQ.format(p=path, k=key).encode()); p.stdin.flush()
    procs[name] = p
    files[name] = open(f"{OUT}/{name}.bin", "wb")
end = time.time() + 300
fds = {p.stdout.fileno(): n for n, p in procs.items()}
sizes = {n: 0 for n in procs}
while time.time() < end and fds:
    r, _, _ = select.select(list(fds), [], [], 0.5)
    for fd in r:
        c = os.read(fd, 65536)
        n = fds[fd]
        if not c:
            del fds[fd]; continue
        files[n].write(c); sizes[n] += len(c)
for n, p in procs.items():
    files[n].close()
    try:
        p.stdin.close()
    except Exception:
        pass
    p.terminate()
print(sizes)
