"""NumPy reimplementation of the challenge 10 class-conditional UNet + DDIM sampler, to render arbitrary class labels."""
import json
import math
import struct
import sys

import numpy as np
from PIL import Image

W = {}


def load(path):
    with open(path, "rb") as f:
        n = struct.unpack("<Q", f.read(8))[0]
        hdr = json.loads(f.read(n))
        base = 8 + n
        f.seek(0)
        raw = f.read()
    for k, v in hdr.items():
        if k == "__metadata__":
            continue
        s, e = v["data_offsets"]
        W[k] = np.frombuffer(raw[base + s: base + e], dtype=np.float32).reshape(v["shape"])


def conv(x, name, stride=1, pad=None):
    w = W[name + ".weight"]
    b = W.get(name + ".bias")
    k = w.shape[-1]
    if pad is None:
        pad = k // 2
    if pad:
        x = np.pad(x, ((0, 0), (pad, pad), (pad, pad)))
    C, H, Wd = x.shape
    oh = (H - k) // stride + 1
    ow = (Wd - k) // stride + 1
    win = np.lib.stride_tricks.sliding_window_view(x, (k, k), axis=(1, 2))[:, ::stride, ::stride][:, :oh, :ow]
    out = np.einsum("chwij,ocij->ohw", win, w, optimize=True)
    if b is not None:
        out += b[:, None, None]
    return out


def gn(x, name, groups=8, eps=1e-5):
    C, H, Wd = x.shape
    g = x.reshape(groups, -1)
    m = g.mean(1, keepdims=True)
    v = g.var(1, keepdims=True)
    g = (g - m) / np.sqrt(v + eps)
    x = g.reshape(C, H, Wd)
    return x * W[name + ".weight"][:, None, None] + W[name + ".bias"][:, None, None]


def silu(x):
    return x / (1 + np.exp(-x))


def linear(x, name):
    return W[name + ".weight"] @ x + W[name + ".bias"]


def resblock(x, emb, name):
    h = conv(silu(gn(x, name + ".norm1")), name + ".conv1")
    h = h + linear(silu(emb), name + ".emb")[:, None, None]
    h = conv(silu(gn(h, name + ".norm2")), name + ".conv2")
    skip = conv(x, name + ".skip", pad=0) if (name + ".skip.weight") in W else x
    return h + skip


def attn(x, name):
    C, H, Wd = x.shape
    qkv = conv(gn(x, name + ".norm"), name + ".qkv", pad=0).reshape(3, C, H * Wd)
    q, k, v = qkv[0].T, qkv[1].T, qkv[2].T
    a = q @ k.T / math.sqrt(C)
    a = np.exp(a - a.max(1, keepdims=True))
    a /= a.sum(1, keepdims=True)
    h = (a @ v).T.reshape(C, H, Wd)
    return x + conv(h, name + ".proj", pad=0)


def unshuffle(x, r=2):
    C, H, Wd = x.shape
    return x.reshape(C, H // r, r, Wd // r, r).transpose(0, 2, 4, 1, 3).reshape(C * r * r, H // r, Wd // r)


def shuffle(x, r=2):
    C, H, Wd = x.shape
    c = C // (r * r)
    return x.reshape(c, r, r, H, Wd).transpose(0, 3, 1, 4, 2).reshape(c, H * r, Wd * r)


def temb(t, dim=128):
    half = dim // 2
    freqs = np.exp(-math.log(10000) * np.arange(half) / half)
    a = t * freqs
    return np.concatenate([np.sin(a), np.cos(a)]).astype(np.float32)


def unet(x, t, y):
    e = temb(t)
    e = linear(silu(linear(e, "time_mlp.0")), "time_mlp.2") + W["class_emb.weight"][y]
    h = conv(unshuffle(x), "inc")
    skips = []
    for i in range(4):
        h = resblock(h, e, f"down.{i}")
        skips.append(h)
        if f"pool.{i}.weight" in W:
            h = conv(h, f"pool.{i}", stride=2, pad=1)
    h = resblock(attn(resblock(h, e, "mid1"), "mid_attn"), e, "mid2")
    for j in range(4):
        h = resblock(np.concatenate([h, skips.pop()]), e, f"up.{j}")
        if j < 3:
            h = h.repeat(2, 1).repeat(2, 2)
    h = conv(silu(gn(h, "out.0")), "out.2")
    return shuffle(h)


def alpha_bar(T=1000, s=0.008):
    f = lambda t: math.cos((t / T + s) / (1 + s) * math.pi / 2) ** 2
    betas = np.array([min(1 - f(i + 1) / f(i), 0.999) for i in range(T)])
    return np.cumprod(1 - betas)


def sample(y, seed=0, steps=50, T=1000):
    ab = alpha_bar(T)
    x = np.random.default_rng(seed).standard_normal((1, 64, 64)).astype(np.float32)
    ts = np.round(np.linspace(T - 1, 0, steps)).astype(int)
    for i, t in enumerate(ts):
        a_t = ab[t]
        a_p = ab[ts[i + 1]] if i + 1 < len(ts) else 1.0
        eps = unet(x, float(t), y)
        x0 = np.clip((x - math.sqrt(1 - a_t) * eps) / math.sqrt(a_t), -1, 1)
        eps = (x - math.sqrt(a_t) * x0) / math.sqrt(1 - a_t)
        x = (math.sqrt(a_p) * x0 + math.sqrt(1 - a_p) * eps).astype(np.float32)
    return x


if __name__ == "__main__":
    load(sys.argv[1])
    label = int(sys.argv[2])
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    out = sys.argv[4]
    x = sample(label, seed)
    arr = np.round((np.clip(x[0], -1, 1) + 1) * 127.5).astype(np.uint8)
    Image.fromarray(arr).resize((256, 256), Image.NEAREST).save(out)
    print("saved", out)
