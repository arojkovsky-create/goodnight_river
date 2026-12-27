from sculpt import *
from birdkit import neck
import sys,time
t0=time.time(); Q=float(sys.argv[1]) if len(sys.argv)>1 else 1
H=np.array([0,1.015,.300]); NK=[(0,.60,.235),(0,.68,.270),(0,.76,.280),(0,.84,.278)]
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.38,-.16),parent='root'),dict(name='spine',head=(0,.40,-.06),parent='hips'),dict(name='chest',head=(0,.44,.08),parent='spine'),dict(name='tail',head=(0,.45,-.42),parent='hips')]
for i,p in enumerate(NK): bones.append(dict(name=f'n{i+1}',head=p,parent='chest'))
bones+=[dict(name='head',head=(0,.92,.278),parent='chest'),dict(name='jaw',head=H+[0,-.052,.095],parent='head')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='thigh'+S,head=(s*.14,.30,-.04),parent='hips'),dict(name='shin'+S,head=(s*.150,.165,-.09),parent='thigh'+S),dict(name='foot'+S,head=(s*.155,.045,-.045),parent='shin'+S)]
b=Clay()
b.ell((0,.385,-.10),(.292,.232,.410),k=.14,bone='spine',rx=-5,flow=(0,-.1,-1))
b.ell((0,.395,-.26),(.225,.190,.26),k=.14,bone='hips',rx=-12+20,flow=(0,.1,-1))
b.ell((0,.420,.135),(.245,.235,.225),k=.14,bone='chest',flow=(0,-.7,-.7))
b.ell((0,.300,.02),(.24,.16,.30),k=.12,bone='spine',flow=(0,-.2,-1))
b.ell((0,.485,-.14),(.215,.155,.36),k=.12,bone='spine',rx=-4,flow=(0,-.05,-1))
b.cone((0,.45,-.44),(0,.565,-.585),.125,.045,k=.10,bone='tail',flow=(0,.55,-1))
neck(b,[(0,.50,.15)]+NK+[H+[0,-.03,-.02]],[.215,.172,.140,.122,.117,.135],[('chest',0),('n1',.18),('n2',.38),('n3',.56),('n4',.74)],n=16,k=.05)
b.ell((.140,.285,-.04),(.075,.095,.10),k=.07,bone='thighL',m=True,flow=(0,-1,-.2))
q=lambda f,*a,**k:b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q('ell',(0,.022,-.018),(.158,.158,.172),k=.08,bone='head',flow=(0,.1,-1),fur=.5)
q('ell',(.075,-.040,.018),(.090,.088,.110),k=.07,bone='head',m=True,flow=(.3,-.4,-1),fur=.5)
q('ell',(0,-.030,.115),(.082,.060,.060),k=.05,bone='head',flow=(0,.3,-1),fur=.22)
q('cone',(0,.160,-.05),(.012,.200,-.095),.022,.008,k=.03,bone='head',flow=(0,1,-.5),fur=1.0)
E=np.array([.1085,.038,.078]); ER=.0480
q('ell',E+[.014,0,.006],(.046,.049,.049),k=.026,m=True,op=1)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
P(E+[.006,0,.010],(.052,.054,.056),col='#d9c3ac',fur=.10,soft=.3,m=True)
P((.105,-.052,.070),(.050,.034,.05),col='#f3c3ae',fur=.3,soft=.8,m=True,amt=.55)
P((0,-.036,.165),(.105,.070,.034),col='#e2832a',fur=.0,soft=.3)
b.paint((0,.27,-.05),(.3,.12,.45),col='#e9dfcf',soft=.6,amt=.6)
b.paint((0,.42,.33),(.2,.2,.12),fur=1.15,soft=1.0)
A,v,f,n=mesh(b,(-.40,.02,-.72),(.40,1.29,.52),h=.0085/Q**.5,tris=int(24000*Q))
a=attributes(b,A,v,f,n,bones,sig=.026,base='#f4eee2',smooth=9,ao=.22);a['F']=np.where(a['F']<.12,a['F'],lap(f,len(v),a['F'],10))
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
OR='#f08a1c'; DK='#c9610c'
def bill(up,lo,s=1,col=OR,dk=DK):
    # upper: high at the root, dips, then a wide rounded spoon with a nail; the edge curls up into a smile
    up.ell((0,-.010,.135),(.066*s,.050*s,.060),k=.05,bone='head',col=col)
    up.cone((0,-.018,.13),(0,-.046,.30),.044,.022,k=.05,bone='head',col=col)
    up.ell((0,-.048,.245),(.078*s,.021,.115),k=.035,bone='head',col=col,rx=5)
    up.ell((0,-.052,.315),(.074*s,.018,.058),k=.03,bone='head',col=col,rx=-2)
    up.ell((.062*s,-.040,.150),(.030,.018,.050),k=.03,bone='head',m=True,col=col,rx=-14)
    up.ell((0,-.092,.23),(.115*s,.034,.19),k=.010,op=1,rx=1)
    up.ell((.026,.004,.200),(.0070,.0045,.015),k=.007,op=1,m=True,rx=14,rz=30)
    up.ell((0,-.044,.362),(.017,.008,.014),k=.008,bone='head',col=dk)
    up.paint((0,-.02,.10),(.1,.08,.035),col=dk,soft=.7).paint((0,-.05,.36),(.03,.03,.022),col=dk,soft=.4)
    lo.ell((0,-.066,.22),(.066*s,.017,.125),k=.03,bone='jaw',col=dk).ell((0,-.068,.135),(.056*s,.026,.06),k=.04,bone='jaw',col=dk).ell((.056*s,-.052,.145),(.022,.013,.042),k=.02,bone='jaw',m=True,col=dk,rx=-14)
    lo.ell((0,-.030,.24),(.12*s,.029,.19),k=.006,op=1,rx=1); lo.ell((0,-.060,.235),(.048*s,.008,.10),k=.008,op=1)
    lo.paint((0,-.062,.23),(.055*s,.010,.11),col='#b5443a',soft=.3)
up=Clay(H);lo=Clay(H);bill(up,lo)
A2,v2,f2,n2=mesh(up,H+[-.14,-.12,.04],H+[.14,.08,.42],h=.0048,tris=6500); a2=attributes(up,A2,v2,f2,n2,bones,smooth=0,base=OR); g.add('billU',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
A2,v2,f2,n2=mesh(lo,H+[-.13,-.13,.04],H+[.13,.02,.39],h=.0048,tris=4200); a2=attributes(lo,A2,v2,f2,n2,bones,smooth=0,base=DK); g.add('billL',v2,f2,n2,bone='jaw',C=a2['C'],AO=a2['AO'])
tc=Clay(H+[0,-.058,.20]); tc.ell((0,0,0),(.036,.009,.085),k=.02,bone='jaw',col='#e07a78').cone((0,.012,-.07),(0,.012,.07),.005,.003,k=.01,op=1)
A2,v2,f2,n2=mesh(tc,H+[-.06,-.08,.09],H+[.06,-.03,.31],h=.005,tris=900); g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#e07a78'),(len(v2),1)))
l=Clay()
l.cone((.145,.24,-.06),(.150,.165,-.09),.036,.028,k=.03,bone='thighL',col=OR,m=True).ell((.150,.165,-.088),(.032,.032,.032),k=.03,bone='shinL',col=DK,m=True)
l.cone((.150,.165,-.09),(.155,.045,-.045),.027,.026,k=.02,bone='shinL',col=OR,m=True).ell((.155,.040,-.045),(.036,.030,.038),k=.03,bone='footL',col=DK,m=True)
T_=[(-.085,.150),(.0,.185),(.090,.142)]
for x,z in T_: l.cone((.155,.034,-.04),(.155+x,.020,z),.024,.0155,k=.022,bone='footL',col=OR,m=True).cone((.155+x,.020,z),(.155+x*1.12,.012,z*1.10),.013,.005,k=.008,bone='footL',col='#8a4a18',m=True)
l.ell((.156,.018,.060),(.066,.0085,.098),k=.024,bone='footL',col='#f59a34',m=True).ell((.156,.018,.105),(.082,.0075,.040),k=.02,bone='footL',col='#f59a34',m=True)
l.cone((.155,.034,-.06),(.155,.024,-.105),.016,.009,k=.015,bone='footL',col=OR,m=True)
A2,v2,f2,n2=mesh(l,(-.31,-.01,-.15),(.31,.30,.24),h=.0062,tris=11000); a2=attributes(l,A2,v2,f2,n2,bones,smooth=3,sig=.014,csig=.010,base=OR); g.add('legs',v2,f2,n2,W=a2['W'],C=a2['C'],AO=a2['AO'])
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER),neck=[list(p) for p in NK]),open('../out/duck.json','w')); g.save('../out/duck.glb'); print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
