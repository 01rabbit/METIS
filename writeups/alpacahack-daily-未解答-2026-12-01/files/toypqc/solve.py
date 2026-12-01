import sys
from fractions import Fraction as Fr
t=open('output.txt').read()
A=eval(t.split('A =')[1].split('\n')[0]); b=eval(t.split('b =')[1])
p=8380417;m=10;n=7
def lll(B,d=Fr(99,100)):
    n=len(B)
    def gs():
        Bs=[];mu=[[Fr(0)]*n for _ in range(n)]
        for i in range(n):
            v=[Fr(x) for x in B[i]]
            for j in range(i):
                mu[i][j]=sum(a*b for a,b in zip(B[i],Bs[j]))/sum(a*a for a in Bs[j])
                v=[a-mu[i][j]*b for a,b in zip(v,Bs[j])]
            Bs.append(v)
        return Bs,mu
    k=1;Bs,mu=gs()
    while k<n:
        for j in range(k-1,-1,-1):
            q=round(mu[k][j])
            if q:
                B[k]=[a-q*b for a,b in zip(B[k],B[j])];Bs,mu=gs()
        nk=sum(a*a for a in Bs[k]);nk1=sum(a*a for a in Bs[k-1])
        if nk>=(d-mu[k][k-1]**2)*nk1:k+=1
        else:
            B[k],B[k-1]=B[k-1],B[k];Bs,mu=gs();k=max(k-1,1)
    return B
rows=[]
def inv(Mt):
    k=len(Mt);X=[Mt[i][:]+[int(i==j) for j in range(k)] for i in range(k)]
    for c in range(k):
        pv=next(r for r in range(c,k) if X[r][c]%p);X[c],X[pv]=X[pv],X[c]
        iv=pow(X[c][c],-1,p);X[c]=[x*iv%p for x in X[c]]
        for r in range(k):
            if r!=c:
                f=X[r][c];X[r]=[(x-f*y)%p for x,y in zip(X[r],X[c])]
    return [r[k:] for r in X]
A1=[A[i] for i in range(n)];I1=inv(A1)
C=[[sum(A[7+r][t]*I1[t][c] for t in range(n))%p for c in range(n)] for r in range(m-n)]
for c in range(n):
    rows.append([int(c==x) for x in range(n)]+[C[r][c] for r in range(m-n)]+[0])
for r in range(m-n):
    rows.append([0]*(n+r)+[p]+[0]*(m-n-r-1)+[0])
rows.append(list(b)+[1])
M=lll(rows)

def solve(Ar,rhs):
    k=len(Ar);Mx=[Ar[i][:]+[rhs[i]] for i in range(k)]
    for c in range(k):
        pv=next(r for r in range(c,k) if Mx[r][c]%p)
        Mx[c],Mx[pv]=Mx[pv],Mx[c]
        iv=pow(Mx[c][c],-1,p);Mx[c]=[x*iv%p for x in Mx[c]]
        for r in range(k):
            if r!=c:
                f=Mx[r][c];Mx[r]=[(x-f*y)%p for x,y in zip(Mx[r],Mx[c])]
    return [Mx[i][k] for i in range(k)]
for r in M:
    if abs(r[-1])==1:
        if r[-1]==-1: r=[-x for x in r]
        e=r[:m]; print(e)
        if all(x in(0,1) for x in e):
            s=solve([A[i] for i in range(n)],[(b[i]-e[i])%p for i in range(n)])
            assert all(sum(A[i][j]*s[j] for j in range(n))%p==(b[i]-e[i])%p for i in range(m))
            bs=b''.join(x.to_bytes(3,'big') for x in s)
            print(s,bs)
            open('candidate.txt','w').write('⟦answer:alpacahack-daily-未解答-2026-12-01/files/toypqc/solve.py#1⟧')
