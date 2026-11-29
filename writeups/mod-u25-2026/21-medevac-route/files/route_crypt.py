# route_crypt.py

import configparser
import datetime
import os
import time

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

M = 2**64
A = 6364136223846793005
C = 1442695040888963407

config = configparser.ConfigParser()
config.read(os.path.join(os.path.dirname(__file__), "secrets.ini"))

PHOTO = config["keys"]["photo"] # 拡張子は含めない
ROUTE = config["keys"]["route"]
BASE = config["keys"]["base"]
HOSPITAL = config["keys"]["hospital"]
RELAY = config["keys"]["relay"]


def mix(state, value):
    for b in value.encode("utf-8"):
        state = (state + b) % M
        state = (A * state + C) % M
    return state


TIMESTAMP = str(int(time.time())) # 鍵を生成する時刻(UNIX時間、UTC秒、10進数の文字列)

state = 0
for value in [BASE, HOSPITAL, ROUTE, PHOTO, RELAY, TIMESTAMP]:
    state = mix(state, value)

key = b""
for _ in range(4):
    state = (A * state + C) % M
    key += state.to_bytes(8, "big")
print(f"{datetime.datetime.fromtimestamp(int(TIMESTAMP)).astimezone().isoformat(sep=' ')} route_crypt: key generated")

iv = os.urandom(16)

today = datetime.date.today()
yesterday = today - datetime.timedelta(days=1)

with open(f"medevac_training_log_{yesterday:%Y%m%d}.txt", "rb") as f:
    log = f.read()

with open(f"route_{today:%Y%m%d}.enc", "wb") as out:
    cipher = AES.new(key, AES.MODE_CBC, iv)
    out.write(iv + cipher.encrypt(pad(log, AES.block_size)))
