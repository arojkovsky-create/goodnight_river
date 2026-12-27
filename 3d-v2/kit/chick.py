"""Little ones: duckling and storkling share one round body. usage: chick.py duckling|storkling"""
from sculpt import *
from birdkit import neck
import sys
K=sys.argv[1]; S=K=='storkling'
H=np.array([0,.475,.115]); NK=[(0,.27,.075),(0,.33,.095)]
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.17,-.05),parent='root'),dict(name='spine',head=(0,.18,-.02),parent='hips'),dict(name='chest',head=(0,.21,.02),parent='spine'),dict(name='tail',head=(0,.20,-.17),parent='hips'),
 dict(name='n1',head=NK[0],parent='chest'),dict(name='n2',head=NK[1],parent='chest'),dict(name='head',head=(0,.40,.10),parent='chest'),dict(name='jaw',head=H+[0,-.035,.085],parent='head')]
for s,Z in ((1,'L'),(-1,'R')): bones+=[dict(name='wing'+Z,head=(s*.125,.255,.03),parent='chest'),dict(name='thigh'+Z,head=(s*.065,.13,-.02),parent='hips'),dict(name='shin'+Z,head=(s*.07,.075,-.045),parent='thigh'+Z),dict(name='foot'+Z,head=(s*.075,.022,-.015),parent='shin'+Z)]
b=Clay()
b.ell((0,.180,-.035),(.150,.125,.180),k=.07,bone='spine',rx=-10,flow=(0,-.2,-1)).ell((0,.205,.055),(.128,.118,.105),k=.07,bone='chest',flow=(0,-.8,-.5))
b.cone((0,.205,-.17),(0,.245,-.245),.060,.018,k=.05,bone='tail',flow=(0,.4,-1))
neck(b,[(0,.24,.06)]+NK+[H+[0,-.02,-.01]],[.112,.100,.092,.095],[('chest',0),('n1',.2),('n2',.55)],n=9,k=.03)
b.ell((.138,.205,-.015),(.030,.060,.095),k=.02,bone='wingL',m=True,rx=14,flow=(.1,-.35,-1),fur=.9)
b.ell((.065,.115,-.02),(.040,.05,.05),k=.04,bone='thighL',m=True)
q=lambda f,*a,**k:b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q('ell',(0,.020,-.012),(.122,.118,.124),k=.05,bone='head',flow=(0,.1,-1),fur=.75); q('ell',(.055,-.030,.016),(.070,.066,.078),k=.05,bone='head',m=True,flow=(.4,-.4,-1),fur=.7)
E=np.array([.083,.022,.062]);ER=.0385
q('ell',E+[.012,0,.006],(.037,.040,.039),k=.02,m=True,op=1)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
base='#eee9df' if S else '#f6c945'
P(E+[.004,0,.008],(.044,.046,.046),col='#8d8480' if S else '#d99a2c',fur=.08,soft=.3,m=True)
P((.078,-.045,.062),(.04,.028,.04),col='#f0b9a4' if S else '#f59a3c',fur=.45,soft=.8,m=True,amt=.55)
if not S: P((0,.10,-.04),(.075,.06,.10),col='#c98a26',soft=.9,amt=.6)
b.paint((0,.12,0),(.16,.07,.2),col='#dcd3c6' if S else '#fbe08a',soft=.7,amt=.7)
A,v,f,n=mesh(b,(-.22,.02,-.29),(.22,.66,.30),h=.0052,tris=12000);a=attributes(b,A,v,f,n,bones,sig=.014,base=base,smooth=7,ao=.10,csig=.01);a['F']=np.where(a['F']<.12,a['F'],lap(f,len(v),a['F'],10))
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
up=Clay(H);lo=Clay(H)
if S:
    c1,c2='#4a4046','#3b3238'
    up.cone((0,-.004,.09),(0,-.026,.245),.030,.007,k=.02,bone='head',col=c1).ell((0,-.044,.17),(.06,.026,.17),k=.004,op=1,rx=6); lo.cone((0,-.026,.085),(0,-.036,.232),.022,.0055,k=.02,bone='jaw',col=c2).ell((0,.004,.17),(.06,.026,.17),k=.004,op=1,rx=6)
else:
    c1,c2='#ee8420','#d06a14'
    up.ell((0,-.006,.105),(.036,.026,.035),k=.03,bone='head',col=c1).cone((0,-.010,.10),(0,-.026,.185),.022,.011,k=.025,bone='head',col=c1).ell((0,-.028,.160),(.043,.0105,.052),k=.02,bone='head',col=c1,rx=3).ell((0,-.052,.15),(.07,.019,.12),k=.006,op=1).ell((.013,.001,.142),(.004,.003,.008),k=.004,op=1,m=True)
    lo.ell((0,-.040,.135),(.038,.010,.064),k=.02,bone='jaw',col=c2).ell((0,-.018,.15),(.07,.018,.12),k=.004,op=1)
for nm,c,bn in(('billU',up,'head'),('billL',lo,'jaw')):
    A2,v2,f2,n2=mesh(c,H+[-.08,-.08,.03],H+[.08,.05,.27],h=.0032,tris=2600);a2=attributes(c,A2,v2,f2,n2,bones,smooth=0,base=c1);g.add(nm,v2,f2,n2,bone=bn,C=a2['C'],AO=a2['AO'])
l=Clay();OR='#c98a72' if S else '#ee8a24'
l.cone((.065,.11,-.03),(.07,.075,-.045),.016,.013,k=.012,bone='thighL',col=OR,m=True).cone((.07,.075,-.045),(.075,.022,-.015),.013,.0125,k=.01,bone='shinL',col=OR,m=True)
for x,z in((-.040,.068),(0,.085),(.042,.064)): l.cone((.075,.016,-.012),(.075+x,.009,z),.0125,.0075,k=.010,bone='footL',col=OR,m=True)
if not S: l.ell((.076,.009,.028),(.033,.0045,.046),k=.012,bone='footL',col=OR,m=True)
A2,v2,f2,n2=mesh(l,(-.15,-.01,-.09),(.15,.14,.11),h=.0036,tris=5000);a2=attributes(l,A2,v2,f2,n2,bones,smooth=2,sig=.008,csig=.008,base=OR);g.add('legs',v2,f2,n2,W=a2['W'],C=a2['C'],AO=a2['AO'])
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER)),open(f'../out/{K}.json','w'));g.save(f'../out/{K}.glb');print(K,len(v),len(g.b)//1024,'KB')
