import sys, select, time, json
st = json.load(open("/Users/mao/Developer/GitHub/METIS/.metis-state/work/misc/state.json"))
approver = sys.argv[1]
def drain(quiet=0.4, maxwait=5.0):
    buf = b""; end = time.time() + maxwait
    while time.time() < end:
        r, _, _ = select.select([sys.stdin.buffer], [], [], quiet)
        if not r: break
        chunk = sys.stdin.buffer.read1(65536)
        if not chunk: break
        buf += chunk
    return buf.decode("utf-8", "replace")
drain()
sys.stdout.write(f"REQUEST {st['token']} {approver} {st['nonces'][approver]}\n"); sys.stdout.flush()
print(drain(quiet=0.6))
sys.stdout.write("QUIT\n"); sys.stdout.flush()
