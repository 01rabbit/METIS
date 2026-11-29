#!/usr/bin/env python3
import hashlib
import hmac
import itertools
import zlib

P = [
    (0x5A17C0DE, 0x11223344, 0x51, 0x7C789564),
    (0x5A17C0DE, 0xA5A5F00D, 0x55, 0xD8468F29),
    (0x3C9E0B71, 0xCAFE0001, 0x59, 0xABF57A17),
    (0x3C9E0B71, 0x6E2D9A47, 0x5D, 0x8D69A822),
    (0xD24B6A05, 0x93C10F58, 0x61, 0x21253098),
    (0xD24B6A05, 0x2B7F44E3, 0x65, 0xE4D76D45),
]


def crc16(data: bytes, txid: int) -> int:
    value = 0xFFFF ^ (txid * 0x0101)
    for byte in data:
        value ^= byte << 8
        for _ in range(8):
            value = ((value << 1) ^ 0x1021) & 0xFFFF if value & 0x8000 else (value << 1) & 0xFFFF
    return value


def frame(kind: int, func: int, txid: int, body: bytes) -> bytes:
    raw = b"\x5a\xc3" + bytes((kind, func)) + len(body).to_bytes(2, "big") + bytes((txid,)) + body
    return raw + crc16(raw, txid).to_bytes(2, "big")


def crc_generic(data: bytes, poly: int, reflected: bool) -> int:
    value = 0xFFFFFFFF
    if reflected:
        for byte in data:
            value ^= byte
            for _ in range(8):
                value = (value >> 1) ^ poly if value & 1 else value >> 1
    else:
        for byte in data:
            value ^= byte << 24
            for _ in range(8):
                value = ((value << 1) ^ poly) & 0xFFFFFFFF if value & 0x80000000 else (value << 1) & 0xFFFFFFFF
    return value ^ 0xFFFFFFFF


records = []
for session, challenge, qtx, expected in P:
    wtx = (qtx - 1) & 255
    frames = {
        "wq": frame(0x10, 0x10, wtx, bytes.fromhex("0b00002300")),
        "wr": frame(0x12, 0x90, wtx, b"\0" + session.to_bytes(4, "big")),
        "cq": frame(0x10, 0x3F, qtx, b"\0" * 4),
        "cr": frame(0x12, 0x3F, qtx, challenge.to_bytes(4, "big")),
    }
    records.append((frames, expected))

slices = {
    "full": lambda x: x,
    "nocrc": lambda x: x[:-2],
    "nosync": lambda x: x[2:],
    "data": lambda x: x[2:-2],
    "txbody": lambda x: x[6:-2],
    "body": lambda x: x[7:-2],
}
funcs = {
    "ieee": lambda d: zlib.crc32(d) & 0xFFFFFFFF,
    "crc32c": lambda d: crc_generic(d, 0x82F63B78, True),
    "koopman": lambda d: crc_generic(d, 0xEB31D82E, True),
    "crc32q": lambda d: crc_generic(d, 0x814141AB, False),
}

for length in range(1, 5):
    for labels in itertools.permutations(("wq", "wr", "cq", "cr"), length):
        for slice_names in itertools.product(slices, repeat=length):
            blobs = [b"".join(slices[sn](frames[label]) for label, sn in zip(labels, slice_names)) for frames, _ in records]
            for name, fn in funcs.items():
                values = [fn(blob) for blob in blobs]
                expected = [want for _, want in records]
                for transform in ("eq", "swap", "xor-session", "xor-challenge"):
                    got = []
                    for value, (session, challenge, _, _) in zip(values, P):
                        if transform == "swap": value = int.from_bytes(value.to_bytes(4, "big"), "little")
                        elif transform == "xor-session": value ^= session
                        elif transform == "xor-challenge": value ^= challenge
                        got.append(value & 0xFFFFFFFF)
                    if got == expected:
                        print("CRC MATCH", name, labels, slice_names, transform)

keys = [b"ThetaMaint2026!", b"th3ta_s4fety_", b"⟦answer:writeups/mod-u25-2026/25-fool-the-interlock/artifacts/probes/transcript_probe.py#1⟧"]
for labels in (("wr", "cr"), ("wq", "wr", "cq", "cr"), ("cr", "wr"), ("cq", "cr")):
    for slice_names in itertools.product(slices, repeat=len(labels)):
        blobs = [b"".join(slices[sn](frames[label]) for label, sn in zip(labels, slice_names)) for frames, _ in records]
        for key in keys:
            for alg in ("md5", "sha1", "sha256", "sha512"):
                outputs = [hmac.new(key, blob, alg).digest() for blob in blobs]
                for off in range(len(outputs[0]) - 3):
                    for endian in ("big", "little"):
                        if all(int.from_bytes(out[off:off+4], endian) == want for out, (_, want) in zip(outputs, records)):
                            print("HMAC MATCH", labels, slice_names, key, alg, off, endian)
