import sys
exec(open('re-small-e/re-small-e/output.txt').read().replace('\n',';'))
L=int(sys.argv[1])
A=sum(256^((L+1)*(6-i)+1) for i in range(7)); B=sum(i*256^((L+1)*(6-i)) for i in range(7))
pre=int.from_bytes(b'Alpaca{','big'); u=L-8
# x = pre*256^(u+1) + y*256 + 125
R.<y>=PolynomialRing(Zmod(n))
f=((A*(pre*256^(u+1)+y*256+125)+B)^7-c).monic()
X=2^(8*u)
eps=max(0.005, float(1/7-8*u/4096-0.015))
for r in f.small_roots(X=X,beta=1,epsilon=eps):
    print(L,(b'⟦answer:alpacahack-b-side/files/re-small-e/t.sage#1⟧'),flush=True)
print('done',L,flush=True)
