import sys
seen=set()
lines=open(sys.argv[1]).read().splitlines()
for l in lines:
    l=l.strip(); assert l.isascii(); assert len(l)<=10.0; assert l not in seen; assert int(l)==100; seen.add(l)
print(len(seen), sys.version)
