import hashlib
import hmac
import itertools

P = [
    (0x5a17c0de, 0x11223344, 0x7c789564),
    (0x5a17c0de, 0xa5a5f00d, 0xd8468f29),
    (0x3c9e0b71, 0xcafe0001, 0xabf57a17),
    (0x3c9e0b71, 0x6e2d9a47, 0x8d69a822),
    (0xd24b6a05, 0x93c10f58, 0x21253098),
    (0xd24b6a05, 0x2b7f44e3, 0xe4d76d45),
]


def enc(x, endian):
    return x.to_bytes(4, endian)


fixed = [b"FLAG{th3ta_s4fety_", b"ThetaMaint2026!", b"th3ta_s4fety_", b"ACP", b"Theta", b""]
hashes = [hashlib.md5, hashlib.sha1, hashlib.sha224, hashlib.sha256, hashlib.sha384, hashlib.sha512, hashlib.blake2s, hashlib.blake2b]

for send, cend, rend in itertools.product(("big", "little"), repeat=3):
    for order in ("sc", "cs", "c", "s"):
        for kname in ("session", "session-repeat", "fixed", "fixed+session", "hash-fixed+session"):
            for base in fixed:
                for hf in hashes:
                    for mode in ("plain", "hmac", "blake-keyed"):
                        outs = []
                        valid = True
                        for s, c, r in P:
                            sb, cb = enc(s, send), enc(c, cend)
                            msg = {"sc": sb + cb, "cs": cb + sb, "c": cb, "s": sb}[order]
                            if kname == "session": key = sb
                            elif kname == "session-repeat": key = sb * 4
                            elif kname == "fixed": key = base
                            elif kname == "fixed+session": key = base + sb
                            else: key = hashlib.sha256(base + sb).digest()
                            try:
                                if mode == "plain": dig = hf(key + msg).digest()
                                elif mode == "hmac": dig = hmac.new(key, msg, hf).digest()
                                elif hf is hashlib.blake2s: dig = hashlib.blake2s(msg, key=key[:32]).digest()
                                elif hf is hashlib.blake2b: dig = hashlib.blake2b(msg, key=key[:64]).digest()
                                else:
                                    valid = False
                                    break
                            except Exception:
                                valid = False
                                break
                            outs.append((dig, enc(r, rend)))
                        if not valid: continue
                        for off in range(len(outs[0][0]) - 3):
                            if all(d[off:off+4] == target for d, target in outs):
                                print("MATCH", send, cend, rend, order, kname, base, hf().name, mode, off)
