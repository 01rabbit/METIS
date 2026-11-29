import struct, json, sys
P = '/Users/mao/Developer/GitHub/METIS/.metis-state/work/luck7/web/x/web/model.onnx'
def varint(b, i):
    r = 0; s = 0
    while True:
        x = b[i]; i += 1
        r |= (x & 0x7f) << s; s += 7
        if x < 0x80: return r, i
def fields(b):
    i = 0; n = len(b)
    while i < n:
        k, i = varint(b, i); f = k >> 3; t = k & 7
        if t == 0: v, i = varint(b, i)
        elif t == 1: v = b[i:i+8]; i += 8
        elif t == 5: v = b[i:i+4]; i += 4
        elif t == 2:
            l, i = varint(b, i); v = b[i:i+l]; i += l
        else: raise Exception('wt %d' % t)
        yield f, t, v
def tensor(b):
    dims = []; dt = None; name = None; raw = None; fdata = None
    for f, t, v in fields(b):
        if f == 1:
            if t == 0: dims.append(v)
            else:
                j = 0
                while j < len(v):
                    x, j = varint(v, j); dims.append(x)
        elif f == 2: dt = v
        elif f == 8: name = v.decode()
        elif f == 9: raw = v
        elif f == 4: fdata = v
    return name, dims, dt, raw, fdata
data = open(P, 'rb').read()
graph = None
for f, t, v in fields(data):
    if f == 7: graph = v
inits = []
for f, t, v in fields(graph):
    if f == 5:
        inits.append(tensor(v))
print('n_initializers', len(inits))
for name, dims, dt, raw, fd in inits:
    print(name, dims, 'dtype', dt, 'rawlen', None if raw is None else len(raw))
