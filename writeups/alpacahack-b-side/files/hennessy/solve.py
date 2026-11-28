#!/usr/bin/env python3
import argparse
import ast
import socket

from hennessy.AES import AES, r_con, s_box


class Tube:
    def __init__(self, host: str, port: int):
        self.sock = socket.create_connection((host, port))
        self.buf = b""

    def until(self, marker: bytes) -> bytes:
        while marker not in self.buf:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError(self.buf)
            self.buf += chunk
        end = self.buf.index(marker) + len(marker)
        out, self.buf = self.buf[:end], self.buf[end:]
        return out

    def line(self) -> bytes:
        return self.until(b"\n")

    def sendline(self, value: bytes):
        self.sock.sendall(value + b"\n")


def xor4(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def schedule_core(word: bytes, round_index: int) -> bytes:
    rotated = word[1:] + word[:1]
    out = bytearray(s_box[x] for x in rotated)
    out[0] ^= r_con[round_index]
    return bytes(out)


def reverse_aes128(last_round_key: bytes) -> bytes:
    words = [None] * 44
    words[40:44] = [last_round_key[i:i + 4] for i in range(0, 16, 4)]
    for i in range(43, 3, -1):
        if i % 4 == 0:
            words[i - 4] = xor4(words[i], schedule_core(words[i - 1], i // 4))
        else:
            words[i - 4] = xor4(words[i], words[i - 1])
    return b"".join(words[:4])


def canonical_partition(values):
    labels = {}
    out = []
    for value in values:
        if value not in labels:
            labels[value] = len(labels)
        out.append(labels[value])
    return tuple(out)


def recover_shift(observed: list[bytes], mapping: list[int]) -> int:
    # Equality is preserved by every later AES operation.  Therefore the
    # observed equality partition is mapping[x XOR round_key_byte].
    observed_partition = canonical_partition(observed)
    candidates = []
    for key_byte in range(256):
        shifted = [mapping[x ^ key_byte] for x in range(256)]
        if canonical_partition(shifted) == observed_partition:
            candidates.append(key_byte)
    if len(candidates) != 1:
        raise RuntimeError(f"ambiguous round-key byte: {candidates}")
    return candidates[0]


def query_decrypt(tube: Tube, ct: bytes) -> bytes:
    tube.until(b"choice: ")
    tube.sendline(b"decrypt")
    tube.until(b"ct: ")
    tube.sendline(ct.hex().encode())
    tube.until(b"pt: ")
    return bytes.fromhex(tube.line().strip().decode())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("host")
    parser.add_argument("port", type=int)
    args = parser.parse_args()
    tube = Tube(args.host, args.port)

    tester_line = tube.line().decode().strip()
    tester = bytes.fromhex(tester_line.split(": ", 1)[1])
    mapping_line = tube.line().decode().strip()
    mapping = ast.literal_eval(mapping_line.split("=", 1)[1])

    last = bytearray(16)
    for byte_index in range(16):
        outputs = []
        for value in range(256):
            ct = bytearray(16)
            ct[byte_index] = value
            outputs.append(query_decrypt(tube, bytes(ct)))
        last[byte_index] = recover_shift(outputs, mapping)
        print(f"round10[{byte_index:02d}] = {last[byte_index]:02x}", flush=True)

    key = reverse_aes128(bytes(last))
    main_ct = AES(key).encrypt_block(tester)
    print(f"key={key.hex()}")
    print(f"main_ct={main_ct.hex()}")

    tube.until(b"choice: ")
    tube.sendline(b"check")
    tube.until(b"ct: ")
    tube.sendline(main_ct.hex().encode())
    print(tube.line().decode().strip())


if __name__ == "__main__":
    main()
