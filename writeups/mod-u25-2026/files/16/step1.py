import sys, select, time, re, json

def drain(quiet=0.4, maxwait=5.0):
    buf = b""
    end = time.time() + maxwait
    while time.time() < end:
        r, _, _ = select.select([sys.stdin.buffer], [], [], quiet)
        if not r:
            break
        chunk = sys.stdin.buffer.read1(65536) if hasattr(sys.stdin.buffer, "read1") else sys.stdin.buffer.readline()
        if not chunk:
            break
        buf += chunk
    return buf.decode("utf-8", "replace")

def send(line):
    sys.stdout.write(line + "\n")
    sys.stdout.flush()

approvers = ["alpha", "bravo", "charlie", "delta", "echo", "foxtrot"]
banner = drain()
send("START")
out = drain()
m = re.search(r"トークン: ([0-9a-f]+)", out)
token = m.group(1)
send(f"STATUS {token}")
st = drain()
req = re.search(r"必要な二名: (.+)", st).group(1).strip()
nonces = {}
for a in approvers:
    send(f"CHALLENGE {token} {a}")
    o = drain()
    n = re.search(r"承認鍵\(nonce\): ([0-9a-f]+)", o)
    if n:
        nonces[a] = n.group(1)
send("QUIT")
drain(quiet=0.2, maxwait=1)
res = {"token": token, "required": req, "nonces": nonces}
with open("/Users/mao/Developer/GitHub/METIS/.metis-state/work/misc/state.json", "w") as f:
    json.dump(res, f)
print(json.dumps(res), file=sys.stderr)
