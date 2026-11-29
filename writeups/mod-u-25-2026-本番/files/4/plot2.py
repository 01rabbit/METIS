import json, struct
from PIL import Image, ImageDraw
exec(open('plot.py').read().split('# print servo')[0])
pen=None; pts=[]
state=[]
for e in ev:
    if e[1]=='CL' and e[2]==183 and e[3]==9.0:
        pen = e[4]
    elif e[1]=='SP':
        pts.append((e[2], e[3], pen, e[0]))
lat=[p[0] for p in pts]; lon=[p[1] for p in pts]
y0,y1,x0,x1=min(lat),max(lat),min(lon),max(lon)
W=H=1200
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def tr(a,b):
    return ((b-x0)/(x1-x0+1e-12)*(W-100)+50, H-50-(a-y0)/(y1-y0+1e-12)*(H-100))
prev=None; counts={}
for a,b,pen,t in pts:
    counts[pen]=counts.get(pen,0)+1
    q=tr(a,b)
    if prev is not None and pen==1900.0:
        d.line((prev,q),fill='black',width=3)
    prev=q
im.save('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/strokes_pen1900.png')
print('pen counts', counts, 'lat', y0,y1,'lon',x0,x1)
print('pen seq sample', [ (round(p[0],5), round(p[1],5), p[2]) for p in pts[:8]])
