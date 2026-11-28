#!/usr/bin/env python3
import pathlib
import socket
import subprocess
import tarfile
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def probe(payload):
    with socket.create_connection(("127.0.0.1", 9999), timeout=2) as sock:
        sock.settimeout(2)
        assert sock.recv(6) == b"FLAG: "
        sock.sendall(payload + b"\n")
        response = bytearray()
        try:
            while True:
                chunk = sock.recv(4096)
                if not chunk:
                    return "graceful", bytes(response)
                response.extend(chunk)
        except ConnectionResetError:
            return "reset", bytes(response)


def recover():
    prefix = b"Alpaca{"
    alphabet = b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}" + bytes(
        c for c in range(0x20, 0x7f) if c not in b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_{}"
    )
    while True:
        found = None
        for offset in range(0, len(alphabet), 12):
            batch = alphabet[offset:offset + 12]
            with ThreadPoolExecutor(max_workers=len(batch)) as pool:
                futures = {pool.submit(probe, prefix + bytes([c])): c for c in batch}
                results = [(futures[f], *f.result()) for f in as_completed(futures)]
            exact = [c for c, _, response in results if b"correct!" in response]
            if exact:
                return prefix + bytes([exact[0]])
            graceful = [c for c, state, _ in results if state == "graceful"]
            if graceful:
                assert len(graceful) == 1
                found = graceful[0]
                break
        assert found is not None
        prefix += bytes([found])
        print(prefix.decode(), flush=True)

archive = pathlib.Path("00-anti-timing-attack.tar.gz")
with tarfile.open(archive, "r:gz") as tf:
    tf.extract("anti-timing-attack/chall.py", path="/tmp", filter="data")

server = subprocess.Popen(
    ["python3", "/tmp/anti-timing-attack/chall.py"],
    env={"FLAG": "⟦answer:alpacahack-daily-b-side-remaining/files/anti-timing-/sandbox_test.py#1⟧"},
)
try:
    time.sleep(0.2)
    flag = recover()
    print(flag.decode())
    assert flag == "⟦answer:alpacahack-daily-b-side-remaining/files/anti-timing-/sandbox_test.py#1⟧".encode()
finally:
    server.terminate()
    server.wait(timeout=3)
