"""Puffy golden 3D lettering for the menu: title, hero names, play sign. Font: Pacifico (OFL)."""
from human import *
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter,map_coordinates
import tempfile
tmp=tempfile.mkdtemp(); fonts={}
for s in('cyrillic','latin'):
    f=TTFont(os.path.join(os.path.dirname(__file__),f'../node_modules/@fontsource/pacifico/files/pacifico-{s}-400-normal.woff2')); f.flavor=None; f.save(f'{tmp}/{s}.ttf'); fonts[s]=ImageFont.truetype(f'{tmp}/{s}.ttf',300)
fc=fonts['cyrillic']; PX=300.
g=G2(); meta={}
def solid(img,name,pivot,R=.055,t=.018,plate=.030,col='#ffffff'):
    a=np.asarray(img,float)/255; sd=(edt(a>.5)-edt(a<=.5))/PX; sd=gaussian_filter(sd,3.)
    h_,w_=a.shape
    def mk(nm,grow,R,t,z0,h):
        def fn(P):
            u=(P[:,0]+pivot[0])*PX; v=(pivot[1]-P[:,1])*PX; d=map_coordinates(sd,[v,u],order=1,mode='nearest')+grow; q=np.maximum(R-d,0); w=np.maximum(np.abs(P[:,2]-z0)-t,0); return np.where(d<-.0,np.maximum(np.hypot(q,w)-R,-d),np.hypot(q,w)-R)
        ys,xs=np.nonzero(a>.5); m=grow+.02; lo=[xs.min()/PX-pivot[0]-m,pivot[1]-ys.max()/PX-m,z0-t-R-.02]; hi=[xs.max()/PX-pivot[0]+m,pivot[1]-ys.min()/PX+m,z0+t+R+.02]
        v,f,n=fmesh(fn,lo,hi,h,relax=2,tris=5200 if grow==0 else 2600); n=nrm(lap(f,len(v),n,2)); g.add(nm,v,f,n,C=np.tile([1.,1,1],(len(v),1)),uv=v[:,:2])
    mk(name,0,R,t,0,.0085); mk(name+'_b',plate,.022,.012,-.052,.012)
def word(txt,tag):
    """one solid per letter, pivot at the middle of its base line"""
    x=0; L=[]; W_=fc.getlength(txt)/PX
    for i,ch in enumerate(txt):
        adv=(fc.getlength(txt[:i+1])-fc.getlength(txt[:i]))
        if ch!=' ':
            F=fc if ch not in ',.' else fonts['latin']; im=Image.new('L',(int(adv)+240,620),0); ImageDraw.Draw(im).text((120,60),ch,font=F,fill=255); base=60+F.getmetrics()[0]
            nm=f'{tag}{i}'; solid(im,nm,((120+adv/2)/PX,base/PX)); L.append(dict(n=nm,x=round(x/PX+adv/2/PX-W_/2,4)))
        x+=adv
    meta[tag]=dict(w=W_,l=L)
word('Спокойной','a');word('ночи, река','b');word('Матюша','mat');word('Ульяша','uly');word('Ева','eva')
im=Image.new('L',(300,300),0); ImageDraw.Draw(im).polygon([(95,60),(95,240),(245,150)],fill=255); im=Image.fromarray((np.clip(gaussian_filter(np.asarray(im,float),14),0,255)).astype(np.uint8)); solid(im,'play',(.5,.5),R=.05,t=.02,plate=.02)
g.save(f'{OUT}/title.glb'); Glb.save(g,f'{OUT}/title.glb'); json.dump(meta,open(f'{OUT}/title.json','w'))
