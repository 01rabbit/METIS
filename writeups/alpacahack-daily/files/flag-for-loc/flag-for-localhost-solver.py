import sys, urllib.request
req = urllib.request.Request(sys.argv[1], headers={"X-Forwarded-For": "127.0.0.1"})
print(urllib.request.urlopen(req).read().decode())
