# Offline solver: recover the 16-byte XOR key from the known PNG header
# (signature + IHDR length/type), decrypt flag.png.xored, verify chunk CRCs,
# and write the recovered PNG. Usage: python3 -I xored-png.py flag.png.xored out.png
import struct, sys, zlib

src, dst = sys.argv[1], sys.argv[2]
c = open(src, "rb").read()
known = bytes.fromhex("89504e470d0a1a0a0000000d49484452")
key = bytes(c[i] ^ known[i] for i in range(len(known)))
out = bytearray(c[i] ^ key[i % len(key)] for i in range(len(c)))
assert bytes(out[:8]) == b"\x89PNG\r\n\x1a\n"
i = 8
while i + 12 <= len(out):
    l = struct.unpack(">I", out[i:i+4])[0]
    t = bytes(out[i+4:i+8])
    assert zlib.crc32(t + bytes(out[i+8:i+8+l])) & 0xffffffff == struct.unpack(">I", out[i+8+l:i+12+l])[0]
    i += 12 + l
    if t == b"IEND":
        break
open(dst, "wb").write(out)
print("key", key.hex(), "written", dst)
