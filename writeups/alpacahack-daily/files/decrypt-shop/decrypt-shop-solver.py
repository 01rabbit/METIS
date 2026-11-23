import sys,re
def rl(): return sys.stdin.readline().strip()
n=int(rl().split('=')[1]); e=int(rl().split('=')[1]); c=int(rl().split('=')[1])
rl()  # banner
x=(c*pow(2,e,n))%n
sys.stdout.write("> "[:0]+str(x)+"\n"); sys.stdout.flush()
line=rl()
while not re.fullmatch(r'\d+',line.replace('> ','')): line=rl()
m=int(line.replace('> ',''))
if m%2==0: pass
m2=(m*pow(2,-1,n))%n
b=m2.to_bytes((m2.bit_length()+7)//8,'big')
sys.stderr.write(b.decode(errors='replace')+"\n")
