import re, pathlib, sys, json
def json_s(v):
    return json.dumps(v)
BASE = pathlib.Path('./.metis-state/work/ov')
exec(compile((BASE / 'deob.py').read_text(), 'deob.py', 'exec'))  # arr rotated, dec(), dec2(), s, OUT

# wrapper functions: function NAME(p,q){return _0x6af348(X,Y);}  or _0x2ebd(X,Y)
wr = {}
for m in re.finditer(r'function (_0x[0-9a-f]+)\((_0x[0-9a-f]+),(_0x[0-9a-f]+)\)\{return (_0x6af348|_0x2ebd)\(([^(),]+),([^(),]+)\);\}', s):
    wr[m.group(1)] = (m.group(2), m.group(3), m.group(4), m.group(5), m.group(6))
print('wrappers', len(wr))

def call_wrapper(name, a, b):
    p1, p2, target, X, Y = wr[name]
    env = {p1: a, p2: b}
    def ev(e):
        e2 = re.sub(r'_0x[0-9a-f]+', lambda mm: str(env.get(mm.group(0), mm.group(0))), e)
        return eval(e2)
    x = ev(X); y = ev(Y)
    if target == '_0x6af348':
        return dec2(x - 0xf6)
    return dec2(x)

out2 = s
names = list(wr.keys())
for nm in names:
    pat = re.compile(re.escape(nm) + r'\((0x[0-9a-f]+),(0x[0-9a-f]+)\)')
    def rp(m, nm=nm):
        try:
            v = call_wrapper(nm, int(m.group(1), 16), int(m.group(2), 16))
            return json_s(v)
        except Exception:
            return m.group(0)
    out2 = pat.sub(rp, out2)
# resolve remaining literal 6af/2ebd calls too
out2 = re.sub(r'_0x6af348\((0x[0-9a-f]+),(0x[0-9a-f]+)\)', lambda m: json_s(dec2(int(m.group(1), 16) - 0xf6)), out2)
out2 = re.sub(r'_0x2ebd\((0x[0-9a-f]+),(0x[0-9a-f]+)\)', lambda m: json_s(dec2(int(m.group(1), 16))), out2)
(OUT / 'worker_deob2.js').write_text(out2)
print('written2', len(out2))
