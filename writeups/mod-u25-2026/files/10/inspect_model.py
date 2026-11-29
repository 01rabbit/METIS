import argparse
import math

import cv2
import numpy as np


T = 1000


def alpha_bar_schedule(s: float = 0.008) -> np.ndarray:
    f = lambda t: math.cos(((t / T + s) / (1 + s)) * math.pi / 2) ** 2
    betas = np.array(
        [np.float32(min(1 - f(i + 1) / f(i), 0.999)) for i in range(T)],
        dtype=np.float32,
    )
    return np.cumprod(1 - betas, dtype=np.float32)


def mulberry_randn(seed: int, count: int) -> np.ndarray:
    a = seed & 0xFFFFFFFF
    out = np.empty(count, dtype=np.float32)
    for i in range(count):
        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        u1 = 1.0 - ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0

        a = (a + 0x6D2B79F5) & 0xFFFFFFFF
        t = a
        t = ((t ^ (t >> 15)) * (t | 1)) & 0xFFFFFFFF
        t ^= (t + (((t ^ (t >> 7)) * (t | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        u2 = ((t ^ (t >> 14)) & 0xFFFFFFFF) / 4294967296.0
        out[i] = math.sqrt(-2 * math.log(u1)) * math.cos(2 * math.pi * u2)
    return out


def sample(net: cv2.dnn.Net, label: int, seed: int, steps: int = 50) -> np.ndarray:
    ab = alpha_bar_schedule()
    x = mulberry_randn(seed, 64 * 64).reshape(1, 1, 64, 64)
    ts = np.rint(np.linspace(T - 1, 0, steps)).astype(np.int32)
    y = np.array([label], dtype=np.int32)
    for i, ti in enumerate(ts):
        net.setInput(x, "x")
        net.setInput(np.array([ti], dtype=np.int32), "t")
        net.setInput(y, "y")
        eps = net.forward("eps")
        at = float(ab[ti])
        ap = float(ab[ts[i + 1]]) if i + 1 < len(ts) else 1.0
        sa, s1a = math.sqrt(at), math.sqrt(1 - at)
        x0 = np.clip((x - s1a * eps) / sa, -1, 1)
        e = (x - sa * x0) / s1a
        x = (math.sqrt(ap) * x0 + math.sqrt(1 - ap) * e).astype(np.float32)
    return x[0, 0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    net = cv2.dnn.readNetFromONNX("extracted/web/model.onnx")
    image = sample(net, args.label, args.seed)
    pixels = np.rint((np.clip(image, -1, 1) + 1) * 127.5).astype(np.uint8)
    cv2.imwrite(args.out, pixels)


if __name__ == "__main__":
    main()
