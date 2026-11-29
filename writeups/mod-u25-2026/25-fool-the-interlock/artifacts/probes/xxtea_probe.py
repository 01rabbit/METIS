#!/usr/bin/env python3
import hashlib
import itertools

M = 0xffffffff
P = [
    (0x5A17C0DE, 0x11223344, 0x7C789564),
    (0x5A17C0DE, 0xA5A5F00D, 0xD8468F29),
    (0x3C9E0B71, 0xCAFE0001, 0xABF57A17),
    (0x3C9E0B71, 0x6E2D9A47, 0x8D69A822),
    (0xD24B6A05, 0x93C10F58, 0x21253098),
    (0xD24B6A05, 0x2B7F44E3, 0xE4D76D45),
]
WORDS = (b"ThetaMaint2026!", b"th3ta_s4fety_", b"FLAG{th3ta_s4fety_", b"Theta", b"ACP", b"")


def enc(v, k, rounds):
    v = list(v); n = len(v); total = 0; z = v[-1]; delta = 0x9e3779b9
    for _ in range(rounds):
        total = (total + delta) & M; e = (total >> 2) & 3
        for p in range(n - 1):
            y = v[p + 1]
            mx = (((z >> 5 ^ y << 2) + (y >> 3 ^ z << 4)) ^ ((total ^ y) + (k[(p & 3) ^ e] ^ z))) & M
            v[p] = (v[p] + mx) & M; z = v[p]
        y = v[0]; p = n - 1
        mx = (((z >> 5 ^ y << 2) + (y >> 3 ^ z << 4)) ^ ((total ^ y) + (k[(p & 3) ^ e] ^ z))) & M
        v[p] = (v[p] + mx) & M; z = v[p]
    return tuple(v)


def dec(v, k, rounds):
    v = list(v); n = len(v); delta = 0x9e3779b9; total = (rounds * delta) & M; y = v[0]
    for _ in range(rounds):
        e = (total >> 2) & 3
        for p in range(n - 1, 0, -1):
            z = v[p - 1]
            mx = (((z >> 5 ^ y << 2) + (y >> 3 ^ z << 4)) ^ ((total ^ y) + (k[(p & 3) ^ e] ^ z))) & M
            v[p] = (v[p] - mx) & M; y = v[p]
        z = v[-1]; p = 0
        mx = (((z >> 5 ^ y << 2) + (y >> 3 ^ z << 4)) ^ ((total ^ y) + (k[(p & 3) ^ e] ^ z))) & M
        v[0] = (v[0] - mx) & M; y = v[0]; total = (total - delta) & M
    return tuple(v)


def keysets(s, endian):
    sb = s.to_bytes(4, endian)
    yield "session-repeat", (s,) * 4
    yield "session-bytes-repeat", tuple(int.from_bytes((sb * 4)[i:i+4], endian) for i in range(0, 16, 4))
    for word in WORDS:
        for label, raw in (("pad", word.ljust(16, b"\0")[:16]), ("md5", hashlib.md5(word).digest()), ("sha", hashlib.sha256(word).digest()[:16])):
            base = tuple(int.from_bytes(raw[i:i+4], endian) for i in range(0, 16, 4))
            yield f"{word!r}:{label}", base
            yield f"{word!r}:{label}:xor-s", tuple(x ^ s for x in base)


def main():
    for endian in ("big", "little"):
        for rounds in range(1, 65):
            for crypt_name, crypt in (("enc", enc), ("dec", dec)):
                for layout in range(8):
                    first_keys = list(keysets(P[0][0], endian))
                    for key_index, (key_name, _) in enumerate(first_keys):
                        results = []
                        for s, c, want in P:
                            k = list(keysets(s, endian))[key_index][1]
                            blocks = ((c, s), (s, c), (c, 0), (0, c), (c, c), (c, 0x0f), (0x0f, c), (c ^ s, s))
                            out = crypt(blocks[layout], k, rounds)
                            results.append((s, c, want, out))
                        funcs = (
                            ("v0", lambda s,c,o:o[0]), ("v1", lambda s,c,o:o[1]),
                            ("xor", lambda s,c,o:o[0]^o[1]), ("sum", lambda s,c,o:(o[0]+o[1])&M),
                            ("v0-xs", lambda s,c,o:o[0]^s), ("v1-xs", lambda s,c,o:o[1]^s),
                            ("v0-xc", lambda s,c,o:o[0]^c), ("v1-xc", lambda s,c,o:o[1]^c),
                        )
                        for out_name, fn in funcs:
                            if all(fn(s,c,o) == want for s,c,want,o in results):
                                print("MATCH", endian, rounds, crypt_name, layout, key_name, out_name)


if __name__ == "__main__": main()
