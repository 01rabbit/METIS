import hashlib
from sympy import factorint, isprime
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
x=[4052328936969804578,8676271689691567645,2647032430467963079,6612596210231769351]
ct=bytes.fromhex("0c5355c5bb76b2a86aa7cf53279fb2350883865f2ca7423ff47512278a59a8db1ed85e82e0d84c2fec52e29d0b3aefd97d791f11edf18efdf1febc07ae860b8b")
t=[x[i+1]-x[i] for i in range(3)]
M=abs(t[2]*t[0]-t[1]**2)
f=factorint(M)
print(f)
for p in f:
    if p.bit_length()==64 and isprime(p) and max(x)<p:
        try:
            a=(t[1]*pow(t[0],-1,p))%p
            b=(x[1]-a*x[0])%p
            s=((x[0]-b)*pow(a,-1,p))%p
            k=hashlib.sha256(str((p,a,b,s)).encode()).digest()
            pt=unpad(AES.new(k,AES.MODE_CBC,iv=ct[:16]).decrypt(ct[16:]),16)
            open("candidate.txt","w").write(pt.decode());print("ok")
        except Exception as e: print(e)
