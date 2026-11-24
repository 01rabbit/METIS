#!/usr/bin/env python3
"""Offline solver for voyage: read flag.txt from the distributed initramfs and XOR-decrypt it (key 42).

Usage: python3 -I voyage.py PATH_TO_01-00-voyage.tar.gz
The distribution archive contains voyage/initramfs.cpio (newc cpio) with /flag.txt encrypted by
print_flag.py's single-byte XOR (key 42). No network access and no challenge code is executed.
"""
import gzip
import io
import sys
import tarfile


def cpio_newc_members(data):
    off = 0
    while off + 110 <= len(data):
        hdr = data[off:off + 110]
        if hdr[:6] != b"070701":
            raise ValueError("not a newc cpio archive")
        f = [int(hdr[6 + 8 * i:14 + 8 * i], 16) for i in range(13)]
        filesize, namesize = f[6], f[11]
        mode = f[1]
        name = data[off + 110:off + 110 + namesize - 1].decode()
        off = (off + 110 + namesize + 3) & ~3
        body = data[off:off + filesize]
        off = (off + filesize + 3) & ~3
        if name == "TRAILER!!!":
            return
        yield name, mode, body


def main():
    if len(sys.argv) != 2:
        print("usage: voyage.py PATH_TO_voyage.tar.gz", file=sys.stderr)
        return 2
    raw = gzip.open(sys.argv[1]).read()
    with tarfile.open(fileobj=io.BytesIO(raw)) as tf:
        cpio = tf.extractfile("voyage/initramfs.cpio").read()
    for name, mode, body in cpio_newc_members(cpio):
        if name in ("flag.txt", "./flag.txt"):
            text = bytes(b ^ 42 for b in body).decode("utf-8")
            for line in text.splitlines():
                if line.startswith("flag is here:"):
                    print(line.split(":", 1)[1].strip())
                    return 0
            print(text)
            return 0
    print("flag.txt not found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
