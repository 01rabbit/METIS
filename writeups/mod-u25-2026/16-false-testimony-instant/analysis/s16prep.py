"""Set up challenge 16: START, read required two approvers, get one nonce for each. Prints TOKEN A NONCEA B NONCEB."""
import os, re, sys, time

buf = b""


def ru(tok_s, timeout=6):
    token=tok_s.encode("utf-8")
    global buf
    end = time.time() + timeout
    while token not in buf and time.time() < end:
        c = os.read(0, 4096)
        if not c:
            break
        buf += c
    i = buf.find(token)
    out, buf = (buf, b"") if i < 0 else (buf[: i + len(token)], buf[i + len(token):])
    return out.decode("utf-8", "replace")


def send(s):
    os.write(1, (s + "\n").encode())


ru("確認せよ")
send("START")
o = ru("申請枠は1である")
tok = re.search(r"トークン:\s*([0-9a-f]{16})", o).group(1)
send("STATUS " + tok)
o = ru("申請枠:")
req = re.search(r"必要な二名:\s*([a-z]+),\s*([a-z]+)", o)
a, b = req.group(1), req.group(2)
send(f"CHALLENGE {tok} {a}")
o = ru("承認を申請せよ")
na = re.search(r"nonce\):\s*([0-9a-f]+)", o).group(1)
send(f"CHALLENGE {tok} {b}")
o = ru("承認を申請せよ")
nb = re.search(r"nonce\):\s*([0-9a-f]+)", o).group(1)
sys.stderr.write(f"RESULT {tok} {a} {na} {b} {nb}\n")
sys.stderr.flush()
