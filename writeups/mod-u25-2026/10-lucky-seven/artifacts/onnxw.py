"""Minimal ONNX initializer reader (no onnx package): returns {name: np.ndarray} for float32 tensors."""
import numpy as np


def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1
        r |= (c & 0x7F) << s; s += 7
        if c < 0x80:
            return r, i


def fields(b):
    i = 0
    while i < len(b):
        key, i = varint(b, i)
        f, wt = key >> 3, key & 7
        if wt == 0:
            v, i = varint(b, i)
        elif wt == 1:
            v = b[i:i + 8]; i += 8
        elif wt == 2:
            n, i = varint(b, i); v = b[i:i + n]; i += n
        elif wt == 5:
            v = b[i:i + 4]; i += 4
        else:
            raise ValueError(wt)
        yield f, wt, v


def tensors(path):
    b = open(path, "rb").read()
    graph = next(v for f, wt, v in fields(b) if f == 7)
    out = {}
    for f, wt, v in fields(graph):
        if f != 5:
            continue
        dims, name, raw, dt, fl = [], None, None, None, []
        for tf, twt, tv in fields(v):
            if tf == 1:
                if twt == 0:
                    dims.append(tv)
                else:
                    j = 0
                    while j < len(tv):
                        d, j = varint(tv, j); dims.append(d)
            elif tf == 2: dt = tv
            elif tf == 8: name = tv.decode()
            elif tf == 9: raw = tv
            elif tf == 4: fl.append(tv)
        if dt == 1 and raw is not None:
            out[name] = np.frombuffer(raw, dtype=np.float32).reshape(dims)
        elif dt == 7 and raw is not None:
            out[name] = np.frombuffer(raw, dtype=np.int64).reshape(dims)
    return out
