#!/usr/bin/env python3
"""Static parser for the exported HTTP/WebSocket captures."""

from __future__ import annotations

import json
import struct
from pathlib import Path


ROOT = Path(__file__).resolve().parent
FILES = ROOT / "files"


def ws_payload(blob: bytes) -> tuple[int, bytes] | None:
    """Return (opcode, payload) for a single unmasked server WebSocket frame."""
    if len(blob) < 2:
        return None
    opcode = blob[0] & 0x0F
    length = blob[1] & 0x7F
    off = 2
    if length == 126:
        if len(blob) < 4:
            return None
        length = struct.unpack_from(">H", blob, 2)[0]
        off = 4
    elif length == 127:
        if len(blob) < 10:
            return None
        length = struct.unpack_from(">Q", blob, 2)[0]
        off = 10
    if blob[1] & 0x80:
        off += 4
    if len(blob) < off + length:
        return None
    return opcode, blob[off : off + length]


def ws_stream_frames(stream: bytes) -> list[tuple[int, bytes]]:
    header_end = stream.find(b"\r\n\r\n")
    if header_end >= 0:
        stream = stream[header_end + 4 :]
    out = []
    pos = 0
    while pos < len(stream):
        if len(stream) - pos < 2:
            break
        opcode = stream[pos] & 0x0F
        length = stream[pos + 1] & 0x7F
        off = pos + 2
        if length == 126:
            if len(stream) - off < 2:
                break
            length = struct.unpack_from(">H", stream, off)[0]
            off += 2
        elif length == 127:
            if len(stream) - off < 8:
                break
            length = struct.unpack_from(">Q", stream, off)[0]
            off += 8
        if stream[pos + 1] & 0x80:
            mask = stream[off : off + 4]
            off += 4
        else:
            mask = None
        if len(stream) - off < length:
            break
        payload = bytearray(stream[off : off + length])
        if mask:
            for i in range(length):
                payload[i] ^= mask[i % 4]
        out.append((opcode, bytes(payload)))
        pos = off + length
    return out


def json_frames(path: Path) -> list[tuple[int, bytes]]:
    events = json.loads(path.read_text())
    stream = b"".join(
        bytes.fromhex(event["hex"])
        for event in events
        if event.get("dir") == "recv"
    )
    return ws_stream_frames(stream)


def parse_meta(payload: bytes) -> dict:
    frame = None
    records = []
    off = 23
    while off + 3 <= len(payload):
        ident, tag, length = payload[off : off + 3]
        value = payload[off + 3 : off + 3 + length]
        if len(value) != length:
            raise ValueError(f"truncated TLV at {off}")
        if tag == 0xF1 and length == 2:
            frame = struct.unpack(">H", value)[0]
        elif tag == 1 and length == 10:
            reserved, track_id = value[:2]
            ts, x, y = struct.unpack_from(">IHH", value, 2)
            records.append(
                {
                    "tag": tag,
                    "length": length,
                    "id": track_id,
                    "seq": ident,
                    "reserved": reserved,
                    "ts": ts,
                    "x": x,
                    "y": y,
                    "byte": ((x & 15) << 4) | (y & 15),
                }
            )
        off += 3 + length
    if off != len(payload):
        raise ValueError(f"trailing bytes at {off}/{len(payload)}")
    return {"count": len(records), "frame": frame, "records": records, "raw": payload}


def main() -> None:
    for path in sorted(FILES.glob(".metis-remote_*.json")):
        frames = json_frames(path)
        if not frames:
            continue
        text = [p for op, p in frames if op == 1]
        binary = [p for op, p in frames if op == 2]
        if text and text[0].startswith(b"{"):
            hello = json.loads(text[0])
            metas = [parse_meta(p) for p in binary if p[:2] == b"K\x01"]
            print(path.name, "META", hello.get("session"), len(metas))
            if metas:
                print(" frames", metas[0]["frame"], "..", metas[-1]["frame"], "counts", sorted({m["count"] for m in metas}))
                print(" ts", metas[0]["records"][0]["ts"], "..", metas[-1]["records"][0]["ts"])
                print(" ids", sorted({r["id"] for m in metas for r in m["records"]}))
        else:
            video = [p for p in binary if p[:2] == b"V\x01"]
            if video:
                inds = [struct.unpack_from(">H", p, 2)[0] for p in video]
                print(path.name, "VIDEO", len(video), inds[0], "..", inds[-1])


if __name__ == "__main__":
    main()
