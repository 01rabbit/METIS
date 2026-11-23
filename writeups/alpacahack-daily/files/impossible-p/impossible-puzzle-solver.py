import sys, urllib.request, urllib.parse
d = urllib.parse.urlencode({"A": "1e1", "B": "10"}).encode()
print(urllib.request.urlopen(sys.argv[1], d).read().decode())
