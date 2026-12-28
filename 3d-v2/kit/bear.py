from sculpt import *
import sys,time
t0=time.time()
H=np.array([0,1.70,.10])   # head centre
bones=[dict(name='root',head=(0,0,0)),
 dict(name='hips',head=(0,.38,-.08),parent='root'),dict(name='spine',head=(0,.72,-.10),parent='hips'),dict(name='chest',head=(0,1.05,-.08),parent='spine'),
 dict(name='neck',head=(0,1.38,-.02),parent='chest'),dict(name='head',head=(0,1.58,.02),parent='neck'),
 dict(name='jaw',head=H+[0,-.10,.06],parent='head')]
for s,S in ((1,'L'),(-1,'R')):
    bones+= [dict(name='ear'+S,head=H+[s*.235,.20,-.12],parent='head'),
     dict(name='brow'+S,head=H+[s*.11,.14,.16],parent='head'),
     dict(name='arm'+S,head=(s*.34,1.17,.0),parent='chest'),dict(name='fore'+S,head=(s*.64,.92,.12),parent='arm'+S),dict(name='hand'+S,head=(s*.80,.80,.42),parent='fore'+S),
     dict(name='thigh'+S,head=(s*.27,.32,.08),parent='hips'),dict(name='shin'+S,head=(s*.42,.31,.55),parent='thigh'+S),dict(name='foot'+S,head=(s*.46,.18,.84),parent='shin'+S)]
b=Clay()
D=(0,-1,-.15)
# torso: pear with a soft belly and a shoulder hump
b.ell((0,.50,-.03),(.50,.47,.47),k=.15,bone='hips',flow=(0,-1,-.1))
b.ell((0,.78,-.02),(.455,.40,.43),k=.2,bone='spine',flow=D)
b.ell((0,1.12,-.06),(.40,.36,.35),k=.2,bone='chest',flow=D)
b.ell((0,1.28,-.17),(.30,.22,.21),k=.15,bone='chest',flow=D)
b.cone((0,1.28,-.05),(0,1.60,.04),.30,.27,k=.16,bone='neck',flow=(0,-1,0))
b.ell((0,.30,-.47),(.09,.09,.09),k=.06,bone='hips',flow=(0,-.6,-1))
# arms
b.ell((.33,1.17,-.02),(.20,.22,.20),k=.14,bone='armL',m=True,flow=(.4,-1,.2))
b.cone((.36,1.13,.0),(.64,.92,.12),.185,.155,k=.10,bone='armL',m=True,flow=(.6,-1,.5))
b.cone((.64,.92,.12),(.80,.82,.40),.160,.120,k=.08,bone='foreL',m=True,flow=(.1,-.7,.7))
b.ell((.805,.765,.50),(.118,.088,.135),k=.07,bone='handL',m=True,rx=28,flow=(0,-.5,1))
for i,x in enumerate((-.078,-.027,.027,.078)):
    b.ell((.805+x,.710-abs(x)*.12,.608-abs(x)*.25),(.036,.036,.052),k=.028,bone='handL',m=True,rx=28,flow=(0,-.5,1),fur=.5)
# legs
b.cone((.27,.33,.06),(.42,.315,.52),.265,.185,k=.13,bone='thighL',m=True,flow=(.3,-.35,1))
b.cone((.42,.31,.55),(.46,.20,.82),.180,.130,k=.09,bone='shinL',m=True,flow=(.1,-.4,1))
b.ell((.47,.235,.92),(.135,.205,.085),k=.07,bone='footL',m=True,rx=-12,flow=(0,1,.2))
for x,y in ((-.092,.395),(-.034,.425),(.030,.42),(.088,.385)):
    b.ell((.47+x,y,.915),(.040,.050,.045),k=.025,bone='footL',m=True,flow=(0,1,.3),fur=.5)
# head
h=Clay(H); q=lambda *a,**k:b.p.extend(Clay(H).__getattribute__(k.pop('f'))(*a,**k).p)
q((0,.035,-.05),(.325,.262,.30),f='ell',k=.12,bone='head',flow=(0,.25,-1))
q((.17,-.085,.0),(.185,.175,.215),f='ell',k=.09,bone='head',m=True,flow=(.5,-.45,-.8))
q((.105,.105,.165),(.105,.048,.07),f='ell',k=.07,bone='head',m=True,rz=-6,flow=(.5,.5,-.4))
q((0,-.01,.13),(0,-.062,.355),.125,.082,f='cone',k=.10,bone='head',flow=(0,.5,-1),fur=.25)
q((.052,-.098,.27),(.088,.064,.125),f='ell',k=.05,bone='head',m=True,flow=(.5,-.1,-1),fur=.15)
# brows (dark tufts that ride on their own bones)
q((.108,.158,.225),(.066,.0135,.026),f='ell',k=.012,bone='browL',m=True,rz=-9,ry=22,col='#4a2713',flow=(1,.25,-.3),fur=.42)
# ears
q((.262,.225,-.12),(.112,.118,.055),f='ell',k=.045,bone='earL',m=True,rz=-28,ry=18,flow=(.4,1,0),fur=.7)
q((.272,.232,-.055),(.074,.080,.050),f='ell',k=.03,m=True,op=1,rz=-28,ry=18)
# eye sockets
E=np.array([.108,.045,.188]); ER=.069
q(E+[0,0,.012],(.075,.071,.071),f='ell',k=.03,m=True,op=1)
# mouth: carve the gap, then add the jaw below it
q((0,-.158,.272),(.112,.009,.118),f='ell',k=.016,op=1,rx=4)
q((0,-.172,.02),(0,-.188,.250),.128,.070,f='cone',k=.03,bone='jaw',flow=(0,-.3,-1),fur=.3)
q((0,-.152,.245),(.074,.017,.080),f='ell',k=.010,op=1,rx=4)
def P(c,r,**k): 
    c=np.array(c,float)+H; b.paint(c,r,**k)
TAN='#c9945f'; DK='#5a3019'
P((0,-.10,.36),(.175,.165,.25),col=TAN,fur=.22,soft=.35)
P((0,-.19,.27),(.10,.05,.10),col='#d8ab78',fur=.2,soft=.4)
P((.0,.05,.25),(.045,.10,.12),col='#b07a48',fur=.2,soft=.6)
P((0,-.17,.2),(.085,.035,.12),col='#4a181c',fur=0,soft=.15)
P((.140,-.128,.205),(.040,.0065,.060),col='#3a1a12',fur=0,soft=.5,m=True,rz=40,ry=-25)
P(E+[0,.0,.03],(.095,.085,.10),col='#6b3a1f',fur=.10,soft=.3,m=True)
P((.268,.235,-.06),(.072,.078,.045),col='#a8765a',fur=.18,soft=.25,m=True)
b.paint((0,.75,.45),(.30,.42,.25),col='#a5673a',fur=.9,soft=.6,amt=.55)
b.paint((.47,.215,1.01),(.085,.115,.06),col='#3a2a2a',fur=0,soft=.12,m=True,nrm=(0,0,1))
for x,y in ((-.092,.40),(-.034,.43),(.030,.425),(.088,.39)): b.paint((.47+x,y,.97),(.030,.034,.035),col='#3a2a2a',fur=0,soft=.15,m=True,nrm=(0,.1,1))
b.paint((.805,.70,.50),(.075,.035,.085),col='#3a2a2a',fur=0,soft=.15,m=True,nrm=(0,-1,-.4))
A,v,f,n=mesh(b,(-1.08,-.05,-.75),(1.08,2.2,1.2),h=.0115,tris=int(sys.argv[1]) if len(sys.argv)>1 else 36000)
from scipy.spatial import cKDTree
a=attributes(b,A,v,f,n,bones,sig=.03,base='#96592b')
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
# nose
nc=Clay(H+[0,-.052,.415]); 
nc.ell((0,.012,0),(.082,.050,.052),k=.03,bone='head',col='#241a1c').ell((0,-.022,-.004),(.048,.040,.045),k=.04,bone='head',col='#241a1c')
nc.ell((.036,-.012,.046),(.017,.014,.022),k=.012,op=1,m=True,rz=25); nc.ell((0,-.05,.045),(.005,.04,.02),k=.012,op=1)
A2,v2,f2,n2=mesh(nc,H+[-.12,-.17,.32],H+[.12,.04,.52],h=.004,tris=3500); a2=attributes(nc,A2,v2,f2,n2,bones,smooth=0)
g.add('nose',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
# tongue
tc=Clay(H+[0,-.172,.17]); tc.ell((0,0,0),(.062,.018,.12),k=.02,bone='jaw',col='#c4606a').cone((0,.03,-.10),(0,.03,.09),.010,.004,k=.02,op=1)
A2,v2,f2,n2=mesh(tc,H+[-.1,-.23,.0],H+[.1,-.12,.33],h=.006,tris=1200); g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#c4606a'),(len(v2),1)))
# claws
CV=[];CF=[];CN=[];CW=[];o=0
def addc(p,d,u,L,r,bone):
    global o
    P_,F_,N_=claw(p,d,u,L,r); CV.append(P_);CF.append(F_+o);CN.append(N_);w=np.zeros((len(P_),len(bones)));w[:,[x['name'] for x in bones].index(bone)]=1;CW.append(w);o+=len(P_)
for s,S in ((1,'L'),(-1,'R')):
    for x in (-.078,-.027,.027,.078): addc((s*(.805+x),.708-abs(x)*.12,.645-abs(x)*.25),(0,-.35,1),(0,1,.35),.070,.0150,'hand'+S)
    for x,y in ((-.092,.395),(-.034,.425),(.030,.42),(.088,.385)): addc((s*(.47+x),y+.030,.935),(0,.6,.8),(0,.8,-.6),.062,.0150,'foot'+S)
CVa=np.concatenate(CV); dd,ii=cKDTree(v).query(CVa[:,:],k=1); roots=np.repeat(np.arange(len(CV)),[len(x) for x in CV])
Wc=np.zeros((len(CVa),len(bones)))
for c in range(len(CV)):
    m=roots==c; Wc[m]=a['W'][ii[m][:10]].mean(0)
g.add('claws',np.concatenate(CV),np.concatenate(CF),np.concatenate(CN),W=Wc)
meta=dict(eye=dict(c=(H+E).tolist(),r=ER),brow=(H+[.115,.150,.215]).tolist())
json.dump(meta,open('../out/bear.json','w')); g.save('../out/bear.glb')
print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
