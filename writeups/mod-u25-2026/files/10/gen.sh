#!/bin/sh
python3 -I - <<'PYEOF'
import os, zipfile, json, struct, math
import numpy as np

os.makedirs('/work/py', exist_ok=True)
zipfile.ZipFile(os.environ['METIS_TARGET']).extractall('/work/py')
with open('/work/py/python/model.safetensors', 'rb') as f:
    n = struct.unpack('<Q', f.read(8))[0]
    hdr = json.loads(f.read(n))
    data = f.read()
W = {}
for k, v in hdr.items():
    if k == '__metadata__':
        continue
    s, e = v['data_offsets']
    W[k] = np.frombuffer(data[s:e], dtype='<f4').reshape(v['shape']).astype(np.float32)

def silu(x):
    return x / (1.0 + np.exp(-x))

def gn(x, p):
    C, H, Wd = x.shape
    g = x.reshape(8, -1)
    m = g.mean(1, keepdims=True)
    v = g.var(1, keepdims=True)
    y = ((g - m) / np.sqrt(v + 1e-5)).reshape(C, H, Wd)
    return y * W[p + '.weight'][:, None, None] + W[p + '.bias'][:, None, None]

def conv(x, p, pad=1, stride=1):
    w = W[p + '.weight']; b = W[p + '.bias']
    O, C, k, _ = w.shape
    xp = np.pad(x, ((0, 0), (pad, pad), (pad, pad))) if pad else x
    H2 = xp.shape[1] - k + 1; W2 = xp.shape[2] - k + 1
    cols = np.empty((C, k, k, H2, W2), np.float32)
    for i in range(k):
        for j in range(k):
            cols[:, i, j] = xp[:, i:i + H2, j:j + W2]
    out = (w.reshape(O, -1) @ cols.reshape(C * k * k, H2 * W2)).reshape(O, H2, W2) + b[:, None, None]
    if stride > 1:
        out = out[:, ::stride, ::stride]
    return out

def lin(x, p):
    return x @ W[p + '.weight'].T + W[p + '.bias']

def resblock(x, emb, p):
    h = conv(silu(gn(x, p + '.norm1')), p + '.conv1')
    h = h + lin(silu(emb), p + '.emb')[:, None, None]
    h = conv(silu(gn(h, p + '.norm2')), p + '.conv2')
    s = conv(x, p + '.skip', pad=0) if (p + '.skip.weight') in W else x
    return h + s

def attn(x, p='mid_attn'):
    C, H, Wd = x.shape
    qkv = conv(gn(x, p + '.norm'), p + '.qkv', pad=0).reshape(3, C, H * Wd)
    q = qkv[0].T; k = qkv[1].T; v = qkv[2].T
    s = (q @ k.T) / math.sqrt(C)
    s = s - s.max(1, keepdims=True)
    a = np.exp(s); a = a / a.sum(1, keepdims=True)
    o = (a @ v).T.reshape(C, H, Wd)
    return x + conv(o, p + '.proj', pad=0)

def upsample(x):
    return np.repeat(np.repeat(x, 2, axis=1), 2, axis=2)

def temb(t):
    half = 64
    freqs = np.exp(-math.log(10000) * np.arange(half, dtype=np.float32) / half).astype(np.float32)
    a = np.float32(t) * freqs
    return np.concatenate([np.sin(a), np.cos(a)]).astype(np.float32)

def model(x, t, y):
    te = lin(silu(lin(temb(t), 'time_mlp.0')), 'time_mlp.2')
    emb = te + W['class_emb.weight'][y]
    h = x.reshape(32, 2, 32, 2).transpose(1, 3, 0, 2).reshape(4, 32, 32)
    h = conv(h, 'inc')
    skips = []
    for i in range(4):
        h = resblock(h, emb, 'down.%d' % i)
        skips.append(h)
        if i < 3:
            h = conv(h, 'pool.%d' % i, stride=2)
    h = resblock(h, emb, 'mid1')
    h = attn(h)
    h = resblock(h, emb, 'mid2')
    for i in range(4):
        h = np.concatenate([h, skips.pop()], axis=0)
        h = resblock(h, emb, 'up.%d' % i)
        if i < 3:
            h = upsample(h)
    h = conv(silu(gn(h, 'out.0')), 'out.2')
    return h.reshape(2, 2, 32, 32).transpose(2, 0, 3, 1).reshape(1, 64, 64)

def randn_web(seed):
    M = 0xffffffff
    st = [seed & M]
    def rnd():
        st[0] = (st[0] + 0x6d2b79f5) & M
        t = st[0]
        t = ((t ^ (t >> 15)) * (t | 1)) & M
        t = t ^ ((t + (((t ^ (t >> 7)) * (t | 61)) & M)) & M)
        return ((t ^ (t >> 14)) & M) / 4294967296.0
    def gen():
        u = 1 - rnd()
        return math.sqrt(-2 * math.log(u)) * math.cos(2 * math.pi * rnd())
    return gen

def sample(label, seed, steps=50, T=1000):
    f = lambda t: math.cos(((t / T + 0.008) / 1.008) * math.pi / 2) ** 2
    ab = []; acc = 1.0
    for i in range(T):
        beta = min(1 - f(i + 1) / f(i), 0.999)
        acc = acc * (1 - beta)
        ab.append(acc)
    ab = np.array(ab)
    g = randn_web(seed)
    x = np.array([g() for _ in range(4096)], dtype=np.float32).reshape(1, 64, 64)
    ts = [int(math.floor(T - 1 - (i * (T - 1)) / (steps - 1) + 0.5)) for i in range(steps)]
    for i in range(steps):
        aT = ab[ts[i]]
        aPrev = ab[ts[i + 1]] if i + 1 < steps else 1.0
        eps = model(x, ts[i], label)
        sa = math.sqrt(aT); s1a = math.sqrt(1 - aT)
        sp = math.sqrt(aPrev); s1p = math.sqrt(1 - aPrev)
        x0 = np.clip((x - s1a * eps) / sa, -1, 1)
        e = (x - sa * x0) / s1a
        x = (sp * x0 + s1p * e).astype(np.float32)
    return x[0]

def show(img, name):
    v = (np.clip(img, -1, 1) + 1) * 127.5
    ramp = '@%#*+=-:. '
    print('==', name, 'mean', round(float(v.mean()), 1), 'dark_frac', round(float((v < 128).mean()), 3))
    for r in range(64):
        line = ''
        for c in range(64):
            idx = int((255 - v[r, c]) / 255 * 9.99)
            line += ramp[idx] * 2
        print(line)

import base64, zlib
def png_bytes(gray, scale=4):
    h, w = gray.shape
    big = np.repeat(np.repeat(gray, scale, axis=0), scale, axis=1).astype(np.uint8)
    raw = b''.join(b'\x00' + big[r].tobytes() for r in range(big.shape[0]))
    def chunk(t, d):
        c = t + d
        return struct.pack('>I', len(d)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', big.shape[1], big.shape[0], 8, 0, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
for sd in (0, 2):
    v = (np.clip(sample(10, sd), -1, 1) + 1) * 127.5
    print('PNGB64 seed%d' % sd)
    print(base64.b64encode(png_bytes(v)).decode())
PYEOF
