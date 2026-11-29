import csv,itertools
rows=list(csv.DictReader(open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-2/ex/flowlogs/flows_20261014.csv',encoding='utf-8')))
s=[r for r in rows if r['src_ip']=='10.20.10.114' and r['dst_ip'] in ('203.0.113.77','198.51.100.211')]
s.sort(key=lambda r:r['start_time'])
def bits_to_bytes(bits, msb=True):
    out=[]
    for i in range(0,len(bits)-7,8):
        b=bits[i:i+8]
        if not msb: b=b[::-1]
        out.append(int(''.join(map(str,b)),2))
    return bytes(out)
feats={
 'dst': [1 if r['dst_ip']=='198.51.100.211' else 0 for r in s],
 'pkts_out': [int(r['pkts_out']) for r in s],
 'pkts_in': [int(r['pkts_in']) for r in s],
 'bytes_out': [int(r['bytes_out']) for r in s],
 'bytes_in': [int(r['bytes_in']) for r in s],
 'srcport': [int(r['src_port']) for r in s],
}
print('n',len(s))
print('dst seq', ''.join(map(str,feats['dst'])))
for k in ['pkts_out','pkts_in']:
    vals=feats[k]; print(k, sorted(set(vals)), ''.join(str(v) for v in vals))
# symbol decodings
for name,vals in feats.items():
    if name=='dst': continue
    for mod in [2,3,4,5,8]:
        pass
# try 1-bit per flow from parity, and 2-bit from pkts_out
p=[v%2 for v in feats['bytes_out']]
print('bytes_out parity',''.join(map(str,p)))
pb=[v%2 for v in feats['bytes_in']]
print('bytes_in parity',''.join(map(str,pb)))
for k in ['pkts_out','pkts_in']:
    vals=feats[k]
    bits=[]
    for v in vals:
        x=v-min(vals) if False else v
        bits+= [ (x>>1)&1, x&1 ]
    print(k,'lowbits', bits_to_bytes(bits)[:80])
    print(k,'lowbits(as v-6)', bits_to_bytes([ (((v-6)>>1)&1) for v in vals][:0]))
