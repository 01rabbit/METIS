#!/usr/bin/env python3
import hashlib
import hmac
import itertools

P = [
    (0x5A17C0DE, 0x11223344, 0x51, 0x7C789564),
    (0x5A17C0DE, 0xA5A5F00D, 0x55, 0xD8468F29),
    (0x3C9E0B71, 0xCAFE0001, 0x59, 0xABF57A17),
    (0x3C9E0B71, 0x6E2D9A47, 0x5D, 0x8D69A822),
    (0xD24B6A05, 0x93C10F58, 0x61, 0x21253098),
    (0xD24B6A05, 0x2B7F44E3, 0x65, 0xE4D76D45),
]
ALGS = ("md5", "sha1", "sha224", "sha256", "sha384", "sha512", "sha3_224", "sha3_256", "sha3_384", "sha3_512")


def forms(s, c, tx):
    sb, sl = s.to_bytes(4, "big"), s.to_bytes(4, "little")
    cb, cl = c.to_bytes(4, "big"), c.to_bytes(4, "little")
    atoms = {
        "sb": sb, "sl": sl, "cb": cb, "cl": cl, "tx": bytes((tx,)),
        "rtx": bytes(((tx + 1) & 255,)), "op": b"\x0f",
        "write": bytes.fromhex("0b00002300"), "regs": bytes.fromhex("460c"),
        "sh": f"{s:08x}".encode(), "ch": f"{c:08x}".encode(),
        "sH": f"{s:08X}".encode(), "cH": f"{c:08X}".encode(),
    }
    out = dict(atoms)
    for a, b in itertools.permutations(atoms, 2):
        out[a + "+" + b] = atoms[a] + atoms[b]
    return out


def reduced(d, s, c):
    out = {}
    for off in range(len(d) - 3):
        for e in ("big", "little"):
            v = int.from_bytes(d[off:off + 4], e)
            out[(off, e, "raw")] = v
            out[(off, e, "xs")] = v ^ s
            out[(off, e, "xc")] = v ^ c
    for e in ("big", "little"):
        words = [int.from_bytes(d[i:i+4], e) for i in range(0, len(d) - 3, 4)]
        x = 0
        for w in words: x ^= w
        out[(0, e, "fold-xor")] = x
        out[(0, e, "fold-sum")] = sum(words) & 0xffffffff
    return out


def main():
    datasets = [forms(s, c, tx) for s, c, tx, _ in P]
    names = list(datasets[0])
    key_names = [n for n in names if n in ("sb", "sl", "cb", "cl", "sh", "ch", "sH", "cH") or "+" in n]
    msg_names = names
    for kn in key_names:
        for mn in msg_names:
            for alg in ALGS:
                outputs = []
                for row, data in zip(P, datasets):
                    s, c, tx, want = row
                    outputs.append(reduced(hmac.new(data[kn], data[mn], alg).digest(), s, c))
                for red in set.intersection(*(set(x) for x in outputs)):
                    if all(out[red] == row[3] for out, row in zip(outputs, P)):
                        print("HMAC MATCH", kn, mn, alg, red)


if __name__ == "__main__": main()
