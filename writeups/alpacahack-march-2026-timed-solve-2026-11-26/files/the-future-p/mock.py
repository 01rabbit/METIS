import random, secrets, sys
rng = random.Random(secrets.randbits(64)); pos = 0
print("=== mock ===")
while True:
    c = input("> ").strip()
    if c == "1":
        print(f"[present #{pos:03d}] {rng.getrandbits(32)}"); pos += 1
    elif c == "2":
        i = secrets.randbelow(128)
        for _ in range(i): rng.getrandbits(32)
        ans = rng.getrandbits(32)
        print(f"The oracle points to the timeline: i = {i}")
        g = int(input("Speak the next omen > ").strip(), 0)
        print("⟦answer:alpacahack-march-2026-timed-solve-2026-11-26/files/the-future-p/mock.py#1⟧" if g == ans else "WRONG"); break
