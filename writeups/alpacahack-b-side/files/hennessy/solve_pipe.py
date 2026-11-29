#!/usr/bin/env python3
# Hennessy solver for `metis remote pipe`: stdin=server bytes, stdout=to server, RESULT on stderr.
import os, re, sys, ast

def gen_sbox():
    p = q = 1
    sb = [0] * 256
    while True:
        p = p ^ ((p << 1) & 0xFF) ^ (0x1B if p & 0x80 else 0)
        q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 0xFF
        if q & 0x80: q ^= 0x09
        r = lambda x, n: ((x << n) | (x >> (8 - n))) & 0xFF
        sb[p] = q ^ r(q, 1) ^ r(q, 2) ^ r(q, 3) ^ r(q, 4) ^ 0x63
        if p == 1: break
    sb[0] = 0x63
    return sb
S = gen_sbox()
assert S[1] == 0x7C and S[0x53] == 0xED
RCON = [0x00, 1, 2, 4, 8, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]

def xt(a): return ((a << 1) ^ 0x1B) & 0xFF if a & 0x80 else a << 1

def expand(key):
    w = [list(key[i:i+4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        t = list(w[-1])
        if i % 4 == 0:
            t = t[1:] + t[:1]; t = [S[b] for b in t]; t[0] ^= RCON[i // 4]
        w.append([a ^ b for a, b in zip(t, w[-4])])
    return [w[4*i:4*i+4] for i in range(11)]

def reverse(last):
    w = [None] * 44
    w[40:44] = [list(last[i:i+4]) for i in range(0, 16, 4)]
    for i in range(43, 3, -1):
        if i % 4 == 0:
            t = w[i-1][1:] + w[i-1][:1]; t = [S[b] for b in t]; t[0] ^= RCON[i // 4]
            w[i-4] = [a ^ b for a, b in zip(w[i], t)]
        else:
            w[i-4] = [a ^ b for a, b in zip(w[i], w[i-1])]
    return bytes(sum(w[:4], []))

def encrypt(key, pt):
    ks = expand(key)
    s = [list(pt[i:i+4]) for i in range(0, 16, 4)]
    def ark(k):
        for i in range(4):
            for j in range(4): s[i][j] ^= k[i][j]
    def sub():
        for i in range(4):
            for j in range(4): s[i][j] = S[s[i][j]]
    def shift():
        s[0][1], s[1][1], s[2][1], s[3][1] = s[1][1], s[2][1], s[3][1], s[0][1]
        s[0][2], s[1][2], s[2][2], s[3][2] = s[2][2], s[3][2], s[0][2], s[1][2]
        s[0][3], s[1][3], s[2][3], s[3][3] = s[3][3], s[0][3], s[1][3], s[2][3]
    def mix():
        for a in s:
            t = a[0] ^ a[1] ^ a[2] ^ a[3]; u = a[0]
            a[0] ^= t ^ xt(a[0] ^ a[1]); a[1] ^= t ^ xt(a[1] ^ a[2])
            a[2] ^= t ^ xt(a[2] ^ a[3]); a[3] ^= t ^ xt(a[3] ^ u)
    ark(ks[0])
    for r in range(1, 10):
        sub(); shift(); mix(); ark(ks[r])
    sub(); shift(); ark(ks[10])
    return bytes(sum(s, []))

buf = b""
def fill():
    global buf
    c = os.read(0, 65536)
    if not c: raise EOFError(buf[-200:])
    buf += c

def send(b):
    sys.stdout.write(b.decode()); sys.stdout.flush()

def part(vals):
    d = {}; return tuple(d.setdefault(v, len(d)) for v in vals)

def solve_byte(obs, mp):
    op = part(obs); best = None; cands = []
    for k in range(256):
        sp = part([mp[x ^ k] for x in range(256)])
        if sp == op: cands.append(k)
    if len(cands) == 1: return cands[0]
    # fallback: choose k whose partition refines observed with fewest extra classes
    sc = []
    for k in range(256):
        m = [mp[x ^ k] for x in range(256)]
        ok = all(len({op[x] for x in range(256) if m[x] == v}) == 1 for v in set(m))
        if ok: sc.append((len(set(m)) - len(set(op)), k))
    sc.sort()
    if not sc: raise RuntimeError("no candidate")
    sys.stderr.write(f"ambiguous {cands} fallback {sc[:3]}\n")
    return cands[0] if cands else sc[0][1]

def main():
    global buf
    while True:
        m = re.search(rb"TESTER: ([0-9a-f]{32})\r?\n.*?inv_Sbox=(\[[^\]]*\])\r?\n", buf, re.S)
        if m: break
        fill()
    tester = bytes.fromhex(m.group(1).decode()); mp = ast.literal_eval(m.group(2).decode())
    buf = buf[m.end():]
    last = bytearray(16)
    pat = re.compile(rb"pt: ([0-9a-f]{32})\r?\n")
    for i in range(16):
        req = []
        for v in range(256):
            ct = bytearray(16); ct[i] = v
            req.append("decrypt\n%s\n" % ct.hex())
        send("".join(req).encode())
        outs = []
        while len(outs) < 256:
            m = pat.search(buf)
            if not m: fill(); continue
            outs.append(m.group(1)); buf = buf[m.end():]
        last[i] = solve_byte(outs, mp)
        sys.stderr.write(f"round10[{i}]={last[i]:02x}\n")
    key = reverse(bytes(last))
    main_ct = encrypt(key, tester)
    sys.stderr.write(f"key={key.hex()} main_ct={main_ct.hex()}\n")
    send(("check\n%s\n" % main_ct.hex()).encode())
    while True:
        m = re.search(rb"ct: (b'[^\n]*'|b\"[^\n]*\"|none)\r?\n", buf)
        if m: break
        try: fill()
        except EOFError: break
    if not m:
        sys.stderr.write("no check reply: %r\n" % buf[-300:]); return
    r = m.group(1).decode()
    if r == "none": sys.stderr.write("check failed\n"); return
    sys.stderr.write("RESULT:%s\n" % ast.literal_eval(r).decode())

main()
