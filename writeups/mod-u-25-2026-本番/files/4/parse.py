import struct, sys, json, collections
path = sys.argv[1]
data = open(path, 'rb').read()
magic = data[:4]
if magic in (b'\xd4\xc3\xb2\xa1', b'\x4d\x3c\xb2\xa1'):
    e = '<'
elif magic in (b'\xa1\xb2\xc3\xd4', b'\xa1\xb2\x3c\x4d'):
    e = '>'
else:
    sys.exit('not classic pcap: %r' % magic)
linktype = struct.unpack(e+'I', data[20:24])[0]
off = 24
pkts = []
while off + 16 <= len(data):
    ts_s, ts_us, incl, orig = struct.unpack(e+'IIII', data[off:off+16])
    off += 16
    pkts.append((ts_s + ts_us/1e6, data[off:off+incl]))
    off += incl
print('linktype', linktype, 'packets', len(pkts))

def udp_payloads(frame):
    if linktype == 1:
        p = frame[14:]; et = struct.unpack('>H', frame[12:14])[0]
        while et == 0x8100:
            et = struct.unpack('>H', p[2:4])[0]; p = p[4:]
    elif linktype == 113:
        p = frame[16:]; et = struct.unpack('>H', frame[14:16])[0]
    elif linktype == 101:
        p = frame; et = 0x0800
    else:
        return None
    if et != 0x0800 or len(p) < 20: return None
    ihl = (p[0] & 0xf) * 4
    if p[9] != 17: return None
    src = '.'.join(str(b) for b in p[12:16]); dst = '.'.join(str(b) for b in p[16:20])
    u = p[ihl:]
    sp, dp, ln = struct.unpack('>HHH', u[:6])
    return (src, sp, dst, dp, u[8:ln])

def mav(buf):
    msgs = []
    i = 0
    while i < len(buf):
        b = buf[i]
        if b == 0xFE and i + 8 <= len(buf):
            L = buf[i+1]; end = i + 8 + L
            if end <= len(buf):
                msgs.append(dict(v=1, seq=buf[i+2], sys=buf[i+3], comp=buf[i+4], msg=buf[i+5], pl=buf[i+6:i+6+L]))
                i = end; continue
        elif b == 0xFD and i + 10 <= len(buf):
            L = buf[i+1]; inc = buf[i+2]
            hdr = 10
            end = i + hdr + L + 2 + (13 if inc & 1 else 0)
            if end <= len(buf):
                msgid = buf[i+7] | (buf[i+8] << 8) | (buf[i+9] << 16)
                msgs.append(dict(v=2, seq=buf[i+4], sys=buf[i+5], comp=buf[i+6], msg=msgid, pl=buf[i+hdr:i+hdr+L]))
                i = end; continue
        i += 1
    return msgs

NAMES = {0:'HEARTBEAT',1:'SYS_STATUS',24:'GPS_RAW_INT',30:'ATTITUDE',33:'GLOBAL_POSITION_INT',
 39:'MISSION_ITEM',44:'MISSION_COUNT',47:'MISSION_ACK',73:'MISSION_ITEM_INT',75:'COMMAND_INT',
 76:'COMMAND_LONG',77:'COMMAND_ACK',84:'SET_POSITION_TARGET_LOCAL_NED',86:'SET_POSITION_TARGET_GLOBAL_INT',
 147:'BATTERY_STATUS',253:'STATUSTEXT',230:'ESTIMATOR_STATUS',245:'EXTENDED_SYS_STATE',
 105:'HIGHRES_IMU',109:'RADIO_STATUS',74:'VFR_HUD',62:'NAV_CONTROLLER_OUTPUT',42:'MISSION_CURRENT',43:'MISSION_REQUEST_LIST',46:'MISSION_ITEM_REACHED'}
cnt = collections.Counter()
flows = collections.Counter()
gpos = collections.defaultdict(list)
others = collections.defaultdict(list)
for ts, fr in pkts:
    u = udp_payloads(fr)
    if not u: continue
    src, sp, dst, dp, pl = u
    flows[(src, sp, dst, dp)] += 1
    for m in mav(pl):
        cnt[(m['sys'], m['comp'], m['msg'], NAMES.get(m['msg'], '?'))] += 1
        if m['msg'] == 33 and len(m['pl']) >= 28:
            t, lat, lon, alt, ralt, vx, vy, vz, hdg = struct.unpack('<IiiiihhhH', m['pl'][:28])
            gpos[m['sys']].append((round(ts,3), t, lat/1e7, lon/1e7, alt/1000, ralt/1000, vx, vy, vz, hdg))
        elif m['msg'] in (253, 76, 75, 84, 86, 39, 73, 44, 77):
            others[m['msg']].append((round(ts,3), m['sys'], m['comp'], m['pl'].hex()))
print('flows:')
for k, v in flows.most_common(20): print(' ', k, v)
print('msg counts (sys,comp,msgid,name):')
for k, v in sorted(cnt.items()): print(' ', k, v)
print('GLOBAL_POSITION_INT per sys:')
for s, rows in gpos.items():
    lats = [r[2] for r in rows]; lons = [r[3] for r in rows]
    print('  sys', s, 'n', len(rows), 'time', rows[0][0], rows[-1][0], 'lat', min(lats), max(lats), 'lon', min(lons), max(lons))
with open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/gpos.json','w') as f:
    json.dump({str(k): v for k, v in gpos.items()}, f)
with open('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/others.json','w') as f:
    json.dump({str(k): v for k, v in others.items()}, f)
