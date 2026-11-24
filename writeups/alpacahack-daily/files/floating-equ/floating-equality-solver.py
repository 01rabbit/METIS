import sys

# Floating Equality: the checker prints FLAG only when
#   abs(float(s + "e9") - float(s) * 1e9) >= 1e-10
# For s = "4.1": float("4.1e9") = 4100000000.0 but 4.1 * 1e9 = 4099999999.999999523...,
# so the difference is ~4.77e-07 and the flag branch runs.
PAYLOAD = "4.1\n"

# stdout goes to the service, so only the payload is written there.
sys.stdout.write(PAYLOAD)
sys.stdout.flush()

data = sys.stdin.read()
sys.stderr.write(data)
sys.stderr.flush()

for line in data.splitlines():
    if "FLAG:" in line:
        print(line.strip(), file=sys.stderr)
        break
else:
    print("no FLAG line received", file=sys.stderr)
