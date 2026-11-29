#!/usr/bin/env python3
import hashlib
import hmac
import itertools

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.cmac import CMAC

P = [
    (0x5A17C0DE, 0x11223344, 0x51, 0x7C789564),
    (0x5A17C0DE, 0xA5A5F00D, 0x55, 0xD8468F29),
    (0x3C9E0B71, 0xCAFE0001, 0x59, 0xABF57A17),
    (0x3C9E0B71, 0x6E2D9A47, 0x5D, 0x8D69A822),
    (0xD24B6A05, 0x93C10F58, 0x61, 0x21253098),
    (0xD24B6A05, 0x2B7F44E3, 0x65, 0xE4D76D45),
]
WORDS = [
    b"ThetaMaint2026!", b"app", b"theta", b"Theta", b"THETA", b"Theta2026",
    b"ThetaSafety2026", b"th3ta_s4fety_", b"FLAG{th3ta_s4fety_",
    b"q8n3vx0d7kz2mb}", b"q8n3vx0d7kz2mb", b"yakin_k_theta", b"mon-01",
    b"interlock", b"safety", b"ACP", b"0f",
]


def serials(s: int, c: int, t: int) -> list[bytes]:
    out = []
    for e in ("big", "little"):
        sb, cb = s.to_bytes(4, e), c.to_bytes(4, e)
        parts = (sb, cb, bytes((t,)), bytes(((t + 1) & 255,)), b"\x0f")
        for n in (2, 3, 4):
            for seq in itertools.permutations(parts, n):
                if sb in seq and cb in seq:
                    out.append(b"".join(seq))
    return out


def chunks(raw: bytes):
    for i in range(len(raw) - 3):
        yield int.from_bytes(raw[i:i + 4], "big")
        yield int.from_bytes(raw[i:i + 4], "little")


def main() -> None:
    for word in WORDS:
        for key in (word[:16].ljust(16, b"\0"), hashlib.md5(word).digest(), hashlib.sha256(word).digest()[:16]):
            datasets = [serials(s, c, t) for s, c, t, _ in P]
            for idx in range(min(map(len, datasets))):
                messages = [items[idx] for items in datasets]
                expected = [row[3] for row in P]
                for name in ("md5", "sha1", "sha256", "sha512"):
                    outputs = [hmac.new(word, msg, name).digest() for msg in messages]
                    if any(all(v == want for v, want in zip(values, expected)) for values in zip(*(list(chunks(o)) for o in outputs))):
                        print("HMAC MATCH", word, name, idx)
                blocks = [(msg * (16 // len(msg) + 1))[:16] for msg in messages]
                for decrypt in (False, True):
                    outputs = []
                    for block in blocks:
                        cipher = Cipher(algorithms.AES(key), modes.ECB())
                        ctx = cipher.decryptor() if decrypt else cipher.encryptor()
                        outputs.append(ctx.update(block) + ctx.finalize())
                    if any(all(v == want for v, want in zip(values, expected)) for values in zip(*(list(chunks(o)) for o in outputs))):
                        print("AES MATCH", word, idx, decrypt, key.hex())
                outputs = []
                for msg in messages:
                    mac = CMAC(algorithms.AES(key)); mac.update(msg); outputs.append(mac.finalize())
                if any(all(v == want for v, want in zip(values, expected)) for values in zip(*(list(chunks(o)) for o in outputs))):
                    print("CMAC MATCH", word, idx, key.hex())


if __name__ == "__main__":
    main()
