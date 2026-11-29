import hashlib
import struct

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

MASK = 0xffffffff
PAIRS = [
    (0x5a17c0de, 0x11223344, 0x7c789564),
    (0x5a17c0de, 0xa5a5f00d, 0xd8468f29),
    (0x3c9e0b71, 0xcafe0001, 0xabf57a17),
    (0x3c9e0b71, 0x6e2d9a47, 0x8d69a822),
    (0xd24b6a05, 0x93c10f58, 0x21253098),
    (0xd24b6a05, 0x2b7f44e3, 0xe4d76d45),
]


def tea(v0, v1, key, rounds=32):
    s = 0
    delta = 0x9e3779b9
    for _ in range(rounds):
        s = (s + delta) & MASK
        v0 = (v0 + (((v1 << 4) + key[0]) ^ (v1 + s) ^ ((v1 >> 5) + key[1]))) & MASK
        v1 = (v1 + (((v0 << 4) + key[2]) ^ (v0 + s) ^ ((v0 >> 5) + key[3]))) & MASK
    return v0, v1


def xtea(v0, v1, key, rounds=32):
    s = 0
    delta = 0x9e3779b9
    for _ in range(rounds):
        v0 = (v0 + ((((v1 << 4) ^ (v1 >> 5)) + v1) ^ (s + key[s & 3]))) & MASK
        s = (s + delta) & MASK
        v1 = (v1 + ((((v0 << 4) ^ (v0 >> 5)) + v0) ^ (s + key[(s >> 11) & 3]))) & MASK
    return v0, v1


def words(data, endian):
    return struct.unpack((">" if endian == "be" else "<") + "4I", data)


materials = [b"ThetaMaint2026!", b"th3ta_s4fety_", b"FLAG{th3ta_s4fety_", b"Theta", b"ACP", b""]
keys = []
for material in materials:
    for source in (material.ljust(16, b"\0")[:16], hashlib.md5(material).digest(), hashlib.sha256(material).digest()[:16]):
        for endian in ("be", "le"):
            keys.append((material, endian, words(source, endian)))
keys.append((b"zero", "be", (0, 0, 0, 0)))

for fn in (tea, xtea):
    for material, endian, key in keys:
        for rounds in range(1, 65):
            for layout in range(6):
                got = []
                for session, challenge, expected in PAIRS:
                    dynamic = key
                    if layout == 0:
                        block = (session, challenge)
                    elif layout == 1:
                        block = (challenge, session)
                    elif layout == 2:
                        block = (challenge, 0)
                        dynamic = (session,) * 4
                    elif layout == 3:
                        block = (0, challenge)
                        dynamic = (session,) * 4
                    elif layout == 4:
                        block = (challenge, challenge)
                        dynamic = (session,) * 4
                    else:
                        block = (session, challenge)
                        dynamic = tuple(k ^ session for k in key)
                    out = fn(*block, dynamic, rounds)
                    got.append((out, expected))
                for half in (0, 1):
                    if all(out[half] == expected for out, expected in got):
                        print("MATCH", fn.__name__, material, endian, rounds, layout, half, key)
                    for post_name, post in (
                        ("xor-session", lambda v, s, c: v ^ s),
                        ("add-session", lambda v, s, c: (v + s) & MASK),
                        ("sub-session", lambda v, s, c: (v - s) & MASK),
                        ("xor-challenge", lambda v, s, c: v ^ c),
                        ("add-challenge", lambda v, s, c: (v + c) & MASK),
                    ):
                        if all(post(out[half], s, c) == expected for (out, expected), (s, c, _) in zip(got, PAIRS)):
                            print("POST MATCH", fn.__name__, material, endian, rounds, layout, half, post_name, key)
                folds = (
                    lambda o: o[0] ^ o[1],
                    lambda o: (o[0] + o[1]) & MASK,
                    lambda o: (o[0] - o[1]) & MASK,
                    lambda o: (o[1] - o[0]) & MASK,
                )
                for fold_no, fold in enumerate(folds):
                    if all(fold(out) == expected for out, expected in got):
                        print("FOLD MATCH", fn.__name__, material, endian, rounds, layout, fold_no, key)

for material in materials:
    base = material.ljust(16, b"\0")[:16]
    for key_mode in ("fixed", "session-repeat", "fixed-xor-session", "md5-base-session", "sha-base-session"):
        for block_mode in ("sc-repeat", "cs-repeat", "challenge-repeat", "sc-zero"):
            for out_off in range(0, 13):
                for post_mode in ("raw", "xor-session", "add-session", "xor-challenge", "add-challenge"):
                    ok = True
                    for session, challenge, expected in PAIRS:
                        if key_mode == "fixed":
                            key = base
                        elif key_mode == "session-repeat":
                            key = session.to_bytes(4, "big") * 4
                        elif key_mode == "fixed-xor-session":
                            key = bytes(b ^ session.to_bytes(4, "big")[i % 4] for i, b in enumerate(base))
                        elif key_mode == "md5-base-session":
                            key = hashlib.md5(material + session.to_bytes(4, "big")).digest()
                        else:
                            key = hashlib.sha256(material + session.to_bytes(4, "big")).digest()
                        if block_mode == "sc-repeat":
                            raw = session.to_bytes(4, "big") + challenge.to_bytes(4, "big")
                            block = raw * 2
                        elif block_mode == "cs-repeat":
                            raw = challenge.to_bytes(4, "big") + session.to_bytes(4, "big")
                            block = raw * 2
                        elif block_mode == "challenge-repeat":
                            block = challenge.to_bytes(4, "big") * 4
                        else:
                            block = session.to_bytes(4, "big") + challenge.to_bytes(4, "big") + b"\0" * 8
                        enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor().update(block)
                        value = int.from_bytes(enc[out_off:out_off + 4], "big")
                        if post_mode == "xor-session": value ^= session
                        elif post_mode == "add-session": value = (value + session) & MASK
                        elif post_mode == "xor-challenge": value ^= challenge
                        elif post_mode == "add-challenge": value = (value + challenge) & MASK
                        if value != expected:
                            ok = False
                            break
                    if ok:
                        print("AES MATCH", material, key_mode, block_mode, out_off, post_mode)
            for fold_mode in ("xor-be", "xor-le", "add-be", "add-le"):
                ok = True
                for session, challenge, expected in PAIRS:
                    if key_mode == "fixed": key = base
                    elif key_mode == "session-repeat": key = session.to_bytes(4, "big") * 4
                    elif key_mode == "fixed-xor-session": key = bytes(b ^ session.to_bytes(4, "big")[i % 4] for i, b in enumerate(base))
                    elif key_mode == "md5-base-session": key = hashlib.md5(material + session.to_bytes(4, "big")).digest()
                    else: key = hashlib.sha256(material + session.to_bytes(4, "big")).digest()
                    if block_mode == "sc-repeat": raw = session.to_bytes(4, "big") + challenge.to_bytes(4, "big"); block = raw * 2
                    elif block_mode == "cs-repeat": raw = challenge.to_bytes(4, "big") + session.to_bytes(4, "big"); block = raw * 2
                    elif block_mode == "challenge-repeat": block = challenge.to_bytes(4, "big") * 4
                    else: block = session.to_bytes(4, "big") + challenge.to_bytes(4, "big") + b"\0" * 8
                    enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor().update(block)
                    endian2 = "big" if fold_mode.endswith("be") else "little"
                    vals = [int.from_bytes(enc[i:i+4], endian2) for i in range(0, 16, 4)]
                    got = (vals[0] ^ vals[1] ^ vals[2] ^ vals[3]) if fold_mode.startswith("xor") else sum(vals) & MASK
                    if got != expected: ok = False; break
                if ok: print("AES FOLD MATCH", material, key_mode, block_mode, fold_mode)
