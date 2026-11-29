#!/usr/bin/env python3
from __future__ import annotations

import pathlib

from pcap_func_census import frames, payloads


ROOT = pathlib.Path(".metis-state/work/interlock-pcaps/captures")


def main() -> None:
    for path in sorted(ROOT.glob("tap*2026-10-20.pcap")):
        rows: list[tuple[int, int, bytes]] = []
        for payload in payloads(path):
            for raw in frames(payload):
                if raw[2:4] != b"\x12\x81" or len(raw[7:-2]) != 5:
                    continue
                body = raw[7:-2]
                rows.append((raw[6], body[0], body[1:]))
        if not rows:
            continue
        print(path.name)
        for txid, reg, value in sorted(set(rows)):
            print(f"  tx={txid:02x} reg={reg:02x} value={value.hex()}")


if __name__ == "__main__":
    main()
