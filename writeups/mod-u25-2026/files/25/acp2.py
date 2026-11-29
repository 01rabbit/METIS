def crc16(d,init):
    r=init
    for b in d:
        r^=b<<8
        for _ in range(8):
            r=((r<<1)^0x1021 if r&0x8000 else r<<1)&0xffff
    return r
def frame(ty,func,txid,data):
    body=bytes([0x5a,0xc3,ty,func])+len(data).to_bytes(2,'big')+bytes([txid])+bytes(data)
    return body+crc16(body,0xffff^(txid*0x101)).to_bytes(2,'big')
