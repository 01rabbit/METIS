import json
def enc(s):
    return '"' + s.replace('\\', '\\u005c').replace('"', '\\u0022') + '"'
p = '"42"'
for _ in range(4):
    p = enc(p)
assert '\\\\' not in p
x = p
for _ in range(5):
    x = json.loads(x)
assert x == "42", x
print(p)
