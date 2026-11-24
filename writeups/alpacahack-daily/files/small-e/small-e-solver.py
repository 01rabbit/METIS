import sys
d={l.split(' = ')[0]:int(l.split(' = ')[1]) for l in open(sys.argv[1]).read().split('\n') if ' = ' in l}
n,e,c=d['n'],d['e'],d['c']
lo,hi=0,1<<2048
while lo<hi:
    mid=(lo+hi)//2
    if mid**5<c: lo=mid+1
    else: hi=mid
m=lo
print(m**5==c, m.to_bytes((m.bit_length()+7)//8,'big'))
print(pow(m,e,n)==c)
