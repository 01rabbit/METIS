MASK=0xffff
def rotr(x,r): return ((x>>r)|(x<<(16-r)))&MASK
def rotl(x,r): return ((x<<r)|(x>>(16-r)))&MASK
def keysched(K, rounds=22):
    l=[K[1],K[2],K[3]]; k=[K[0]]
    for i in range(rounds-1):
        lv=((k[i]+rotr(l[i],7))&MASK)^i; l.append(lv); k.append(rotl(k[i],2)^lv)
    return k
def enc(x,y,rk):
    for ki in rk:
        x=((rotr(x,7)+y)&MASK)^ki; y=rotl(y,2)^x
    return x,y
rk=keysched([0x0100,0x0908,0x1110,0x1918])
print("TV", "%04x%04x"%enc(0x6574,0x694c,rk), "expect a86842f2")
try:
    import z3; print("Z3_OK", z3.get_version_string())
except Exception as e: print("NO_Z3", e)
