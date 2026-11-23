import re,sys
from fractions import Fraction
s=open(sys.argv[1]).read().strip()
co={}
for t in s.replace(' - ',' + -').split(' + '):
    m=re.match(r'(-?\d+)(?:\*x(?:\^(\d+))?)?$',t.strip())
    co[int(m.group(2) or (1 if '*x' in t else 0))]=int(m.group(1))
ps=[p for p in range(2,200) if all(p%q for q in range(2,p))]
f=''
for p in ps[:30]:
    for c in range(32,127):
        if sum(a*c**k*p**(30-k) for k,a in co.items())==0: f+=chr(c);break
    else: f+='?'
print(f)
