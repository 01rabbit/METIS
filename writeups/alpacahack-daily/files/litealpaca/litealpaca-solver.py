#!/usr/bin/env python3
# Offline solver: parse a .pth file from the litealpaca wheel, base64-decode
# the embedded payload (data only, never executed) and print the flag to stderr.
import base64
import re
import sys

text = open(sys.argv[1], encoding="utf-8").read()
m = re.search(r"b64decode\('([A-Za-z0-9+/=]+)'\)", text)
if not m:
    sys.exit("no payload found")
payload = base64.b64decode(m.group(1)).decode()
f = re.search(r"echo '([^']+)'", payload)
if not f:
    sys.exit("no flag in payload")
print(f.group(1), file=sys.stderr)
