#!/usr/bin/env python3
import os
import re
import sys


G32 = 0x104C11DB7
G256 = 0x188B44516A21A416237491AA8F4FA81FA64FCE3FB30CC64D9F8F3864910C71ADF


def pack(n: int) -> bytes:
    return n.to_bytes((n.bit_length() + 7) // 8, "little")


def crc(message: bytes, polynomial: int) -> int:
    degree = polynomial.bit_length() - 1
    value = int.from_bytes(message + pack(len(message)), "big") << degree
    remainder = 0
    for bit in range(value.bit_length() - 1, -1, -1):
        remainder = (remainder << 1) | ((value >> bit) & 1)
        if (remainder >> degree) & 1:
            remainder ^= polynomial
    return remainder ^ ((1 << degree) - 1)


def preimage(target: int, polynomial: int, length: int = 512) -> str:
    # 'A' and 'a' are both alphanumeric and differ in one bit. One independent
    # binary choice per byte avoids any post-elimination alphabet constraint.
    base = bytearray(b"A" * length)
    base_sum = crc(bytes(base), polynomial)
    columns: list[tuple[int, int, int]] = []
    for position in range(length):
        changed = base.copy()
        changed[position] = ord("a")
        columns.append((crc(bytes(changed), polynomial) ^ base_sum,
                        position, ord("a")))

    # Gaussian elimination, retaining a bit mask describing each XOR combination.
    pivots: dict[int, tuple[int, int]] = {}
    for index, (column, _, _) in enumerate(columns):
        value, combination = column, 1 << index
        while value:
            pivot = value.bit_length() - 1
            if pivot not in pivots:
                pivots[pivot] = (value, combination)
                break
            value ^= pivots[pivot][0]
            combination ^= pivots[pivot][1]

    value, combination = target ^ base_sum, 0
    while value:
        pivot = value.bit_length() - 1
        if pivot not in pivots:
            raise RuntimeError(f"target is outside generated span at bit {pivot}")
        value ^= pivots[pivot][0]
        combination ^= pivots[pivot][1]

    for index, (_, position, replacement) in enumerate(columns):
        if (combination >> index) & 1:
            base[position] = replacement
    answer = bytes(base)
    assert answer.isalnum() and crc(answer, polynomial) == target
    return answer.decode()



def main():
    buf = b""
    stage = 0
    polys = (G32, G256)
    seen = 0
    while True:
        chunk = os.read(0, 4096)
        if not chunk:
            break
        buf += chunk
        while stage < 2 and buf.endswith(b"input: ") or (stage < 2 and b"input: " in buf):
            m = re.findall(rb"target sum: 0x([0-9A-Fa-f]+)", buf)
            if not m:
                break
            ans = preimage(int(m[-1], 16), polys[stage], 512)
            sys.stdout.write(ans + "\n")
            sys.stdout.flush()
            stage += 1
            buf = b""
        f = re.search(rb"[A-Za-z]+\{[^}\n]*\}", buf)
        if stage == 2 and f:
            sys.stderr.write("RESULT:" + f.group(0).decode() + "\n")
            sys.stderr.flush()
            return


if __name__ == "__main__":
    main()
