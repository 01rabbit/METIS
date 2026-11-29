import struct,sys
d=open(sys.argv[1],'rb').read()
p=24;segs={}
while p<len(d):
    ts,tu,cl,ol=struct.unpack('<IIII',d[p:p+16]);pk=d[p+16:p+16+cl];p+=16+cl
    if pk[9]!=6:continue
    ihl=(pk[0]&15)*4;tcp=pk[ihl:];sp,dp,seq=struct.unpack('>HHI',tcp[:8]);off=(tcp[12]>>4)*4
    pl=tcp[off:]
    if pl and dp==80: segs[seq]=pl
b=b''
for s in sorted(segs): b+=segs[s]
i=b.find(b'\r\n\r\n')+4
open(sys.argv[2],'wb').write(b[i:]);print(len(b[i:]),b[i:i+64].hex())
