import os
import re
import tarfile

from Crypto.Util.number import long_to_bytes
import sympy as sp


with tarfile.open(os.environ["METIS_TARGET"], "r:gz") as archive:
    output = archive.extractfile("complete-rsa/output.txt").read().decode()

values = {key: int(value) for key, value in re.findall(r"^(n|e|c) = (\d+)$", output, re.M)}
n, e, c = values["n"], values["e"], values["c"]

base = 1 << 512
digits = []
remaining = n
while remaining:
    digits.append(remaining % base)
    remaining //= base

x = sp.symbols("x")
product_poly = sp.Poly(sum(coef * x**i for i, coef in enumerate(digits)), x, domain=sp.ZZ)
unit, factors = sp.factor_list(product_poly)
assert unit == 1 and len(factors) == 2 and all(exp == 1 for _, exp in factors)

primes = []
for factor, _ in factors:
    coeffs = list(reversed(factor.all_coeffs()))
    prime = sum(int(coef) * base**i for i, coef in enumerate(coeffs))
    primes.append(prime)

p, q = primes
assert p * q == n
phi = (p - 1) * (q - 1)
d = pow(e, -1, phi)
message = long_to_bytes(pow(c, d, n))
print(message.decode())
