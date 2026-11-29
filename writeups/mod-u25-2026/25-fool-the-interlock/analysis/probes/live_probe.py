#!/usr/bin/env python3
"""Bounded ACP state/role probe for use only behind `metis remote pipe`."""
from __future__ import annotations

import argparse
import random
import select
import sys
import time

QUIET = False

def crc16(data: bytes, txid: int) -> int:
    value = 0xFFFF ^ (txid * 0x0101)
    for byte in data:
        value ^= byte << 8
        for _ in range(8):
            value = ((value << 1) ^ 0x1021) & 0xFFFF if value & 0x8000 else (value << 1) & 0xFFFF
    return value


def frame(kind: int, func: int, txid: int, body: bytes) -> bytes:
    raw = b"\x5a\xc3" + bytes((kind, func)) + len(body).to_bytes(2, "big") + bytes((txid,)) + body
    return raw + crc16(raw, txid).to_bytes(2, "big")


def send(raw: bytes) -> None:
    if not QUIET:
        print("send " + raw.hex(), file=sys.stderr, flush=True)
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()


def recv() -> bytes:
    head = sys.stdin.buffer.read(7)
    if len(head) != 7:
        raise EOFError(f"short header: {head.hex()}")
    size = int.from_bytes(head[4:6], "big")
    tail = sys.stdin.buffer.read(size + 2)
    if len(tail) != size + 2:
        raise EOFError(f"short body: {tail.hex()}")
    raw = head + tail
    if not QUIET:
        print("recv " + raw.hex(), file=sys.stderr, flush=True)
    return raw


def exchange(kind: int, func: int, txid: int, body: bytes) -> bytes:
    send(frame(kind, func, txid, body))
    return recv()


def exchange_optional(kind: int, func: int, txid: int, body: bytes, timeout: float = 1.0) -> bytes | None:
    send(frame(kind, func, txid, body))
    ready, _, _ = select.select([sys.stdin.buffer], [], [], timeout)
    return recv() if ready else None


def main() -> None:
    global QUIET
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("duplicate", "zero_then_spoof", "reflect", "chosen", "short", "mt", "flags", "retry", "challenge_lengths", "inject_recorded", "dump_regs", "dump_regs_tail", "logic_oracles", "oracle_write", "oracle_nonzero", "oracle_identity", "oracle_chain", "result_inject", "zero_collision", "func_scan", "func20_zero", "func20_0f", "func20_0f_unlock", "func20_wait", "func20_regs", "func20_auth", "func20_payload", "func20_cmd_scan", "func20_mid", "func20_mid_same", "calibration_probe", "calibration_auth", "calibration_sequence", "calibration_mutate", "calibration_chosen", "current_chosen", "func20_result", "no_challenge", "inject_no_active"))
    parser.add_argument("--length", type=int, choices=range(0, 17), default=1)
    parser.add_argument("--start", type=lambda x: int(x, 0), default=0)
    parser.add_argument("--stop", type=lambda x: int(x, 0), default=0x100)
    parser.add_argument("--variant", choices=("zero", "challenge", "token", "xor"), default="zero")
    parser.add_argument("--cal", choices=("464c", "4147", "7b74", "ffff"), default="464c")
    args = parser.parse_args()

    if args.mode == "inject_no_active":
        current = exchange(0x10, 0x01, 0x50, b"\x0b")
        value = current[8:12]
        exchange(0x10, 0x10, 0x51, b"\x0b" + value[:2] + b"\x23" + value[3:4])
        send(frame(0x12, 0x3F, 0x52, bytes.fromhex("11223344")))
        exchange(0x10, 0x30, 0x53, bytes.fromhex("0f7c789564"))
    elif args.mode == "no_challenge":
        current = exchange(0x10, 0x01, 0x70, b"\x0b")
        value = current[8:12]
        exchange(0x10, 0x10, 0x71, b"\x0b" + value[:2] + b"\x23" + value[3:4])
        exchange(0x10, 0x30, 0x72, b"\x0f" + b"\0" * 4)
    elif args.mode == "func20_result":
        current = exchange(0x10, 0x01, 0x40, b"\x0b")
        value = current[8:12]
        exchange(0x10, 0x10, 0x41, b"\x0b" + value[:2] + b"\x23" + value[3:4])
        exchange(0x10, 0x20, 0x42, b"\x0f")
        result = exchange_optional(0x10, 0xB0, 0x43, b"", timeout=1.0)
        print("func20_result=" + ("none" if result is None else result.hex()), file=sys.stderr, flush=True)
    elif args.mode == "current_chosen":
        current = exchange(0x10, 0x01, 0x30, b"\x0b")
        value = current[8:12]
        calibration, flag = value[:2], value[3:4]
        exchange(0x10, 0x10, 0x31, b"\x0b" + calibration + b"\x23" + flag)
        challenge = exchange(0x10, 0x3F, 0x32, bytes.fromhex("11223344"))
        chosen = challenge[7:11] == bytes.fromhex("11223344")
        print(f"current={value.hex()} challenge={challenge[7:11].hex()} chosen={chosen}", file=sys.stderr, flush=True)
        response = bytes.fromhex("7c789564") if chosen else b"\0" * 4
        exchange(0x10, 0x30, 0x33, b"\x0f" + response)
        exchange(0x10, 0x10, 0x34, b"\x0b" + calibration + b"\x19" + flag)
    elif args.mode == "duplicate":
        exchange(0x10, 0x10, 0x20, bytes.fromhex("0b00002300"))
        first = exchange(0x10, 0x3F, 0x21, b"\0" * 4)
        second = exchange(0x10, 0x3F, 0x21, b"\0" * 4)
        print(f"same_challenge={first[7:-2] == second[7:-2]}", file=sys.stderr, flush=True)
    elif args.mode == "zero_then_spoof":
        zero = exchange(0x10, 0x3F, 0x30, b"\0" * 4)
        exchange(0x10, 0x10, 0x31, bytes.fromhex("0b00002300"))
        # Test only the natural identity response to the controller's all-zero disabled challenge.
        exchange(0x10, 0x30, 0x32, b"\x0f" + zero[7:11])
    elif args.mode == "reflect":
        exchange(0x10, 0x10, 0x40, bytes.fromhex("0b00002300"))
        challenge = exchange(0x10, 0x3F, 0x41, b"\0" * 4)
        # A device-to-controller frame reflected verbatim should be ignored unless role validation is flawed.
        send(challenge)
        time.sleep(0.5)
    elif args.mode == "chosen":
        exchange(0x10, 0x10, 0x50, bytes.fromhex("0b00002300"))
        chosen = exchange(0x10, 0x3F, 0x51, bytes.fromhex("11223344"))
        print("chosen_echo=" + str(chosen[7:11] == bytes.fromhex("11223344")), file=sys.stderr, flush=True)
    elif args.mode == "short":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0x61, b"\0" * 4)
        body = b"" if args.length == 0 else b"\x0f" + b"\0" * (args.length - 1)
        result = exchange_optional(0x10, 0x30, 0x62, body, timeout=1.0)
        print("short_result=" + ("none" if result is None else result.hex()), file=sys.stderr, flush=True)
    elif args.mode == "mt":
        QUIET = True
        exchange(0x10, 0x10, 0x70, bytes.fromhex("0b00002300"))

        def undo_right(value: int, shift: int) -> int:
            result = value
            for _ in range(8):
                result = value ^ (result >> shift)
            return result & 0xFFFFFFFF

        def undo_left(value: int, shift: int, mask: int) -> int:
            result = value
            for _ in range(8):
                result = value ^ ((result << shift) & mask)
            return result & 0xFFFFFFFF

        def untemper(value: int) -> int:
            value = undo_right(value, 18)
            value = undo_left(value, 15, 0xEFC60000)
            value = undo_left(value, 7, 0x9D2C5680)
            return undo_right(value, 11)

        observed = []
        for i in range(624):
            raw = exchange(0x10, 0x3F, i & 0xFF, b"\0" * 4)
            observed.append(int.from_bytes(raw[7:11], "big"))
        clone = random.Random()
        clone.setstate((3, tuple(untemper(value) for value in observed) + (624,), None))
        predicted_challenge = clone.getrandbits(32)
        predicted_response = clone.getrandbits(32)
        actual = exchange(0x10, 0x3F, 0x80, b"\0" * 4)
        actual_challenge = int.from_bytes(actual[7:11], "big")
        match = actual_challenge == predicted_challenge
        print(f"mt_match={match} predicted={predicted_challenge:08x} actual={actual_challenge:08x}", file=sys.stderr, flush=True)
        if match:
            QUIET = False
            exchange(0x10, 0x30, 0x81, b"\x0f" + predicted_response.to_bytes(4, "big"))
    elif args.mode == "flags":
        for i, flag in enumerate((1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80, 0xFF)):
            base = (0x90 + i * 3) & 0xFF
            write = exchange(0x10, 0x10, base, bytes((0x0B, 0, 0, 0x23, flag)))
            status = write[7]
            print(f"flag={flag:02x} write_status={status:02x}", file=sys.stderr, flush=True)
            if status != 0:
                continue
            exchange(0x10, 0x3F, (base + 1) & 0xFF, b"\0" * 4)
            result = exchange(0x10, 0x30, (base + 2) & 0xFF, b"\x0f" + b"\0" * 4)
            if result[7] == 0:
                print("accepted_flag=" + f"{flag:02x}", file=sys.stderr, flush=True)
                break
    elif args.mode == "retry":
        exchange(0x10, 0x10, 0xB0, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0xB1, b"\0" * 4)
        exchange(0x10, 0x30, 0xB2, b"\x0f" + b"\0" * 4)
        exchange(0x10, 0x30, 0xB3, b"\x0f" + b"\xff" * 4)
    elif args.mode == "challenge_lengths":
        for i, length in enumerate((0, 1, 2, 3, 5, 8)):
            base = (0xC0 + i * 3) & 0xFF
            exchange(0x10, 0x10, base, bytes.fromhex("0b00002300"))
            result = exchange_optional(0x10, 0x3F, (base + 1) & 0xFF, b"\0" * length)
            if result is None:
                print(f"challenge_length={length} no_response", file=sys.stderr, flush=True)
                continue
            body = result[7:-2]
            print(f"challenge_length={length} body={body.hex()}", file=sys.stderr, flush=True)
            if body == b"\0" * 4:
                exchange(0x10, 0x30, (base + 2) & 0xFF, b"\x0f" + b"\0" * 4)
    elif args.mode == "inject_recorded":
        # Test whether device-to-controller state frames are incorrectly accepted
        # from the controller side.  Keep a real active challenge so the final
        # status distinguishes ignored injection (06) from accepted injection.
        exchange(0x10, 0x10, 0x50, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0x51, b"\0" * 4)
        send(frame(0x12, 0x90, 0x50, bytes.fromhex("005a17c0de")))
        send(frame(0x12, 0x3F, 0x51, bytes.fromhex("11223344")))
        exchange(0x10, 0x30, 0x52, bytes.fromhex("0f7c789564"))
    elif args.mode in ("dump_regs", "dump_regs_tail"):
        start, stop = ((0, 0x20) if args.mode == "dump_regs" else (0x20, 0x100))
        QUIET = args.mode == "dump_regs_tail"
        for reg in range(start, stop):
            result = exchange_optional(0x10, 0x01, reg, bytes((reg,)), timeout=0.35)
            if result is not None and (args.mode == "dump_regs" or any(result[8:12])):
                print(f"reg={reg:02x} response={result.hex()}", file=sys.stderr, flush=True)
    elif args.mode == "logic_oracles":
        # Candidate 1: collide write ACK and challenge on the same txid, then
        # reuse the device-produced session token as the response word.
        write = exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        token = write[8:12]
        exchange(0x10, 0x3F, 0x60, b"\0" * 4)
        exchange(0x10, 0x30, 0x60, b"\x0f" + token)
    elif args.mode == "oracle_write":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0x65, b"\0" * 4)
        write = exchange(0x10, 0x10, 0x65, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x30, 0x65, b"\x0f" + write[8:12])
    elif args.mode == "oracle_nonzero":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        first = exchange(0x10, 0x3F, 0x65, b"\0" * 4)
        second = exchange(0x10, 0x3F, 0x66, first[7:11])
        exchange(0x10, 0x30, 0x65, b"\x0f" + second[7:11])
    elif args.mode == "oracle_identity":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        challenge = exchange(0x10, 0x3F, 0x65, b"\0" * 4)
        exchange(0x10, 0x30, 0x65, b"\x0f" + challenge[7:11])
    elif args.mode == "oracle_chain":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0x65, b"\0" * 4)
        second = exchange(0x10, 0x3F, 0x66, b"\0" * 4)
        exchange(0x10, 0x30, 0x65, b"\x0f" + second[7:11])
    elif args.mode == "result_inject":
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x3F, 0x65, b"\0" * 4)
        result = exchange_optional(0x10, 0xB0, 0x66, b"\0", timeout=1.0)
        print("result_inject=" + ("none" if result is None else result.hex()), file=sys.stderr, flush=True)
    elif args.mode == "zero_collision":
        zero = exchange(0x10, 0x3F, 0x60, b"\0" * 4)
        exchange(0x10, 0x10, 0x60, bytes.fromhex("0b00002300"))
        exchange(0x10, 0x30, 0x60, b"\x0f" + zero[7:11])
    elif args.mode == "func_scan":
        QUIET = True
        excluded = {0x01, 0x10, 0x30, 0x3F, 0xB0}
        for func in range(max(0, args.start), min(0x100, args.stop)):
            if func in excluded:
                continue
            result = exchange_optional(0x10, func, func, b"", timeout=0.08)
            if result is not None:
                print(f"func={func:02x} response={result.hex()}", file=sys.stderr, flush=True)
    elif args.mode == "func20_zero":
        result = exchange_optional(0x10, 0x20, 0x20, b"\0" * args.length, timeout=1.0)
        print("func20=" + ("none" if result is None else result.hex()), file=sys.stderr, flush=True)
    elif args.mode not in ("calibration_sequence", "calibration_mutate", "calibration_chosen"):
        token = b""
        if args.mode in ("func20_0f_unlock", "func20_wait", "func20_regs", "func20_auth", "func20_payload", "func20_cmd_scan", "func20_mid", "func20_mid_same", "calibration_probe", "calibration_auth"):
            value = (args.cal if args.mode == "calibration_probe" else "464c" if args.mode == "calibration_auth" else "0000") + "2300"
            write = exchange(0x10, 0x10, 0x1F, b"\x0b" + bytes.fromhex(value))
            token = write[8:12]
        result = exchange_optional(0x10, 0x20, 0x20, b"\x0f", timeout=1.0)
        print("func20_0f=" + ("none" if result is None else result.hex()), file=sys.stderr, flush=True)
        if args.mode == "func20_wait":
            ready, _, _ = select.select([sys.stdin.buffer], [], [], 2.0)
            print("delayed=" + (recv().hex() if ready else "none"), file=sys.stderr, flush=True)
        elif args.mode == "func20_regs":
            QUIET = True
            for reg in range(0x100):
                raw = exchange(0x10, 0x01, reg, bytes((reg,)))
                value = raw[8:12]
                if any(value):
                    print(f"reg={reg:02x} value={value.hex()}", file=sys.stderr, flush=True)
        elif args.mode in ("func20_auth", "calibration_auth"):
            challenge_frame = exchange(0x10, 0x3F, 0x21, b"\0" * 4)
            challenge = challenge_frame[7:11]
            response = {
                "zero": b"\0" * 4,
                "challenge": challenge,
                "token": token,
                "xor": bytes(a ^ b for a, b in zip(challenge, token)),
            }[args.variant]
            exchange(0x10, 0x30, 0x22, b"\x0f" + response)
        elif args.mode == "func20_payload":
            challenge_frame = exchange(0x10, 0x3F, 0x21, b"\0" * 4)
            challenge = challenge_frame[7:11]
            value = {
                "zero": b"\0" * 4,
                "challenge": challenge,
                "token": token,
                "xor": bytes(a ^ b for a, b in zip(challenge, token)),
            }[args.variant]
            result2 = exchange(0x10, 0x20, 0x22, b"\x0f" + value)
            print("func20_payload=" + result2.hex(), file=sys.stderr, flush=True)
        elif args.mode == "func20_cmd_scan":
            for op in range(max(0, args.start), min(0x100, args.stop)):
                raw = exchange(0x10, 0x20, op, bytes((op,)))
                body = raw[7:-2]
                if body != b"\x01":
                    print(f"op={op:02x} body={body.hex()} frame={raw.hex()}", file=sys.stderr, flush=True)
        elif args.mode in ("func20_mid", "func20_mid_same"):
            exchange(0x10, 0x3F, 0x21, b"\0" * 4)
            mid_tx = 0x21 if args.mode == "func20_mid_same" else 0x22
            exchange(0x10, 0x20, mid_tx, b"\x0f")
            exchange(0x10, 0x30, mid_tx, b"\x0f" + b"\0" * 4)
        elif args.mode == "calibration_probe":
            readback = exchange(0x10, 0x01, 0x20, b"\x0b")
            gate = exchange(0x10, 0x20, 0x21, b"\x0f")
            challenge = exchange(0x10, 0x3F, 0x22, b"\0" * 4)
            print(f"cal={args.cal} write={write.hex()} read={readback.hex()} gate={gate.hex()} challenge={challenge.hex()}", file=sys.stderr, flush=True)
    else:
        chunks = (("464c", "ffff") if args.mode == "calibration_mutate" else
                  ("464c", "4147", "7b74", "6833", "7461", "5f73", "3466", "6574", "795f"))
        for txid, chunk in enumerate(chunks):
            raw = exchange(0x10, 0x10, txid, b"\x0b" + bytes.fromhex(chunk + "2300"))
            print(f"seq={txid} chunk={chunk} response={raw.hex()}", file=sys.stderr, flush=True)
        exchange(0x10, 0x20, 0x09, b"\x0f")
        challenge_body = bytes.fromhex("11223344") if args.mode == "calibration_chosen" else b"\0" * 4
        challenge = exchange(0x10, 0x3F, 0x0A, challenge_body)
        response = bytes.fromhex("7c789564") if challenge[7:11] == bytes.fromhex("11223344") else b"\0" * 4
        exchange(0x10, 0x30, 0x0B, b"\x0f" + response)


if __name__ == "__main__":
    main()
