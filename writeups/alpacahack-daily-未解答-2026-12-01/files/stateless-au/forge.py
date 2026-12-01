import sys,time,json,hmac,hashlib,base64
b=lambda d:base64.urlsafe_b64encode(d).rstrip(b"=")
s=sys.argv[1].strip().encode()
h=b(json.dumps({"alg":"HS256","typ":"JWT"},separators=(",",":")).encode())
n=int(time.time())
p=b(json.dumps({"sub":"admin","iat":n,"exp":n+3600},separators=(",",":")).encode())
m=h+b"."+p
print((m+b"."+b(hmac.new(s,m,hashlib.sha256).digest())).decode())
