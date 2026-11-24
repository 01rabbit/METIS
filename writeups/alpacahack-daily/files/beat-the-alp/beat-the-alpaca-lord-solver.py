import sys, json, urllib.request
base = sys.argv[1].rstrip("/")
body = '{"atk":1,"int":1,"luk":1,"def":1,"dex":1,"ATK":400,"INT":400,"LUK":400,"DEF":500,"DEX":500}'
r = urllib.request.Request(base + "/api/fight", data=body.encode(), headers={"Content-Type": "application/json"})
print(urllib.request.urlopen(r).read().decode())
