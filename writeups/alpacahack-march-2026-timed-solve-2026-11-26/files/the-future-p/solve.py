"""Recover MT19937 from 624 getrandbits(32) outputs and predict the answer.

Usage: python3 solve.py TRANSCRIPT I
TRANSCRIPT holds the server lines "[present #NNN] VALUE" (at least 624).
I is the skip count printed after choosing 2. Prints the guess.
"""
import random
import re
import sys


def unshift_right(y, s):
    r = y
    for _ in range(32 // s + 1):
        r = y ^ (r >> s)
    return r & 0xFFFFFFFF


def unshift_left(y, s, mask):
    r = y
    for _ in range(32 // s + 1):
        r = y ^ ((r << s) & mask)
    return r & 0xFFFFFFFF


def untemper(y):
    y = unshift_right(y, 18)
    y = unshift_left(y, 15, 0xEFC60000)
    y = unshift_left(y, 7, 0x9D2C5680)
    return unshift_right(y, 11)


def predict(outputs, i):
    state = [untemper(v) for v in outputs[:624]]
    rng = random.Random()
    rng.setstate((3, tuple(state + [624]), None))
    for _ in range(len(outputs) - 624):
        rng.getrandbits(32)
    for _ in range(i):
        rng.getrandbits(32)
    return rng.getrandbits(32)


def main():
    text = open(sys.argv[1]).read()
    outs = [int(v) for v in re.findall(r"\[present #\d+\] (\d+)", text)]
    print(predict(outs, int(sys.argv[2])))


if __name__ == "__main__":
    if len(sys.argv) == 1:
        g = random.Random(12345)
        outs = [g.getrandbits(32) for _ in range(624)]
        for _ in range(77):
            g.getrandbits(32)
        assert predict(outs, 77) == g.getrandbits(32)
        print("selftest ok")
    else:
        main()
