import sys,re
acc=None
for i in range(80):
    sys.stdout.write("\n"); sys.stdout.flush()
    while True:
        l=sys.stdin.readline()
        if not l: break
        m=re.search(r'Encrypted flag: ([0-9a-f]+)',l)
        if m: break
    if not l: break
    c=bytes.fromhex(m.group(1))
    acc=c if acc is None else bytes(a|b for a,b in zip(acc,c))
print(acc, file=sys.stderr)
