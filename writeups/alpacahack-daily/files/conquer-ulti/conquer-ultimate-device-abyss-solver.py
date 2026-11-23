from fractions import Fraction as Fr
import struct
F=[[0x00000ee698dea1b1,0x00000e9dd071a07b,0x00000c1924ac2e63,0x00000db7c6567969],[0x00000cf7dca22a8d,0x00000d361500d93b,0x00000a4b9a1df377,0x00000c43dffefdad],[0x000010b0871e1f25,0x0000108db4c64da3,0x00000c9baca0e87f,0x0000100afc00a4b1],[0x00000f83590cad41,0x00000ead68311d37,0x00000bf80ff254c3,0x00000e85f5468875]]
B=[[0xde,0xad,0xbe,0xaf],[0xab,0xad,0x1d,0xea],[0xca,0xfe,0xba,0xbe],[0xfe,0xed,0xfa,0xce]]
c=[0x61706c41,0x61486163,0x44206b63,0x796c6961]
X=[[Fr(F[i][j]-29*c[j],12) for j in range(4)] for i in range(4)]
# solve A*B = X  -> B^T A^T = X^T ; gauss-jordan on B^T with RHS columns
n=4
M=[[Fr(B[j][i]) for j in range(n)]+[X[r][i] for r in range(n)] for i in range(n)]  # row i of B^T | columns = X^T cols
for i in range(n):
    p=next(r for r in range(i,n) if M[r][i]!=0); M[i],M[p]=M[p],M[i]
    M[i]=[v/M[i][i] for v in M[i]]
    for r in range(n):
        if r!=i: M[r]=[a-M[r][i]*b for a,b in zip(M[r],M[i])]
# M[i][n+r] = A^T[i][r] = A[r][i]
A=[[M[i][n+r] for i in range(n)] for r in range(n)]
print(A)
out=b''
for row in A:
    for v in row:
        assert v.denominator==1
        out+=struct.pack('<i',int(v))
print(out)
