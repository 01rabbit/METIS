import itertools, binascii

frames=[l.strip() for l in open('/private/tmp/claude-502/-Users-mao-Developer-GitHub-METIS/d4ae05e7-0712-489b-b590-77f04562a5f1/scratchpad/all_frames.txt') if l.strip()]
data=[bytes.fromhex(f) for f in frames]

def parse(b):
    assert b[0]==0x5a and b[1]==0xc3
    typ=b[2]; op=b[3]
    ln=(b[4]<<8)|b[5]
    payload=b[6:6+ln]
    trailer=b[6+ln:6+ln+3]
    return typ,op,ln,payload,trailer

parsed=[parse(b) for b in data]

# group by length for linearity test (XOR over GF2 of msg bytes vs trailer)
from collections import defaultdict
bylen=defaultdict(list)
for b,(typ,op,ln,payload,trailer) in zip(data,parsed):
    msg=b[:6+ln]
    bylen[len(msg)].append((msg,trailer))

# test linearity: for a set of same-length msgs, check if xor relation holds for trailers
for L,lst in bylen.items():
    if len(lst)<4: continue
    msgs=[m for m,t in lst]
    trs=[t for m,t in lst]
    # try all combos of 4 for xor=0 check within first 30
    found=False
    n=min(len(lst),12)
    for combo in itertools.combinations(range(n),4):
        x=bytearray(L)
        for i in combo:
            for j in range(L):
                x[j]^=msgs[i][j]
        if all(v==0 for v in x):
            tx=bytearray(3)
            for i in combo:
                for j in range(3):
                    tx[j]^=trs[i][j]
            print(L,"combo",combo,"xor_msg=0 trailer_xor=",tx.hex())
            found=True
    if not found and len(lst)>=4:
        pass

print("done linearity scan, total lens:", {L:len(v) for L,v in bylen.items()})
