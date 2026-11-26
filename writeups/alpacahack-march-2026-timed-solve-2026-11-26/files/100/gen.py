import itertools
out=set()
for sign in ("","+"):
    for k in range(0,8):
        digs="0"*k+"100"
        n=len(digs)-1
        for mask in itertools.product((0,1),repeat=n):
            s=digs[0]+"".join(("_" if m else "")+d for m,d in zip(mask,digs[1:]))
            s=sign+s
            if len(s)<=10 and s.isascii() and int(s)==100 and s.strip()==s:
                out.add(s)
out=sorted(out,key=lambda x:(len(x),x))
print(len(out))
open("/tmp/w1-100/sol/answers.txt","w").write("\n".join(out[:100])+"\n")
