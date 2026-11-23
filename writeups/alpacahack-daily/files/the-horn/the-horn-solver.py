import sys
PBOX=[5,22,31,18,3,19,11,13,10,25,24,0,2,17,20,12,6,26,1,7,16,4,27,21,15,8,30,28,14,23,29,9]
def pbox(p): return bytes(p[PBOX[i]] for i in range(32))
def P32(p):
    for _ in range(32): p=pbox(p)
    return p
def solve(c,k0):
    # E(x)=P32(x)^k0 ; x = P32^-1(c^k0)
    y=bytes(a^b for a,b in zip(c,k0))
    m=P32(bytes(range(32)))  # m[i]=source index of output i
    x=bytearray(32)
    for i in range(32): x[m[i]]=y[i]
    return bytes(x)
if __name__=="__main__":
    rd=sys.stdin.readline
    c=bytes.fromhex(rd().split(":")[1].strip())
    sys.stdout.write("00"*32+"\n");sys.stdout.flush()
    k0=bytes.fromhex(rd().split(":")[-1].strip())
    sys.stdout.write("guess\n");sys.stdout.flush()
    sys.stdout.write(solve(c,k0).hex()+"\n");sys.stdout.flush()
    for l in sys.stdin: sys.stderr.write(l)
