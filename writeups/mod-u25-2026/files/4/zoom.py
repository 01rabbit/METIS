import json
from PIL import Image, ImageDraw
g = json.load(open('gpos.json'))
rows = [r for r in g['3'] if r[0] >= 1795000450]
# text band: lat above threshold; diagonal transit points also pass through, keep all for now
lat = [r[2] for r in rows]; lon=[r[3] for r in rows]
print('n', len(rows), 'lat', min(lat), max(lat), 'lon', min(lon), max(lon))
# consider dense band: lat > 34.47985
sel = [r for r in rows if r[2] > 34.47985]
print('sel', len(sel), 'lat', min(r[2] for r in sel), max(r[2] for r in sel), 'lon', min(r[3] for r in sel), max(r[3] for r in sel))
x0=min(r[3] for r in sel); x1=max(r[3] for r in sel); y0=min(r[2] for r in sel); y1=max(r[2] for r in sel)
W=1800; H=int(W*(y1-y0)/(x1-x0)*1.2)+60
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
for r in sel:
    x=(r[3]-x0)/(x1-x0)*(W-60)+30; y=H-30-(r[2]-y0)/(y1-y0)*(H-60)
    d.rectangle((x-1,y-1,x+1,y+1),fill='black')
im.save('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/text_zoom.png')
print('size', W, H)
