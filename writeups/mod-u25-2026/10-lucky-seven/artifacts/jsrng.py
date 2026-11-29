"""Reproduce sampler.js mulberry32 + Box-Muller normal stream as float32 noise."""
import math
import numpy as np


def js_randn(seed, n):
    a = seed & 0xFFFFFFFF
    def rand():
        nonlocal a
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = (((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF)
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296
    out = np.empty(n, dtype=np.float32)
    for i in range(n):
        u = 1 - rand()
        out[i] = math.sqrt(-2 * math.log(u)) * math.cos(2 * math.pi * rand())
    return out
