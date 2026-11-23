import struct
import sys

# Payload: 16 hex digits, contains "deadbeef", parses (strtoull base 16) to a
# 64-bit pattern whose double value is NaN.
# 0x7ffdeadbeef00000: exponent all ones, mantissa nonzero -> NaN.
PAYLOAD = b"7ffdeadbeef00000\n"


def is_nan_bits(bits: int) -> bool:
    val = struct.unpack("<d", struct.pack("<Q", bits))[0]
    return val != val


def main() -> None:
    assert len(PAYLOAD.strip()) == 16
    assert b"deadbeef" in PAYLOAD
    assert is_nan_bits(int(PAYLOAD.strip(), 16))
    sys.stdout.buffer.write(PAYLOAD)
    sys.stdout.flush()
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        if line:
            print(line, file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
