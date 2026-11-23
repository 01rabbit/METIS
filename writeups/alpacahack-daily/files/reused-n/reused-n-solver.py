import sys,math,re
t=open(sys.argv[1]).read()
v={k:int(x) for k,x in re.findall(r'(\w+) = (\d+)',t)}
n,e1,e2,c1,c2=[v[k] for k in('n','e1','e2','c1','c2')]
def eg(a,b):
    if b==0:return a,1,0
    g,x,y=eg(b,a%b);return g,y,x-(a//b)*y
g,a,b=eg(e1,e2);print(g)
m2=pow(c1,a,n)*pow(c2,b,n)%n
m=math.isqrt(m2);print(m*m==m2,m.to_bytes(100,'big').lstrip(b'\0'))
