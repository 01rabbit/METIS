import re,struct
W='./.metis-state/work/ctf26-26/'
heap=open(W+'.metis-added_heapdump.bin','rb').read()
log=open(W+'.metis-added_session_log.txt').read()
nonces=[bytes.fromhex(h) for h in re.findall(r'nonce=([0-9a-f]{64})',log)]
print('heap',len(heap),'nonces',len(nonces))
# chunk headers with size 0x31 / 0x21 (malloc 32 / 16)
for sz in (0x31,0x21):
    hits=[i for i in range(0,len(heap)-8,8) if struct.unpack_from('<Q',heap,i+8)[0]==sz]
    print('size',hex(sz),'count',len(hits),'offsets',[hex(h) for h in hits[:80]])
# where nonce halves occur
for idx,n in enumerate(nonces):
    a=heap.find(n[:16]); b=heap.find(n[16:])
    if a>=0 or b>=0:
        print('nonce',idx+1,'first16@',hex(a) if a>=0 else '-','second16@',hex(b) if b>=0 else '-')
