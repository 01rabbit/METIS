import re,ast
from decimal import Decimal,getcontext
from hashlib import sha256
from fpylll import IntegerMatrix,LLL,BKZ
getcontext().prec=300
t=open('iwashi/output.txt').read()
ws=[int(Decimal(x)*10**180) for x in re.findall(r"Decimal\('([\d.]+)'\)",t.split('survived')[0])]
S=int(Decimal(re.search(r"survived_iwashi_weight_sum = Decimal\('([\d.]+)'",t).group(1))*10**180)
ef=ast.literal_eval(re.search(r"encrypted_flag = (b.*)",t).group(1))
n=len(ws);print(n)
N=2**200
M=IntegerMatrix(n+1,n+2)
for i in range(n):
    M[i,i]=2;M[i,n+1]=N*ws[i]
for j in range(n): M[n,j]=1
M[n,n+1]=N*S  # CVP embedding: last row; 2x-1 trick
M[n,n]=1
LLL.reduction(M)
BKZ.reduction(M,BKZ.Param(20))
for r in range(n+1):
    row=[M[r,j] for j in range(n+2)]
    if row[n+1]==0 and all(abs(x)==1 for x in row[:n]) :
        for sgn in(1,-1):
            # x_i=(sgn*row_i? ) row = 2x-t ; last row coeff t
            bits=[(sgn*row[i]+1)//2 for i in range(n)]
            for flip in (0,1):
                b=[x^flip for x in bits]
                if sum(w for w,x in zip(ws,b) if x)==S:
                    # b marks survived; preyed = not survived
                    key=''.join('0' if x else '1' for x in b)
                    print('KEY',key,sha256(key.encode()).hexdigest(),ef[:16].hex(),ef[16:].hex())
