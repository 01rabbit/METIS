import sys,json
l=sys.stdin.readline().strip(); t=bytes.fromhex(l.split(": ")[1])
new=t[:56]+b'"AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA'[:0]
# first 72 bytes of SECRET+ticket => first 56 ticket bytes
new=t[:56]+b'","admin":true}'
json.loads(new)
sys.stdin.readline()
print(new.hex(),flush=True)
sys.stderr.write(sys.stdin.read())
