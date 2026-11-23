import sys,re
def rd(until):
    b=""
    while not b.endswith(until):
        c=sys.stdin.read(1)
        if not c: break
        b+=c
    return b
def s(x): sys.stdout.write(x+"\n"); sys.stdout.flush()
rd("> "); s("1"); rd("left: "); s("0"); rd("right: "); s("3")
o=rd("> "); p=re.search(r"proof = ([0-9a-f]{64})",o).group(1)
s("2"); rd("left: "); s("0"); rd("right: "); s("2"); rd("proof: "); s(p)
print(sys.stdin.readline()+sys.stdin.readline(),file=sys.stderr)
