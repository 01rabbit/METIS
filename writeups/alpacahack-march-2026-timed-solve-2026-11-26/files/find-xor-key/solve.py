c = bytes.fromhex("031b13072d280a2c1816392f3b041d07020d2f1619232817153b24141d000c3925281a3704161b")
key = bytes(a ^ b for a, b in zip(c, b"Alpaca{"))
print(key, bytes(x ^ key[i % 7] for i, x in enumerate(c)).decode())
