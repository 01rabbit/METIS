#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import hmac
import itertools
import zlib


ROWS = [
    ("5a17c0de", "11223344", "7c789564", "4d5b4600", "81b41800", "dd460c00", 0x51),
    ("5a17c0de", "a5a5f00d", "d8468f29", "a19f4500", "0ab31800", "25b40b00", 0x55),
    ("3c9e0b71", "cafe0001", "abf57a17", "1eb44500", "a6a81800", "91140c00", 0x59),
    ("3c9e0b71", "6e2d9a47", "8d69a822", "51524600", "8a481900", "69d30b00", 0x5D),
    ("d24b6a05", "93c10f58", "21253098", "6e264600", "0c551900", "f2450c00", 0x61),
    ("d24b6a05", "2b7f44e3", "e4d76d45", "39f54500", "5e2d1900", "fd070c00", 0x65),
]


def components(row: tuple[str, ...]) -> dict[str, bytes]:
    session, challenge, _, rega, regb, regc, txid = row
    s, c, a, b, d = map(bytes.fromhex, (session, challenge, rega, regb, regc))
    return {
        "s": s, "c": c, "a": a, "b": b, "d": d,
        "a2": a[:2], "b2": b[:2], "d2": d[:2],
        "abc": a + b + d, "abc2": a[:2] + b[:2] + d[:2],
        "tx": bytes((txid,)), "op": b"\x0f",
    }


def reductions(data: bytes) -> set[int]:
    out: set[int] = set()
    for offset in range(len(data) - 3):
        out.add(int.from_bytes(data[offset:offset + 4], "big"))
        out.add(int.from_bytes(data[offset:offset + 4], "little"))
    if len(data) >= 4:
        for endian in ("big", "little"):
            words = [int.from_bytes(data[i:i + 4], endian) for i in range(0, len(data) - 3, 4)]
            x = 0
            for word in words:
                x ^= word
            out.add(x)
            out.add(sum(words) & 0xFFFFFFFF)
    return out


def main() -> None:
    records = [(components(row), int(row[2], 16)) for row in ROWS]
    messages: list[tuple[str, list[bytes]]] = []
    message_atoms = ("s", "c", "abc", "abc2", "tx", "op")
    for length in range(1, 5):
        for parts in itertools.permutations(message_atoms, length):
            if "c" not in parts:
                continue
            messages.append(("+".join(parts), [b"".join(c[p] for p in parts) for c, _ in records]))
    keys = [("none", [b""] * 6)]
    key_atoms = ("s", "abc", "abc2", "a", "b", "d", "a2", "b2", "d2", "tx", "op")
    for length in range(1, 3):
        for parts in itertools.permutations(key_atoms, length):
            keys.append(("+".join(parts), [b"".join(c[p] for p in parts) for c, _ in records]))
    algorithms = tuple(a for a in hashlib.algorithms_available if not a.startswith("shake"))
    for message_name, message_values in messages:
        for key_name, key_values in keys:
            for algorithm in algorithms:
                for mode in ("plain", "hmac"):
                    digests: list[bytes] = []
                    try:
                        for message, key in zip(message_values, key_values):
                            digests.append(hashlib.new(algorithm, key + message).digest() if mode == "plain" else hmac.new(key, message, algorithm).digest())
                    except (ValueError, TypeError):
                        continue
                    if all(want in reductions(digest) for digest, (_, want) in zip(digests, records)):
                        print("HASH", message_name, key_name, algorithm, mode)
            crc = [zlib.crc32(key + message) & 0xFFFFFFFF for key, message in zip(key_values, message_values)]
            if all(value == want for value, (_, want) in zip(crc, records)):
                print("CRC", message_name, key_name)


if __name__ == "__main__":
    main()
