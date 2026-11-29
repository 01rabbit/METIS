#!/usr/bin/env python3
import hashlib
import hmac
import itertools
import struct


P = [
    (0x5A17C0DE, 0x11223344, 0x51, 0x7C789564),
    (0x5A17C0DE, 0xA5A5F00D, 0x55, 0xD8468F29),
    (0x3C9E0B71, 0xCAFE0001, 0x59, 0xABF57A17),
    (0x3C9E0B71, 0x6E2D9A47, 0x5D, 0x8D69A822),
    (0xD24B6A05, 0x93C10F58, 0x61, 0x21253098),
    (0xD24B6A05, 0x2B7F44E3, 0x65, 0xE4D76D45),
]

ALGS = sorted(set(hashlib.algorithms_available) - {"shake_128", "shake_256"})
WORDS = [
    b"", b"ThetaMaint2026!", b"Theta", b"theta", b"ACP", b"acp",
    b"interlock", b"safety", b"isolation", b"th3ta_s4fety_",
    b"⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/artifacts/probes/expanded_hash_probe.py#1⟧", b"app", b"mon-01",
]


def parts(s: int, c: int, tx: int, endian: str) -> dict[str, bytes]:
    sb = s.to_bytes(4, endian)
    cb = c.to_bytes(4, endian)
    return {
        "s": sb,
        "c": cb,
        "tx": bytes((tx,)),
        "op": b"\x0f",
        "write": bytes.fromhex("0b00002300"),
        "regs": bytes.fromhex("0a460c0c"),
        "func": b"\x30",
        "hdr": bytes.fromhex("5ac310300005") + bytes(((tx + 1) & 0xFF,)),
    }


def messages(s: int, c: int, tx: int) -> list[tuple[str, bytes]]:
    out: list[tuple[str, bytes]] = []
    for endian in ("big", "little"):
        p = parts(s, c, tx, endian)
        for n in range(1, 5):
            for names in itertools.permutations(p, n):
                if "c" not in names:
                    continue
                out.append((endian + ":" + "+".join(names), b"".join(p[k] for k in names)))
    return out


def reductions(d: bytes, s: int, c: int) -> dict[str, int]:
    values: dict[str, int] = {}
    for off in range(len(d) - 3):
        for endian in ("big", "little"):
            v = int.from_bytes(d[off:off + 4], endian)
            values[f"slice:{off}:{endian}"] = v
            values[f"slice-xor-s:{off}:{endian}"] = v ^ s
            values[f"slice-xor-c:{off}:{endian}"] = v ^ c
            values[f"slice-add-s:{off}:{endian}"] = (v + s) & 0xFFFFFFFF
            values[f"slice-add-c:{off}:{endian}"] = (v + c) & 0xFFFFFFFF
    for endian in ("big", "little"):
        usable = d[:len(d) // 4 * 4]
        words = [int.from_bytes(usable[i:i + 4], endian) for i in range(0, len(usable), 4)]
        if words:
            x = 0
            for w in words:
                x ^= w
            values[f"xor-fold:{endian}"] = x
            values[f"sum-fold:{endian}"] = sum(words) & 0xFFFFFFFF
    return values


def digest(alg: str, mode: str, key: bytes, msg: bytes) -> bytes | None:
    try:
        if mode == "plain-prefix":
            return hashlib.new(alg, key + msg).digest()
        if mode == "plain-suffix":
            return hashlib.new(alg, msg + key).digest()
        return hmac.new(key, msg, alg).digest()
    except (ValueError, TypeError):
        return None


def main() -> None:
    datasets = [messages(s, c, tx) for s, c, tx, _ in P]
    assert all(len(x) == len(datasets[0]) for x in datasets)
    for idx in range(len(datasets[0])):
        name = datasets[0][idx][0]
        msgs = [x[idx][1] for x in datasets]
        for alg in ALGS:
            for mode in ("plain-prefix", "plain-suffix", "hmac"):
                for key_kind in ("word", "session", "session-repeat", "word-session"):
                    word_iter = WORDS if key_kind in ("word", "word-session") else [b""]
                    for word in word_iter:
                        outs = []
                        valid = True
                        for (s, c, tx, expected), msg in zip(P, msgs):
                            sb = s.to_bytes(4, "big")
                            key = {
                                "word": word,
                                "session": sb,
                                "session-repeat": sb * 4,
                                "word-session": word + sb,
                            }[key_kind]
                            d = digest(alg, mode, key, msg)
                            if d is None or len(d) < 4:
                                valid = False
                                break
                            outs.append(reductions(d, s, c))
                        if not valid:
                            continue
                        common = set.intersection(*(set(x) for x in outs))
                        for red in common:
                            if all(out[red] == row[3] for out, row in zip(outs, P)):
                                print("MATCH", name, alg, mode, key_kind, word, red)


if __name__ == "__main__":
    main()
