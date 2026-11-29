import csv,datetime
rows=list(csv.DictReader(open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-2/ex/flowlogs/flows_20261014.csv',encoding='utf-8')))
s=[r for r in rows if r['src_ip']=='10.20.10.114' and r['dst_ip'] in ('203.0.113.77','198.51.100.211')]
s.sort(key=lambda r:r['start_time'])
t=[datetime.datetime.fromisoformat(r['start_time']) for r in s]
g=[round((t[i+1]-t[i]).total_seconds(),1) for i in range(len(t)-1)]
print(sorted(g)[:5], sorted(g)[-5:])
import collections
print(collections.Counter(round(x//10*10) for x in g))
bits=''.join('1' if x>60 else '0' for x in g)
print(len(bits), bits)
for off in range(8):
    b=bits[off:]
    b=b[:len(b)//8*8]
    print(off, bytes(int(b[i:i+8],2) for i in range(0,len(b),8)))
