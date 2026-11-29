"""Reproduce torch.randn(N) on CPU with torch.Generator().manual_seed(seed) (mt19937 + 16-wide Box-Muller)."""
import numpy as np


def torch_randn(seed, n):
    bg = np.random.MT19937(0)
    bg._legacy_seeding(seed)
    raw = bg.random_raw(n).astype(np.uint64)
    u = ((raw & ((1 << 24) - 1)).astype(np.float64) * (2.0 ** -24)).astype(np.float32)
    out = np.empty(n, dtype=np.float32)
    for i in range(0, n - n % 16, 16):
        u1 = 1 - u[i:i + 8].astype(np.float32)
        u2 = u[i + 8:i + 16]
        r = np.sqrt(-2 * np.log(u1))
        th = 2 * np.pi * u2
        out[i:i + 8] = r * np.cos(th)
        out[i + 8:i + 16] = r * np.sin(th)
    return out
