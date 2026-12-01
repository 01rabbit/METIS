import sys, zlib, struct, hashlib
pack = open(sys.argv[1], 'rb').read()
idx = open(sys.argv[2], 'rb').read()
assert pack[:4] == b'PACK'
n = struct.unpack('>I', pack[8:12])[0]
print('objects', n)
def read_obj(off, cache={}):
    if off in cache: return cache[off]
    c = pack[off]; typ = (c >> 4) & 7; size = c & 15; shift = 4; p = off + 1
    while c & 0x80:
        c = pack[p]; p += 1; size |= (c & 0x7f) << shift; shift += 7
    if typ == 6:  # ofs delta
        c = pack[p]; p += 1; base = c & 0x7f
        while c & 0x80:
            c = pack[p]; p += 1; base = ((base + 1) << 7) | (c & 0x7f)
        d = zlib.decompressobj(); data = d.decompress(pack[p:]); 
        bt, bd = read_obj(off - base, cache)
        res = (bt, apply_delta(bd, data))
    elif typ == 7:
        raise SystemExit('ref delta unsupported')
    else:
        d = zlib.decompressobj(); data = d.decompress(pack[p:])
        assert len(data) == size, (len(data), size)
        names = {1: 'commit', 2: 'tree', 3: 'blob', 4: 'tag'}
        res = (names[typ], data)
    cache[off] = res
    return res
def varint(b, i):
    v = 0; s = 0
    while True:
        c = b[i]; i += 1; v |= (c & 0x7f) << s; s += 7
        if not c & 0x80: return v, i
def apply_delta(base, delta):
    _, i = varint(delta, 0); _, i = varint(delta, i)
    out = bytearray()
    while i < len(delta):
        op = delta[i]; i += 1
        if op & 0x80:
            off = 0; sz = 0
            for k in range(4):
                if op & (1 << k): off |= delta[i] << (8*k); i += 1
            for k in range(3):
                if op & (0x10 << k): sz |= delta[i] << (8*k); i += 1
            if sz == 0: sz = 0x10000
            out += base[off:off+sz]
        elif op:
            out += delta[i:i+op]; i += op
    return bytes(out)
# walk pack from offset 12 sequentially
off = 12
offsets = []
# use idx v2 to get offsets
assert idx[:4] == b'\xfftOc'
nobj = struct.unpack('>I', idx[8+255*4:8+256*4])[0]
base = 8 + 256*4
shas = [idx[base+20*i: base+20*i+20] for i in range(nobj)]
offs_base = base + 20*nobj + 4*nobj
offs = [struct.unpack('>I', idx[offs_base+4*i: offs_base+4*i+4])[0] for i in range(nobj)]
for s, o in zip(shas, offs):
    t, d = read_obj(o)
    h = hashlib.sha1(f'{t} {len(d)}\0'.encode()+d).hexdigest()
    print('==', h, t, o, len(d))
    if t in ('commit','tree','tag') or len(d) < 400:
        print(d.decode('utf-8', 'replace'))
