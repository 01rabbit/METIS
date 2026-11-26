# Find a prime whose decimal representation contains "6"*666 (Miller-Rabin, 40 random bases).
import random
def is_probable_prime(n, rounds=40):
    if n < 2: return False
    for q in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n % q == 0: return n == q
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for _ in range(rounds):
        a = random.randrange(2, n - 1)
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else: return False
    return True
base = int("6"*666) * 1000
for k in range(1, 1000, 2):
    p = base + k
    if is_probable_prime(p):
        s = str(p); assert "6"*666 in s
        open("p.txt", "w").write(s)
        print(len(s), s[-6:])
        break
