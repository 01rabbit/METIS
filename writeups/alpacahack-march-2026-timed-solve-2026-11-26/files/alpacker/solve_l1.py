import sys
d=open(sys.argv[1],'rb').read()
# .data file offset == vaddr 0x4000 -> find offset
import struct
off=0x3020  # guess; verify below
blob=bytes((b*0x73)&0xff for b in d[off:off+0x11b])
open(sys.argv[2],'wb').write(blob)
