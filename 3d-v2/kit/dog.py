from quad import *
import sys,time
t0=time.time(); H=np.array([0,1.12,.15])
o=dict(w=1.06,lw=1.18,tail_r=[.075,.082,.090,.092,.082,.040],tail_l=.155,tail_f=[1.1,1.5,1.7,1.7,1.5],jaw=(0,-.115,.075),ear=(.215,.165,-.03),brow=(.125,.165,.20),nw=1.22,chestfur=1.7,tail_flow=-.45)
bones,b=body(H,o); bones.append(dict(name='tongue',head=H+[0,-.19,.09],parent='jaw'))
for s,S in((1,'L'),(-1,'R')): bones.append(dict(name='flap'+S,head=H+[s*.325,-.02,-.01],parent='ear'+S))
q=lambda f,*a,**k:b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q('ell',(0,.045,-.04),(.292,.268,.285),k=.10,bone='head',flow=(0,.3,-1),fur=.48)
q('ell',(.140,-.075,.02),(.165,.155,.190),k=.09,bone='head',m=True,flow=(.5,-.8,-.5),fur=.75)
q('ell',(.105,.125,.150),(.100,.055,.085),k=.07,bone='head',m=True,rz=-4,flow=(.3,.7,-.6),fur=.32)
# snout: broad, soft, slightly raised at the tip
q('cone',(0,-.030,.14),(0,-.060,.365),.128,.088,k=.085,bone='head',flow=(0,.45,-1),fur=.2)
q('ell',(.052,-.102,.300),(.080,.062,.125),k=.04,bone='head',m=True,flow=(.7,-.5,-.8),fur=.17)
# floppy ears
q('ell',(.262,.125,-.02),(.085,.062,.095),k=.055,bone='earL',m=True,rz=-38,flow=(.8,-.5,0),fur=.6)
q('ell',(.338,.005,-.012),(.046,.135,.108),k=.05,bone='earL',m=True,rz=10,flow=(.1,-1,0),fur=.75)
q('ell',(.352,-.135,.000),(.040,.120,.092),k=.05,bone='flapL',m=True,rz=2,flow=(0,-1,.05),fur=.95)
E=np.array([.122,.048,.178]); ER=.078
q('ell',E+[0,0,.026],(.077,.075,.074),k=.045,m=True,op=1)
# mouth: a long gap that turns up at the corners, the jaw below it
q('ell',(0,-.172,.262),(.112,.026,.150),k=.016,op=1,rx=4)
q('cone',(0,-.190,.05),(0,-.232,.275),.104,.062,k=.026,bone='jaw',flow=(0,-.4,-1),fur=.28)
q('ell',(0,-.176,.225),(.070,.034,.115),k=.012,op=1,rx=4)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
BASE='#d39a4a';LT='#f0d09a';CR='#f9e8c8';DK='#b06f2a'
A,v,f,n=mesh(b,(-.66,-.03,-1.45),(.66,1.72,.72),h=.0088,tris=int(sys.argv[1]) if len(sys.argv)>1 else 46000)
b.paint((0,.62,.27),(.19,.34,.17),col=CR,fur=1.6,soft=.5,amt=.9)
b.paint((0,.28,.12),(.16,.25,.20),col=LT,soft=.5)
b.paint((.196,.04,.29),(.13,.10,.16),col=LT,soft=.4,m=True); b.paint((.33,.04,.07),(.12,.085,.16),col=LT,soft=.4,m=True)
b.paint((0,.15,-1.0),(.2,.09,.7),col=LT,soft=.5,amt=.8)
P((0,-.10,.33),(.150,.11,.19),col=CR,fur=.17,soft=.4,amt=.85); P((0,-.235,.20),(.13,.07,.16),col=CR,fur=.3,soft=.4)
P((0,.08,.27),(.036,.17,.12),col=LT,fur=.18,soft=.6,amt=.8)
P((.125,.165,.21),(.050,.026,.06),col=LT,fur=.4,soft=.6,m=True,amt=.7)
P((.345,-.08,.0),(.10,.26,.16),col=DK,soft=.4,m=True,amt=.72)
P(E+[0,0,.03],(.105,.10,.11),col=DK,fur=.12,soft=.3,m=True,amt=.6)
P(E+[0,0,.03],(.086,.083,.11),col='#3a1d10',fur=.05,soft=.06,m=True)
P((0,-.180,.215),(.098,.040,.150),col='#4e141e',fur=0,soft=.12)
a=attributes(b,A,v,f,n,bones,sig=.018,csig=.016,base=BASE)
# sun-bleached streaks so the gold is never one flat tone
C=a['C'];st=np.clip(.5+.9*fbm(np.c_[v[:,0]*9,v[:,1]*3.2,v[:,2]*5],3,8),0,1);back=np.clip((-v[:,2]+.02)*3+.25,0,1)*(v[:,1]<1.6)
C+= (srgb(DK)-C)*((1-st)*.42*back)[:,None]; C+=(srgb(LT)-C)*(st*.22)[:,None]; a['C']=C
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
N0=H+[0,-.030,.448];nc=Clay(N0);nc.ell((0,.012,0),(.064,.040,.042),k=.03,bone='head').ell((0,-.018,-.004),(.036,.034,.036),k=.035,bone='head').ell((.030,-.008,.038),(.014,.011,.018),k=.010,op=1,m=True,rz=25).ell((0,-.042,.038),(.004,.034,.018),k=.010,op=1)
A2,v2,f2,n2=mesh(nc,N0-[.1,.09,.08],N0+[.1,.08,.08],h=.0032,tris=3200);a2=attributes(nc,A2,v2,f2,n2,bones,smooth=0,base='#241a1c');g.add('nose',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
# tongue: rests on the jaw and hangs a little over the lip
tc=Clay(H+[0,-.026,-.004]);tc.cone((0,-.158,.10),(0,-.150,.30),.040,.046,k=.03,bone='jaw').cone((0,-.150,.30),(0,-.176,.385),.046,.040,k=.03,bone='jaw');tc.ell((0,-.112,.22),(.12,.026,.30),k=.02,op=1,rx=3).ell((0,-.232,.18),(.12,.050,.30),k=.02,op=1).cone((0,-.128,.10),(0,-.128,.36),.008,.006,k=.014,op=1)
A2,v2,f2,n2=mesh(tc,H+[-.09,-.29,.03],H+[.09,-.08,.47],h=.0045,tris=1800);g.add('tongue',v2,f2,n2,bone='tongue',C=np.tile(srgb('#e0788a'),(len(v2),1)))
nm=[x_['name'] for x_ in bones];bi=nm.index('head')
PL=[onskin(A,curve([(0,-.072,.46),(0,-.105,.45),(0,-.140,.43)],12)+H)]
for s in(1,-1):PL.append(onskin(A,curve([(0,-.138,.43),(s*.040,-.150,.41),(s*.085,-.142,.36),(s*.118,-.128,.28),(s*.142,-.106,.21)],34)+H))
vv,ff,nn,ww=line(PL,.0050,bi,len(bones));g.add('lips',vv,ff,nn,W=ww)
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER)),open('../out/dog.json','w'));g.save('../out/dog.glb');print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
