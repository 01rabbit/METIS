import json, struct, collections, sys
o = json.load(open('others.json'))
g = json.load(open('gpos.json'))
rows = o.get('86', [])
print('SET_POSITION_TARGET_GLOBAL_INT n', len(rows))
c = collections.Counter()
for ts, sysid, comp, hx in rows:
    pl = bytes.fromhex(hx)
    if len(pl) < 51: pl = pl + b'\0'*(51-len(pl))
    t, lat, lon, alt = struct.unpack('<Iiif', pl[:16])
    mask, frame = struct.unpack('<HB', pl[48:51])
    c[(sysid, mask, frame)] += 1
print('(sys,mask,frame) counts', c)
print('first 5 and sample')
for ts, sysid, comp, hx in rows[:3]:
    pl = bytes.fromhex(hx)
    pl = pl + b'\0'*(51-len(pl)) if len(pl) < 51 else pl
    t, lat, lon, alt = struct.unpack('<Iiif', pl[:16])
    print(ts, sysid, t, lat/1e7, lon/1e7, alt, len(hx)//2)
print('COMMAND_LONG')
cl = o.get('76', [])
cc = collections.Counter()
for ts, sysid, comp, hx in cl:
    pl = bytes.fromhex(hx)
    if len(pl) < 33: pl = pl + b'\0'*(33-len(pl))
    p = struct.unpack('<7fHBBB', pl[:33])
    cc[(p[7], p[8], p[9], p[10] if False else 0)] += 1
print(cc.most_common(10))
print('STATUSTEXT sample (sys 3 first 5)')
st = [r for r in o.get('251', []) if r[1] == 3][:5]
for r in st:
    pl = bytes.fromhex(r[3]); print(r[0], pl[1:].split(b'\0')[0][:60])
print('STATUSTEXT sample attacker/sys2 first 3')
for r in [r for r in o.get('251', []) if r[1] != 3][:3]:
    pl = bytes.fromhex(r[3]); print(r[0], r[1], pl[1:].split(b'\0')[0][:60])
