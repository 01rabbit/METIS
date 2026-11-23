"""Run METIS's ZipCrypto known-plaintext attack in-process on zen.zip."""
import sys
import time

sys.path.insert(0, "/Users/makoto.sugita/personal/METIS/src")
from metis.core import ctf_zipcrypto as z  # noqa: E402


def main():
    work = sys.argv[1]
    data = open(work + "/../data/inner.zip", "rb").read()
    plain = open(work + "/zen_plain.txt", "rb").read()
    entry = next(e for e in z.members(data) if e["name"] == "zen.txt")
    ciphertext = z.member_bytes(data, entry)
    started = time.time()
    result = z.known_plaintext_attack(ciphertext, plain, 12, extra=z.check_bytes(entry), seconds=900)
    print({k: v for k, v in result.items() if not isinstance(v, z.Keys)}, time.time() - started, flush=True)
    if result.get("found"):
        keys = result["keys"]
        keys = z.parse_keys(keys) if isinstance(keys, str) else keys
        out = z.decrypt_member(data, "flag.txt", keys)
        print(out["crc_ok"], out["plaintext"], flush=True)


if __name__ == "__main__":
    main()
