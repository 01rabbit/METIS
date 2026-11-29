import sys,re,time,json
def rd(t=1.0):
    import select,os;out=b'';end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([0],[],[],0.2)
        if r:
            d=os.read(0,65536)
            if not d:break
            out+=d;end=time.time()+0.4
    return out.decode('utf8','replace')
def cmd(c):
    sys.stdout.write(c+'\n');sys.stdout.flush();return rd(2)
rd(1.5)
o=cmd('START');tok=re.search(r'[0-9a-f]{16}',o).group(0)
o=cmd('STATUS '+tok);sys.stderr.write(o)
names=re.findall(r'(alpha|bravo|charlie|delta|echo|foxtrot|[a-z]+)',o)
st={'token':tok,'status':o,'nonces':{}}
for n in ['alpha','bravo','charlie','delta','echo','foxtrot']:
    if n in o:
        r=cmd(f'CHALLENGE {tok} {n}');m=re.search(r'\b[0-9a-f]{8}\b',r)
        if m: st['nonces'][n]=m.group(0)
json.dump(st,open(sys.argv[1],'w'),ensure_ascii=False);sys.stderr.write(json.dumps(st,ensure_ascii=False)+'\n')
cmd('QUIT')
