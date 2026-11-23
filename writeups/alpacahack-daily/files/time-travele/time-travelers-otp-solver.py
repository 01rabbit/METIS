# usage: python3 -I time-travelers-otp.py CURRENT_BASE FUTURE_BASE
import sys, json, hmac, hashlib, struct, base64, urllib.request, urllib.parse
from email.utils import parsedate_to_datetime
cur, fut = sys.argv[1].rstrip('/'), sys.argv[2].rstrip('/')
u = json.load(urllib.request.urlopen(cur + '/setup'))['otpAuthUrl']
sec = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)['secret'][0]
key = base64.b32decode(sec + '=' * (-len(sec) % 8))
def code(t):
    c = (t // 30) & 0xffffffff   # JS bitwise quirk: high word is always 0, low word = counter mod 2^32
    h = hmac.new(key, struct.pack('>II', 0, c), hashlib.sha1).digest()
    o = h[19] & 15
    return str((struct.unpack('>I', h[o:o+4])[0] & 0x7fffffff) % 10**6).zfill(6)
r = urllib.request.urlopen(fut + '/setup') if False else None
try:
    urllib.request.urlopen(fut + '/setup')
except urllib.error.HTTPError as e:
    t = int(parsedate_to_datetime(e.headers['Date']).timestamp())
req = urllib.request.Request(fut + '/auth', data=code(t).encode(), method='POST')
try:
    print(urllib.request.urlopen(req).read().decode(), file=sys.stderr)
except urllib.error.HTTPError as e:
    print(e.read().decode(), file=sys.stderr)
