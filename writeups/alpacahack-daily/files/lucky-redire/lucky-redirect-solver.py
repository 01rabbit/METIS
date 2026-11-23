import sys, urllib.request, urllib.parse
base = sys.argv[1].rstrip("/")
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
op = urllib.request.build_opener(NoRedir)
path = "/A"
while True:
    try:
        r = op.open(base + path); body = r.read().decode()
        print(body, file=sys.stderr); break
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location", "")
        p = urllib.parse.urlparse(loc).path
        if e.code in (301,302,303,307,308) and p != "/nope":
            path = p
            print(urllib.parse.unquote(path), file=sys.stderr)
