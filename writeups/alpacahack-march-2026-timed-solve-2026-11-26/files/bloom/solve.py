"""bloom solver: key bytes are in [1,255], so cipher[i] != flag[i] always.
After enough samples, flag[i] is the only byte value never seen at position i.
Usage: python3 solve.py HOST PORT
"""
import socket, sys

def main(host, port):
    s = socket.create_connection((host, int(port)))
    f = s.makefile("rwb", buffering=0)
    seen = None
    for n in range(1, 5000):
        f.write(b"\n")
        while True:
            line = f.readline()
            if b"Encrypted flag:" in line:
                break
        c = bytes.fromhex(line.split(b":")[1].strip().decode())
        if seen is None:
            seen = [set() for _ in c]
        for i, b in enumerate(c):
            seen[i].add(b)
        if all(len(x) == 255 for x in seen):
            flag = bytes((set(range(256)) - x).pop() for x in seen)
            print(n, flag.decode())
            return

if __name__ == "__main__":
    main(*sys.argv[1:3])
