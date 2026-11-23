import sys,urllib.request,base64,zlib,json,re
base=sys.argv[1]
r=urllib.request.urlopen(base)
c=[h for h in r.headers.get_all('Set-Cookie') if h.startswith('session=')][0].split(';')[0][8:]
p=c.split('.')
comp=c.startswith('.')
d=p[1] if comp else p[0]
b=base64.urlsafe_b64decode(d+'='*(-len(d)%4))
if comp: b=zlib.decompress(b)
print(json.loads(b)["message"]); m=re.search(r'Alpaca\{[^}]*\}',b.decode()); print(m and m.group(0),file=sys.stderr)
