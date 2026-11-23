import sys, urllib.request, urllib.error
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
o=urllib.request.build_opener(NR)
try: r=o.open(sys.argv[1].rstrip('/')+'/'); b=r.read()
except urllib.error.HTTPError as e: b=e.read()
print(b.decode())
