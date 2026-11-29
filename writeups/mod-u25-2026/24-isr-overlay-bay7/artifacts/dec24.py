"""Decode challenge 24 covert channel from concurrent /ws + /video captures (winnow ghost tracks via thermal JPEG)."""
import collections, hashlib, io, json, sys
from PIL import Image
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF

D = "./.metis-state/work/ov/cap/"
BUILD = "3fa9c7e14b8d02f6e5a1c93b7d4e0682"


def ws_frames(raw):
    i = raw.find(b"\r\n\r\n") + 4
    out = []
    while i + 2 <= len(raw):
        b0, b1 = raw[i], raw[i + 1]
        op, ln, j = b0 & 15, b1 & 127, i + 2
        if ln == 126:
            ln = int.from_bytes(raw[j:j + 2], "big"); j += 2
        elif ln == 127:
            ln = int.from_bytes(raw[j:j + 8], "big"); j += 8
        if j + ln > len(raw):
            break
        out.append((op, raw[j:j + ln])); i = j + ln
    return out


meta = ws_frames(open(D + "ws.bin", "rb").read())
video = ws_frames(open(D + "video.bin", "rb").read())
hello = json.loads(next(p for op, p in meta if op == 1))
session = hello["session"]
grid = hello.get("grid", [640, 360])
jpegs = {}
for op, p in video:
    if op == 2 and p[:2] == b"\x56\x01":
        jpegs[int.from_bytes(p[2:4], "big")] = p[4:]
print("session", session, "meta frames", len(meta), "video frames", len(jpegs), "range", min(jpegs), max(jpegs))

recs, iv, total = [], None, None
for op, p in meta:
    if op != 2 or p[:2] != b"\x4b\x01":
        continue
    cnt, off, frame, items = p[2], 3, None, []
    for _ in range(cnt):
        tid, typ, ln = p[off], p[off + 1], p[off + 2]
        v = p[off + 3: off + 3 + ln]
        if typ == 1:
            items.append(dict(id=tid, seq=int.from_bytes(v[0:2], "big"), ts=int.from_bytes(v[2:6], "big"),
                              x=int.from_bytes(v[6:8], "big"), y=int.from_bytes(v[8:10], "big")))
        elif typ == 0xF1:
            frame = int.from_bytes(v, "big")
        elif typ == 0xE0:
            iv = v
        elif typ == 0xF0:
            total = int.from_bytes(v, "big")
        off += 3 + ln
    for it in items:
        it["frame"] = frame
        recs.append(it)
print("records", len(recs), "iv", iv.hex() if iv else None, "total", total)

img_cache = {}
def heat(frame, x, y):
    if frame not in jpegs:
        return None
    if frame not in img_cache:
        img_cache[frame] = Image.open(io.BytesIO(jpegs[frame])).convert("L")
    im = img_cache[frame]
    sx, sy = im.width / grid[0], im.height / grid[1]
    cx, cy = int(x * sx), int(y * sy)
    vals = [im.getpixel((min(max(cx + dx, 0), im.width - 1), min(max(cy + dy, 0), im.height - 1)))
            for dx in range(-3, 4) for dy in range(-3, 4)]
    return max(vals)

stats = collections.defaultdict(collections.Counter)
matched = 0
for r in recs:
    h = heat(r["frame"], r["x"], r["y"])
    if h is None:
        continue
    matched += 1
    b = ((r["x"] & 15) << 4) | (r["y"] & 15)
    r["heat"] = h
    stats[r["seq"]][(b, h < 128)] += 1
print("records with matching video frame", matched)
cold = {}
for s in sorted(stats):
    c = collections.Counter({b: n for (b, isc), n in stats[s].items() if isc})
    if c:
        cold[s] = c.most_common(1)[0][0]
print("cold seqs", len(cold), "of", total, sorted(cold)[:80])
hs = sorted(r["heat"] for r in recs if "heat" in r)
print("heat quantiles", hs[0], hs[len(hs)//4], hs[len(hs)//2], hs[3*len(hs)//4], hs[-1])
if total and len(cold) >= total:
    pk = bytes(cold[i] for i in range(total))
    body, tail = pk[:-16], pk[-16:]
    k2 = bytes(a ^ b for a, b in zip(tail, hashlib.sha256(body).digest()[:16]))
    sealed = Cipher(algorithms.AES(k2), modes.CTR(b"\0" * 16)).decryptor().update(body)
    ts = recs[0]["ts"]
    for cal in ["null", "", "b7e2c05139a4f8d6", "CAL"]:
        ikm = (BUILD + session + str(ts) + cal).encode()
        key = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"st0601-klv", info=b"overlay-exfil/v1").derive(ikm)
        try:
            pt = AESGCM(key).decrypt(iv, sealed, (session + str(ts)).encode())
            print("OK cal=", cal, pt); break
        except Exception as e:
            print("fail cal=", repr(cal))
