"""ぎょぎょぎょAI watermark reference implementation (key not included).

Toy bigram language model + Kirchenbauer et al. (2023) style "green list"
watermark. Words are display labels only; every computation uses token IDs
(the 0-based line number in vocab.txt).
"""
import hashlib
import hmac
import warnings
from pathlib import Path

import numpy as np

V = 512
GAMMA = 0.25
DELTA = 2.0
GREEN_SIZE = int(GAMMA * V)  # 128
BASE_SEED = 20260925
BASE_SIGMA = 2.0
# SHA-256 of base_logits() as little-endian float64 (NumPy's RNG stream is not
# guaranteed to be identical across versions, so we check it)
BASE_SHA256 = "bd0cbd0aa29dbea897aec214b7f9004517fab477ba62e905f13e75a65c1f160f"

_VOCAB_PATH = Path(__file__).with_name("vocab.txt")
_vocab = None
_index = None


def vocab():
    global _vocab, _index
    if _vocab is None:
        _vocab = _VOCAB_PATH.read_text(encoding="utf-8").split()
        assert len(_vocab) == V, f"vocab.txt must have {V} words"
        _index = {w: i for i, w in enumerate(_vocab)}
    return _vocab


def encode(words):
    """words (str or list of str) -> list of token IDs"""
    vocab()
    if isinstance(words, str):
        words = words.split()
    return [_index[w] for w in words]


def decode(ids):
    """list of token IDs -> space separated words"""
    v = vocab()
    return " ".join(v[i] for i in ids)


def load_texts(path):
    """one text per line -> list of ID lists"""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return [encode(line) for line in lines if line.strip()]


# ---------------------------------------------------------------- base model
def base_logits():
    """Public base model weights: logits[prev, next]."""
    logits = np.random.default_rng(BASE_SEED).normal(0, BASE_SIGMA, (V, V))
    if hashlib.sha256(logits.astype("<f8").tobytes()).hexdigest() != BASE_SHA256:
        warnings.warn(
            f"base model differs from the official one (NumPy {np.__version__}); "
            "results may be wrong. Try another NumPy version (made with 2.5.3)."
        )
    return logits


def softmax(x):
    x = x - x.max(axis=-1, keepdims=True)
    e = np.exp(x)
    return e / e.sum(axis=-1, keepdims=True)


def base_probs():
    """P_base(next | prev), shape (V, V)"""
    return softmax(base_logits())


# ----------------------------------------------------------------- watermark
def green_seed(key: bytes, prev: int) -> int:
    d = hmac.new(key, prev.to_bytes(2, "big"), hashlib.sha256).digest()
    return int.from_bytes(d[:8], "big")


def green_list(key: bytes, prev: int):
    """Green token IDs for context `prev` (depends only on the previous token: h=1)."""
    perm = np.random.default_rng(green_seed(key, prev)).permutation(V)
    return perm[:GREEN_SIZE]


def green_mask(key: bytes):
    """Boolean matrix mask[prev, next] = next is green after prev."""
    mask = np.zeros((V, V), dtype=bool)
    for prev in range(V):
        mask[prev, green_list(key, prev)] = True
    return mask


def watermarked_probs(key: bytes):
    """P_wm(next | prev): logits + DELTA on green tokens."""
    return softmax(base_logits() + DELTA * green_mask(key))


# ---------------------------------------------------------------- generation
def generate(n_tokens, rng, key=None):
    """Sample one text of n_tokens IDs. key=None -> base model only."""
    probs = base_probs() if key is None else watermarked_probs(key)
    return sample(probs, n_tokens, rng)


def sample(probs, n_tokens, rng):
    cdf = np.cumsum(probs, axis=1)
    ids = [int(rng.integers(V))]
    for u in rng.random(n_tokens - 1):
        row = cdf[ids[-1]]
        ids.append(int(min(np.searchsorted(row, u * row[-1], side="right"), V - 1)))
    return ids


# ----------------------------------------------------------------- detection
def detect(ids, key: bytes):
    """Standard z-score detection (requires the secret key)."""
    mask = green_mask(key)
    hits = sum(mask[a, b] for a, b in zip(ids, ids[1:]))
    t = len(ids) - 1
    return (hits - GAMMA * t) / np.sqrt(t * GAMMA * (1 - GAMMA))
