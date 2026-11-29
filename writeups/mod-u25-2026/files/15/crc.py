frames=[bytes.fromhex(x) for x in ['a5640203000618 9c'.replace(' ',''),'a56403800003d54a81','a56502030007e49c','a56503800000014bff','a566061b7b2ec491010180dc','a5660580000001270f0b51']]
def crc(data,poly,init,refin,refout,xo):
    c=init
    for b in data:
        if refin: b=int(f'{b:08b}'[::-1],2)
        c^=b<<8
        for _ in range(8): c=((c<<1)^poly)&0xffff if c&0x8000 else (c<<1)&0xffff
    if refout: c=int(f'{c:016b}'[::-1],2)
    return c^xo
res=[]
for poly in range(1,0x10000):
    if poly not in (0x1021,0x8005,0x3d65,0x8bb7,0x0589,0xc867,0xa097,0x5935,0x755b,0x1dcf,0x6f63,0x2f15) and poly%2==0: continue
    for init in (0,0xffff,0x1d0f,0x89ec,0xc6c6):
      for ref in (False,True):
        for xo in (0,0xffff):
          for start in (0,1):
            for end_ in ('BE','LE'):
              ok=True
              for f in frames:
                v=crc(f[start:-2],poly,init,ref,ref,xo)
                w=int.from_bytes(f[-2:],'big' if end_=='BE' else 'little')
                if v!=w: ok=False;break
              if ok: print(hex(poly),hex(init),ref,hex(xo),start,end_)
    if poly>0x200 and poly not in (0x1021,0x8005,0x3d65,0x8bb7,0x0589,0xc867,0xa097,0x5935,0x755b,0x1dcf,0x6f63,0x2f15): pass
