"""Challenge 24 decoder: per-seq pick the coldest-floor track byte, then package-transform + AES-256-GCM."""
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
            ln = int.from_bytes(raw[j:j+2], "big"); j += 2
        elif ln == 127:
            ln = int.from_bytes(raw[j:j+8], "big"); j += 8
        if j + ln > len(raw):
            break
        out.append((op, raw[j:j+ln])); i = j + ln
    return out


meta = ws_frames(open(D + "ws.bin", "rb").read())
video = ws_frames(open(D + "video.bin", "rb").read())
hello = json.loads(next(p for op, p in meta if op == 1))
session, grid = hello["session"], hello.get("grid", [640, 360])
jpegs = {int.from_bytes(p[2:4], "big"): p[4:] for op, p in video if op == 2 and p[:2] == b"\x56\x01"}

recs, iv, total = [], None, None
for op, p in meta:
    if op != 2 or p[:2] != b"\x4b\x01":
        continue
    cnt, off, frame, items = p[2], 3, None, []
    for _ in range(cnt):
        tid, typ, ln = p[off], p[off+1], p[off+2]
        v = p[off+3:off+3+ln]
        if typ == 1:
            items.append(dict(id=tid, seq=int.from_bytes(v[0:2], "big"), ts=int.from_bytes(v[2:6], "big"),
                              x=int.from_bytes(v[6:8], "big"), y=int.from_bytes(v[8:10], "big")))
        elif typ == 0xF1: frame = int.from_bytes(v, "big")
        elif typ == 0xE0: iv = v
        elif typ == 0xF0: total = int.from_bytes(v, "big")
        off += 3 + ln
    for it in items:
        it["frame"] = frame; recs.append(it)

cache = {}
def heat(fr, x, y):
    if fr not in jpegs: return None
    if fr not in cache: cache[fr] = Image.open(io.BytesIO(jpegs[fr])).convert("L")
    im = cache[fr]; sx, sy = im.width/grid[0], im.height/grid[1]
    cx, cy = int(x*sx), int(y*sy)
    return max(im.getpixel((min(max(cx+dx,0),im.width-1), min(max(cy+dy,0),im.height-1)))
               for dx in range(-3,4) for dy in range(-3,4))

best = {}
for r in recs:
    h = heat(r["frame"], r["x"], r["y"])
    if h is None: continue
    b = ((r["x"] & 15) << 4) | (r["y"] & 15)
    if r["seq"] not in best or h < best[r["seq"]][0]:
        best[r["seq"]] = (h, b, r["ts"])
missing = [s for s in range(total) if s not in best]
print("session", session, "total", total, "iv", iv.hex(), "have", len(best), "missing", missing)
print("coldest heats", sorted(v[0] for v in best.values())[:5], "...", sorted(v[0] for v in best.values())[-5:])
if missing: sys.exit("need more frames for: " + str(missing))
pk = bytes(best[i][1] for i in range(total))
body, tail = pk[:-16], pk[-16:]
k2 = bytes(a ^ b for a, b in zip(tail, hashlib.sha256(body).digest()[:16]))
sealed = Cipher(algorithms.AES(k2), modes.CTR(b"\0"*16)).decryptor().update(body)
tss = collections.Counter(v[2] for v in best.values())
for ts, _ in tss.most_common(4):
    for cal in ["null", "", "b7e2c05139a4f8d6"]:
        key = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"st0601-klv", info=b"overlay-exfil/v1").derive(
            (BUILD + session + str(ts) + cal).encode())
        try:
            pt = AESGCM(key).decrypt(iv, sealed, (session + str(ts)).encode())
            print("OK ts=%d cal=%r -> %r" % (ts, cal, pt)); sys.exit(0)
        except Exception:
            pass
print("no GCM match; ts candidates:", tss.most_common(4))


def brute():
    import itertools
    uncertain = [s for s in range(total) if best[s][0] > 100]
    sys.stderr.write("brute positions %r\n" % uncertain)
    base = [best[i][1] for i in range(total)]
    ts = collections.Counter(v[2] for v in best.values()).most_common(1)[0][0]
    for cal in ["null", "", "b7e2c05139a4f8d6"]:
        key = HKDF(algorithm=hashes.SHA256(), length=32, salt=b"st0601-klv", info=b"overlay-exfil/v1").derive(
            (BUILD + session + str(ts) + cal).encode())
        aad = (session + str(ts)).encode()
        gcm = AESGCM(key)
        for combo in itertools.product(range(256), repeat=len(uncertain)):
            for pos, val in zip(uncertain, combo):
                base[pos] = val
            pk = bytes(base)
            body, tail = pk[:-16], pk[-16:]
            k2 = bytes(a ^ b for a, b in zip(tail, hashlib.sha256(body).digest()[:16]))
            sealed = Cipher(algorithms.AES(k2), modes.CTR(b"\0"*16)).decryptor().update(body)
            try:
                pt = gcm.decrypt(iv, sealed, aad)
                print("OK cal=%r combo=%r -> %r" % (cal, combo, pt)); return
            except Exception:
                pass
    print("no brute match")


brute()
