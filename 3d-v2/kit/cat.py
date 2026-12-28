from quad import *
import sys,time
t0=time.time(); H=np.array([0,1.09,.15])
o=dict(tail_r=[.075,.085,.100,.115,.122,.112,.050],tail_f=[.8,1.05,1.25,1.35,1.4,1.4],jaw=(0,-.125,.10),ear=(.19,.20,-.03),brow=(.14,.17,.22),nw=1.12)
bones,b=body(H,o); bones.append(dict(name='tong',head=H+[0,-.17,.09],parent='jaw'))
q=lambda f,*a,**k:b.p.extend(getattr(Clay(H),f)(*a,**k).p)
# head: wide and round, puffy cheeks, tiny muzzle
q('ell',(0,.02,-.02),(.335,.272,.285),k=.10,bone='head',flow=(0,.35,-1),fur=.62)
q('ell',(.185,-.085,.02),(.175,.150,.190),k=.09,bone='head',m=True,flow=(.75,-.55,-.55),fur=1.05)
q('ell',(0,-.050,.205),(.105,.085,.115),k=.08,bone='head',flow=(0,.6,-1),fur=.2)
q('ell',(.052,-.100,.262),(.068,.052,.066),k=.018,bone='head',m=True,flow=(.8,-.1,-.7),fur=.17)
q('ell',(.125,.120,.170),(.110,.045,.075),k=.07,bone='head',m=True,rz=4,flow=(.3,.7,-.6),fur=.4)
# ears: hollow triangles
q('cone',(.195,.185,-.035),(.262,.385,-.045),.138,.020,k=.045,bone='earL',m=True,flow=(.25,1,0),fur=.36)
q('cone',(.190,.170,.050),(.258,.360,.012),.110,.012,k=.022,op=1,m=True)
E=np.array([.134,.030,.172]); ER=.088
q('ell',E+[0,0,.030],(.086,.085,.080),k=.05,m=True,op=1)
# mouth
q('ell',(0,-.150,.245),(.072,.017,.080),k=.012,op=1,rx=6)
q('cone',(0,-.168,.07),(0,-.190,.226),.083,.042,k=.024,bone='jaw',flow=(0,-.4,-1),fur=.26)
q('ell',(0,-.156,.205),(.046,.024,.066),k=.010,op=1,rx=6)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
OR='#d8792c';DK='#a4481a';WH='#fbf1e2';CR='#f6d3a0'
A,v,f,n=mesh(b,(-.62,-.03,-1.62),(.62,1.72,.62),h=.0088,tris=int(sys.argv[1]) if len(sys.argv)>1 else 46000)
# whites and soft creams
b.paint((0,.62,.27),(.150,.30,.17),col=WH,fur=1.35,soft=.35)
b.paint((0,.30,.12),(.14,.25,.20),col=CR,soft=.5)
b.paint((.185,.04,.29),(.13,.115,.15),col=WH,soft=.22,m=True); b.paint((.318,.04,.07),(.12,.085,.15),col=WH,soft=.25,m=True)
P((0,-.115,.27),(.150,.105,.16),col=WH,fur=.17,soft=.3); P((0,-.205,.16),(.17,.08,.17),col=WH,fur=.45,soft=.4)
P((.165,-.125,.15),(.10,.085,.12),col=CR,soft=.5,m=True,amt=.8)
P((0,.05,.28),(.034,.15,.10),col=CR,fur=.16,soft=.5,amt=.75)
P(E+[0,0,.03],(.128,.120,.12),col='#e39a52',fur=.13,soft=.30,m=True,amt=.75)
P(E+[0,0,.03],(.092,.089,.12),col='#8a4a22',fur=.05,soft=.10,m=True)
for q_ in ((0,-.105,.33),(.03,-.145,.31),(.07,-.143,.29),(.108,-.120,.25)): P(q_,(.016,.016,.05),fur=.03,soft=.5,m=True)
P((.232,.27,.018),(.070,.135,.060),col='#e79a8c',fur=.10,soft=.3,m=True,nrm=(0,0,1),rz=-16)
P((0,-.158,.20),(.060,.029,.090),col='#5a1826',fur=0,soft=.12)
a=attributes(b,A,v,f,n,bones,sig=.018,csig=.014,base=OR)
# tabby coat, painted as a function of place
C=a['C'];x,y,z=v.T;h=v-H;wob=fbm(v*5,3,4)
def lay(m,col,amt=.85): C[:]=C+(srgb(col)-C)*(np.clip(m,0,1)*amt)[:,None]
notwhite=np.clip((np.linalg.norm(C-srgb(WH),axis=1)-.18)*5,0,1)*np.clip((C[:,0]-C[:,2]-.25)*6,0,1)
al=(y*.75-z*.55); trunk=(h[:,1]<-.24)&(z>-.50)
side=np.clip((np.abs(x)*5+(-z)*3.2-.25)*2,0,1)
lay(stripe(v,al*46+wob*2.6+np.abs(x)*3,.62,.86)*side*notwhite*trunk*(y>.10),DK)
leg=(y<.42)&(z>.08)&(np.abs(x)<.30); lay(stripe(v,y*52+wob*1.5,.72,.92)*leg*notwhite,DK,.6)
tl=np.clip((-z-.46)*9,0,1); lay(stripe(v,z*33+wob*1.2,.50,.74)*tl,DK); lay(np.clip((-z-1.27)*9+wob*.4,0,1),WH,1.)
hd=np.clip((h[:,1]+.17)*10,0,1)*np.clip((z+.2)*8,0,1)
# forehead M, cheek bars, crown stripes
fx=np.abs(h[:,0]);up=np.clip((h[:,1]-.10)*9,0,1)
lay(stripe(v,fx*62+1.55+wob*.9,.60,.85)*up*(fx<.17)*(np.linalg.norm(h-np.array([0,.02,0]),axis=1)<.40),DK)
lay(stripe(v,(h[:,1]-.35*fx)*58+wob*1.0+.6,.66,.88)*np.clip((fx-.235)*14,0,1)*(h[:,1]<.13)*hd*notwhite,DK,.8)
a['C']=C
# coat: ear edge
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
nc=Clay(H+[0,-.052,.318]);nc.ell((.020,.008,0),(.026,.016,.018),k=.018,bone='head',m=True,rz=-10).ell((0,-.010,.002),(.014,.018,.016),k=.018,bone='head')
nc.ell((.019,-.006,.018),(.007,.005,.010),k=.005,op=1,m=True)
A2,v2,f2,n2=mesh(nc,H+[-.07,-.11,.27],H+[.07,-.01,.37],h=.0024,tris=2400);g.add('nose',v2,f2,n2,bone='head',C=np.tile(srgb('#d9726c'),(len(v2),1)))
tc=Clay(H+[0,-.166,.165]);tc.ell((0,0,0),(.036,.010,.082),k=.02,bone='jaw')
A2,v2,f2,n2=mesh(tc,H+[-.06,-.20,.06],H+[.06,-.13,.27],h=.004,tris=900);g.add('tongue',v2,f2,n2,bone='tong',C=np.tile(srgb('#d9726c'),(len(v2),1)))
bi=[x_['name'] for x_ in bones].index('head');W=[]
for s in(1,-1):
    for i,(yy,ang) in enumerate(((-.082,.20),(-.100,.04),(-.118,-.14),(-.075,.42))):
        t=np.linspace(0,1,12);L=(.36,.38,.33,.22)[i];p0=H+np.array([s*(.088+.008*i),yy,.275-.012*i]);W.append(np.c_[p0[0]+s*L*t,p0[1]+L*(np.sin(ang)*t-.22*t*t),p0[2]+L*(.10*t-.42*t*t)])
vv,ff,nn,ww=tuft(W,.0030,bi,len(bones));g.add('whiskers',vv,ff,nn,W=ww)
PL=[onskin(A,curve([(0,-.078,.36),(0,-.105,.36),(0,-.128,.35)],12)+H)]
for s in (1,-1): PL.append(onskin(A,curve([(0,-.126,.35),(s*.030,-.146,.34),(s*.068,-.142,.32),(s*.100,-.122,.28),(s*.118,-.096,.25)],30)+H))
vv,ff,nn,ww=line(PL,.0050,bi,len(bones));g.add('lips',vv,ff,nn,W=ww)
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER)),open('../out/cat.json','w'));g.save('../out/cat.glb');print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
