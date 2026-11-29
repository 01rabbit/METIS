import json, struct
from PIL import Image, ImageDraw
o = json.load(open('others.json')); g = json.load(open('gpos.json'))
ev = []
for ts, s, c, hx in o['76']:
    pl = bytes.fromhex(hx); pl = pl + b'\0'*(33-len(pl))
    p = struct.unpack('<7fHBBB', pl[:33])
    ev.append((ts, 'CL', p[7], p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[8], p[9]))
for ts, s, c, hx in o['86']:
    pl = bytes.fromhex(hx); pl = pl + b'\0'*(51-len(pl))
    t, lat, lon, alt = struct.unpack('<Iiif', pl[:16])
    ev.append((ts, 'SP', lat/1e7, lon/1e7, alt))
ev.sort()
# print servo sequence compactly
cl = [e for e in ev if e[1]=='CL']
print('CL cmds:', [(e[0], e[2], e[3], e[4]) for e in cl[:12]])
print('CL params distinct:', sorted(set((e[2], e[3], e[4], e[9], e[10]) for e in cl))[:20])
sp = [e for e in ev if e[1]=='SP']
print('SP n', len(sp), 'first', sp[0][:5], 'last', sp[-1][:5])
# Plot attacker targets and sys3 track
def plot(points, path, W=1000, H=1000, lines=True, extra=None):
    xs=[p[1] for p in points]; ys=[p[0] for p in points]
    x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    def tr(lat,lon):
        x=(lon-x0)/(x1-x0+1e-12)*(W-80)+40; y=H-40-(lat-y0)/(y1-y0+1e-12)*(H-80)
        return (x,y)
    prev=None
    for p in points:
        q=tr(p[0],p[1])
        d.ellipse((q[0]-2,q[1]-2,q[0]+2,q[1]+2),fill='red')
        if lines and prev is not None: d.line((prev,q),fill='blue',width=1)
        prev=q
    im.save(path)
plot([(e[2],e[3]) for e in sp], '/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/attacker_targets.png')
s3=[(r[2],r[3]) for r in g['3']]
plot(s3, '/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/sys3_track.png', lines=False)
