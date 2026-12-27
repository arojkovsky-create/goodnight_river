"""Tileable fabric prints drawn by code: print.jpg (flowers for the cushion), blanket.jpg (soft plaid)."""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
rg=np.random.default_rng(3);S=2048
def tile(d,f):
    for ox in(-S,0,S):
        for oy in(-S,0,S): f(d,ox,oy)
im=Image.new('RGB',(S,S),(206,220,222));d=ImageDraw.Draw(im)
pts=[]
for _ in range(4000):
    p=rg.uniform(0,S,2);dl=[np.hypot(*(np.minimum(abs(p-q),S-abs(p-q)))) for q in pts]
    if not dl or min(dl)>250: pts.append(p)
for i,p in enumerate(pts):
    a0=rg.uniform(0,6.28);r=rg.uniform(44,62);col=[(196,72,72),(222,126,98),(98,132,178)][i%3];dk=tuple(int(c*.72) for c in col)
    def f(d,ox,oy):
        x,y=p+[ox,oy]
        for s in(-1,1):
            q=[(x+np.cos(a0+s*.9)*t*110+np.cos(a0+s*.9+1.57)*s*22*np.sin(t*2.4),y+np.sin(a0+s*.9)*t*110+np.sin(a0+s*.9+1.57)*s*22*np.sin(t*2.4)) for t in np.linspace(.3,1,9)];d.line(q,fill=(110,146,112),width=9)
            for t in(4,6,8):
                u,v=q[t]
                for z in(-1,1): e=a0+s*.9+z*.9;d.polygon([(u,v),(u+np.cos(e-.4)*22,v+np.sin(e-.4)*22),(u+np.cos(e)*44,v+np.sin(e)*44),(u+np.cos(e+.4)*22,v+np.sin(e+.4)*22)],fill=(124,162,122))
        for k in range(5):
            a=a0+k*1.2566;cx,cy=x+np.cos(a)*r*.62,y+np.sin(a)*r*.62;d.ellipse([cx-r*.5,cy-r*.5,cx+r*.5,cy+r*.5],fill=col);d.line([(x,y),(x+np.cos(a)*r*.95,y+np.sin(a)*r*.95)],fill=dk,width=6)
        d.ellipse([x-r*.27,y-r*.27,x+r*.27,y+r*.27],fill=(240,200,96))
    tile(d,f)
for _ in range(120):
    p=rg.uniform(0,S,2)
    if min(np.hypot(*(np.minimum(abs(p-q),S-abs(p-q)))) for q in pts)>140: tile(d,lambda d,ox,oy:d.ellipse([p[0]+ox-9,p[1]+oy-9,p[0]+ox+9,p[1]+oy+9],fill=(184,96,98)))
im.resize((768,768),Image.LANCZOS).save('../out/tex/print.jpg',quality=88)
