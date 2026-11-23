import os
import sys

# Bug: buy() uses stock.find(mark); after all 'a' are sold find() returns -1,
# and list.pop(-1) removes the last stock char, which is the 'f' (flag) item.
# So 30 purchases empty the 'a' items; the 31st 'a' dispenses the flag.

PROMPT = b"your choice> "
N_BUY = 31

def main():
    buf = b""
    sent = 0
    done = False
    while not done:
        chunk = os.read(0, 4096)
        if not chunk:
            break
        sys.stderr.buffer.write(chunk)
        sys.stderr.flush()
        buf += chunk
        for line in buf.split(b"\n"):
            if b"Flag:" in line or b"Alpaca{" in line:
                sys.stderr.write("FLAG_LINE: " + line.decode(errors="replace") + "\n")
                sys.stderr.flush()
                done = True
        if done:
            break
        if buf.endswith(PROMPT):
            buf = b""
            if sent < N_BUY:
                sent += 1
                os.write(1, b"a\n")
            else:
                os.write(1, b"x\n")
        elif b"\n" in buf:
            # keep only the tail after the last newline (partial prompt)
            buf = buf[buf.rfind(b"\n") + 1:]

if __name__ == "__main__":
    main()
