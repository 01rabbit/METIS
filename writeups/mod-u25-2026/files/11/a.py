import numpy as np,sys
V=512
voc=open('.metis-web_ab64084f2741422b86e9c18d64f79f2d.txt').read().split();ix={w:i for i,w in enumerate(voc)}
L=lambda f:[[ix[w] for w in l.split()] for l in open(f) if l.strip()]
S=L('.metis-web_d600cb350d8b48a9b4afa54d60166823.txt');T=L('.metis-web_dfd74b37458149e49ffce25143b44177.txt')
P=np.exp(np.random.default_rng(20260925).normal(0,2.0,(V,V)));P/=P.sum(1,keepdims=True)
def counts(X):
    C=np.zeros((V,V))
    for t in X:
        for a,b in zip(t,t[1:]):C[a,b]+=1
    return C
C=counts(S);N=C.sum(1)
e2=np.exp(2.);Z=1+.25*(e2-1)
lo=2*C-N[:,None]*P*(e2-1)/Z+np.log(.25/.75)
q=1/(1+np.exp(-np.clip(lo,-30,30)))
ratio=(q*e2+(1-q))/Z
def score(t):
    return sum(np.log(ratio[a,b]) for a,b in zip(t,t[1:]))
sc=np.array([score(t) for t in T])
print(np.round(np.sort(sc),1))
thr=(sc.max()+sc.min())/2
# kmeans-ish
for _ in range(20):
    b=sc>thr; thr=(sc[b].mean()+sc[~b].mean())/2
b=(sc>thr).astype(int)
by=bytes(int(''.join(map(str,b[i:i+8])),2) for i in range(0,160,8));print(by,thr)
