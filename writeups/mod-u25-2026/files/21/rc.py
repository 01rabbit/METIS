import itertools,datetime,sys
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
M=2**64;A=6364136223846793005;C=1442695040888963407
def mix(s,v):
    for b in v.encode():
        s=(s+b)%M; s=(A*s+C)%M
    return s
d=open('route_20261115.enc','rb').read(); iv,ct=d[:16],d[16:]
bases=['厚木基地','厚木','海上自衛隊厚木基地','厚木航空基地']
hosp=['東京都立広尾病院','広尾病院','都立広尾病院']
routes=['国道246号','一般国道246号','国道246号線','246号','国道２４６号','一般国道２４６号','国道246']
photos=['photo030145']
relays=['硫黄島','硫黄島航空基地']
t0=int(datetime.datetime(2026,11,15,2,55,tzinfo=datetime.timezone(datetime.timedelta(hours=9))).timestamp())
for b,h,r,p,rl in itertools.product(bases,hosp,routes,photos,relays):
    s=0
    for v in [b,h,r,p,rl]: s=mix(s,v)
    for t in range(t0,t0+900):
        st=mix(s,str(t)); k=b''
        for _ in range(4):
            st=(A*st+C)%M; k+=st.to_bytes(8,'big')
        dec=Cipher(algorithms.AES(k),modes.CBC(iv)).decryptor()
        pt=dec.update(ct)+dec.finalize()
        n=pt[-1]
        if 1<=n<=16 and pt[-n:]==bytes([n])*n:
            try: txt=pt[:-n].decode()
            except: continue
            print(b,h,r,rl,t,txt);sys.exit()
print('none')
