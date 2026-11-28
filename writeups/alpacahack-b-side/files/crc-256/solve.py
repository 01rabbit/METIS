#!/usr/bin/env python3
import re
import socket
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


def receive_until(sock: socket.socket, marker: bytes) -> bytes:
    data = b""
    while marker not in data:
        chunk = sock.recv(4096)
        if not chunk:
            raise EOFError(data.decode(errors="replace"))
        data += chunk
    return data


def main() -> None:
    if len(sys.argv) == 1:
        for polynomial, length in ((G32, 512), (G256, 512)):
            target = crc(b"local-test-target", polynomial)
            answer = preimage(target, polynomial, length)
            print(polynomial.bit_length() - 1, len(answer), hex(crc(answer.encode(), polynomial)))
        return
    if len(sys.argv) != 3:
        raise SystemExit(f"usage: {sys.argv[0]} HOST PORT")
    with socket.create_connection((sys.argv[1], int(sys.argv[2])), timeout=10) as sock:
        transcript = b""
        for polynomial, length in ((G32, 512), (G256, 512)):
            block = receive_until(sock, b"input: ")
            transcript += block
            match = re.findall(rb"target sum: 0x([0-9A-Fa-f]+)", block)
            if not match:
                raise RuntimeError(block.decode(errors="replace"))
            answer = preimage(int(match[-1], 16), polynomial, length)
            sock.sendall(answer.encode() + b"\n")
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            transcript += chunk
        sys.stdout.buffer.write(transcript)


if __name__ == "__main__":
    main()
