import re, base64, pathlib, math

SRC = pathlib.Path('./.metis-state/work/ov/.metis-web_54914682fb3d4aad99e20603dc771ae2.js')
OUT = pathlib.Path('./.metis-state/work/ov/deob')
OUT.mkdir(exist_ok=True)
s = SRC.read_text(encoding='utf-8', errors='replace')

# 1. string array of _0xbdf2
a0 = s.find('function _0xbdf2(){var _0x1c2bc1=[')
a1 = s.find('];', a0)
body = s[a0 + len('function _0xbdf2(){var _0x1c2bc1=['):a1]
arr = []
for m in re.finditer(r"'((?:[^'\\]|\\.)*)'", body):
    arr.append(m.group(1))
print('array len', len(arr))

OFF_2EBD = -0x1082 + -0x104c + 0xb8f * 0x3   # 479
CUSTOM = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789+/='
STD = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
def b64_utf8(x):
    x = ''.join(STD[CUSTOM.index(c)] if c in CUSTOM else '' for c in x)
    x = x.rstrip('=')
    pad = x + '=' * (-len(x) % 4)
    raw = base64.b64decode(pad, validate=False)
    try:
        return raw.decode('utf-8')
    except Exception:
        return raw.decode('latin1')

def dec(idx):
    return b64_utf8(arr[idx])

# 2. rotation: evaluate checksum expression
ri = s.find('var _0x9bb395=')
re_end = s.find(';if(_0x9bb395===', ri)
expr = s[ri + len('var _0x9bb395='):re_end]
tgt_m = re.search(r'\}\(_0xbdf2,([^)]*)\)\);', s)
target = eval(tgt_m.group(1).replace('0x', '0x'))
print('target', target)

def pint(v):
    if isinstance(v, float) or isinstance(v, int):
        return float(v)
    m = re.match(r'^\s*([+-]?)(0[xX][0-9a-fA-F]+|[0-9]+)', str(v))
    if not m:
        return float('nan')
    sign = -1 if m.group(1) == '-' else 1
    t = m.group(2)
    n = int(t, 16) if t[:2].lower() == '0x' else int(t, 10)
    return float(sign * n)

def dec2(idx_raw):
    # _0x2ebd with already-literal index (pre-subtraction)
    return dec(idx_raw - OFF_2EBD)

def f21(a, b):
    return dec2(a - 0x2fe)
def f63(a, b):
    return dec2(b - -0xb8)

pyexpr = expr.replace('parseInt(', 'pint(').replace('_0x21e0ac(', 'f21(').replace('_0x63c566(', 'f63(')
pyexpr = pyexpr.replace('_0x2ebd(', 'dec2(')
ok = False
for r in range(len(arr) * 2):
    try:
        v = eval(pyexpr, {'pint': pint, 'f21': f21, 'f63': f63, 'dec2': dec2})
        if v == target:
            ok = True
            print('rotation', r, 'matched')
            break
    except Exception as e:
        pass
    arr.append(arr.pop(0))
print('rotation ok', ok)

# 3. decode all entries after rotation
decoded = []
for i in range(len(arr)):
    try:
        decoded.append(dec(i))
    except Exception:
        decoded.append('<ERR>')
(OUT / 'strings_all.txt').write_text('\n'.join(f'{i}\t{d!r}' for i, d in enumerate(decoded)))

# 4. replace literal decoder calls
def rep_2ebd(m):
    a = int(m.group(1), 16)
    return repr(dec2(a)).replace("'", '"')[:200] if True else m.group(0)
def rep_6af(m):
    a = int(m.group(1), 16)
    return repr(dec2(a - 0xf6)).replace("'", '"')[:200]

out = re.sub(r'_0x6af348\((0x[0-9a-f]+),(0x[0-9a-f]+)\)', rep_6af, s)
out = re.sub(r'_0x2ebd\((0x[0-9a-f]+),(0x[0-9a-f]+)\)', rep_2ebd, out)
(OUT / 'worker_deob.js').write_text(out)
print('written', len(out))
