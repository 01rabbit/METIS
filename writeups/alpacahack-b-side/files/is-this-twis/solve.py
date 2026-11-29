import sys,ast
def unt(y):
    y^=y>>18
    y^=(y<<15)&0xefc60000
    t=y
    for _ in range(5): t=y^((t<<7)&0x9d2c5680)
    y=t&0xffffffff
    t=y
    for _ in range(3): t=y^(t>>11)
    return t&0xffffffff
def guess(a):
    y=[unt(v) for v in a]
    z=y[623]^y[396]
    l=z>>31
    x=(((z^(0x9908b0df if l else 0))<<1)&0xffffffff)|l
    return 1 if (x&0x7fffffff)==(y[0]&0x7fffffff) else 0
def main():
    for line in sys.stdin:
        line=line.strip()
        if line.startswith('['):
            sys.stdout.write(str(guess(ast.literal_eval(line)))+"\n");sys.stdout.flush()
        elif line.startswith('flag:'):
            sys.stderr.write("RESULT:"+line[5:].strip()+"\n")
        elif line.startswith(':('):
            sys.stderr.write("FAIL\n")
if __name__=="__main__": main()
