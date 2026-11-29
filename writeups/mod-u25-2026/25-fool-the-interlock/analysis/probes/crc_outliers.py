#!/usr/bin/env python3
from __future__ import annotations

import pathlib

from pcap_func_census import frames, payloads


ROOT = pathlib.Path(".metis-state/work/interlock-pcaps/captures")


def crc16(data: bytes, txid: int) -> int:
    value = 0xFFFF ^ (txid * 0x0101)
    for byte in data:
        value ^= byte << 8
        for _ in range(8):
            value = ((value << 1) ^ 0x1021) & 0xFFFF if value & 0x8000 else (value << 1) & 0xFFFF
    return value


def main() -> None:
    total = good = 0
    for path in sorted(ROOT.glob("*.pcap")):
        for packet_index, payload in enumerate(payloads(path)):
            for raw in frames(payload):
                total += 1
                expected = crc16(raw[:-2], raw[6])
                actual = int.from_bytes(raw[-2:], "big")
                if expected == actual:
                    good += 1
                else:
                    print(path.name, packet_index, raw.hex(), f"actual={actual:04x} expected={expected:04x} xor={actual ^ expected:04x}")
    print(f"good={good} total={total}")


if __name__ == "__main__":
    main()
