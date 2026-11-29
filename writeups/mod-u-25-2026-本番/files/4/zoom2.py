import json
from PIL import Image, ImageDraw
g = json.load(open('gpos.json'))
rows = [r for r in g['3'] if r[0] >= 1795000450 and r[2] > 34.47985]
KX=91.4; KY=111.0
xs=[r[3]*KX for r in rows]; ys=[r[2]*KY for r in rows]
x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
W=2400; S=W/(x1-x0)
H=int((y1-y0)*S)+80
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
for r in rows:
    x=(r[3]*KX-x0)*S+20; y=H-40-(r[2]*KY-y0)*S
    d.ellipse((x-2,y-2,x+2,y+2),fill='black')
im.save('/Users/mao/Developer/GitHub/METIS/.metis-state/work/u25-4/text_aspect.png')
print(W,H)
