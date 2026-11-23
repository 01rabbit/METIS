import sys
YES='♡♧';NO='♧♡';MID='♡'
def enc(b):return YES if b else NO
def rot(s,k):k%=len(s);return s[k:]+s[:k]
def table():
    t={}
    for a in(0,1):
        for b in(0,1):
            s=enc(a)+MID+enc(b);s=s[1]+s[0]+s[2:]
            for k in range(5):t.setdefault(rot(s,k),set()).add(a&b)
    return t
T=table()
if __name__=="__main__":
    if sys.argv[1:]==['t']:
        print(T);sys.exit()
    for _ in range(10):
        while True:
            l=sys.stdin.readline()
            if not l:sys.exit()
            if l.startswith('Open cards:'):break
        c=l.split(':',1)[1].strip()
        v=T[c];assert len(v)==1
        print('y' if next(iter(v)) else 'n',flush=True)
    for l in sys.stdin:print(l,end='',file=sys.stderr)
