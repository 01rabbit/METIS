#!/usr/bin/env python3
from __future__ import annotations

import collections
import pathlib
import subprocess


ROOT = pathlib.Path(".metis-state/work/interlock-pcaps/captures")


def payloads(path: pathlib.Path) -> list[bytes]:
    proc = subprocess.run(
        ["tshark", "-r", str(path), "-Y", "tcp.payload", "-T", "fields", "-e", "tcp.payload"],
        check=True,
        capture_output=True,
        text=True,
    )
    out = []
    for line in proc.stdout.splitlines():
        for value in line.split(","):
            value = value.replace(":", "").strip()
            if value:
                out.append(bytes.fromhex(value))
    return out


def frames(blob: bytes):
    offset = 0
    while offset + 9 <= len(blob):
        if blob[offset:offset + 2] != b"\x5a\xc3":
            nxt = blob.find(b"\x5a\xc3", offset + 1)
            if nxt < 0:
                return
            offset = nxt
        length = int.from_bytes(blob[offset + 4:offset + 6], "big")
        size = length + 9
        if offset + size > len(blob):
            return
        yield blob[offset:offset + size]
        offset += size


def main() -> None:
    global_counts: collections.Counter[tuple[int, int, int]] = collections.Counter()
    examples: dict[tuple[int, int, int], set[str]] = collections.defaultdict(set)
    for path in sorted(ROOT.glob("*.pcap")):
        counts: collections.Counter[tuple[int, int, int]] = collections.Counter()
        for payload in payloads(path):
            for raw in frames(payload):
                key = (raw[2], raw[3], int.from_bytes(raw[4:6], "big"))
                counts[key] += 1
                global_counts[key] += 1
                if len(examples[key]) < 4:
                    examples[key].add(raw.hex())
        rendered = " ".join(f"{kind:02x}/{func:02x}/L{length}:{count}" for (kind, func, length), count in sorted(counts.items()))
        print(path.name, rendered)
    print("GLOBAL")
    for key, count in sorted(global_counts.items()):
        kind, func, length = key
        print(f"{kind:02x}/{func:02x}/L{length} count={count}")
        for example in sorted(examples[key]):
            print(" ", example)


if __name__ == "__main__":
    main()
