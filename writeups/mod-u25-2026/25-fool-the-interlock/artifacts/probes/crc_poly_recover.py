#!/usr/bin/env python3
from __future__ import annotations

import itertools


SESSIONS = [
    ((0x11223344, 0x51, 0x7C789564), (0xA5A5F00D, 0x55, 0xD8468F29), 0x5A17C0DE),
    ((0xCAFE0001, 0x59, 0xABF57A17), (0x6E2D9A47, 0x5D, 0x8D69A822), 0x3C9E0B71),
    ((0x93C10F58, 0x61, 0x21253098), (0x2B7F44E3, 0x65, 0xE4D76D45), 0xD24B6A05),
]


def pmod(a: int, b: int) -> int:
    while a.bit_length() >= b.bit_length():
        a ^= b << (a.bit_length() - b.bit_length())
    return a


def pgcd(a: int, b: int) -> int:
    while b:
        a, b = b, pmod(a, b)
    return a


def bitrev(value: int, width: int) -> int:
    return int(f"{value:0{width}b}"[::-1], 2)


def rev8(data: bytes) -> bytes:
    return bytes(bitrev(x, 8) for x in data)


def forms(challenge: int, tx: int, session: int) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for endian in ("big", "little"):
        c = challenge.to_bytes(4, endian)
        s = session.to_bytes(4, endian)
        fields = {
            "c": c,
            "s": s,
            "tx": bytes((tx,)),
            "rtx": bytes(((tx + 1) & 0xFF,)),
            "op": b"\x0f",
            "write": bytes.fromhex("0b00002300"),
            "regs": bytes.fromhex("460c"),
            "chdr": bytes.fromhex("5ac3123f0004") + bytes((tx,)),
            "rhdr": bytes.fromhex("5ac310300005") + bytes(((tx + 1) & 0xFF,)),
        }
        layouts = [
            ("c",), ("tx", "c"), ("c", "tx"), ("rtx", "op", "c"),
            ("op", "c", "rtx"), ("s", "c"), ("c", "s"),
            ("s", "tx", "c"), ("tx", "s", "c"), ("s", "c", "tx"),
            ("chdr", "c"), ("rhdr", "op", "c"),
            ("write", "s", "tx", "c"), ("s", "c", "regs", "rtx"),
        ]
        for layout in layouts:
            out[endian + ":" + "+".join(layout)] = b"".join(fields[x] for x in layout)
    return out


def main() -> None:
    names = forms(0, 0, 0).keys()
    for name in names:
        for input_transform in ("raw", "rev8", "reverse-bytes", "reverse-all"):
            for output_transform in ("raw", "rev32", "bswap", "bswap-rev32"):
                divisibles = []
                for first, second, session in SESSIONS:
                    a = forms(first[0], first[1], session)[name]
                    b = forms(second[0], second[1], session)[name]
                    delta = bytes(x ^ y for x, y in zip(a, b))
                    if input_transform == "rev8": delta = rev8(delta)
                    elif input_transform == "reverse-bytes": delta = delta[::-1]
                    elif input_transform == "reverse-all": delta = rev8(delta)[::-1]
                    din = int.from_bytes(delta, "big")
                    dout = first[2] ^ second[2]
                    if output_transform == "rev32": dout = bitrev(dout, 32)
                    elif output_transform == "bswap": dout = int.from_bytes(dout.to_bytes(4, "big"), "little")
                    elif output_transform == "bswap-rev32": dout = bitrev(int.from_bytes(dout.to_bytes(4, "big"), "little"), 32)
                    divisibles.append((din << 32) ^ dout)
                g = pgcd(pgcd(divisibles[0], divisibles[1]), divisibles[2])
                degree = g.bit_length() - 1
                if degree >= 24:
                    print(name, input_transform, output_transform, hex(g), degree)


if __name__ == "__main__":
    main()
