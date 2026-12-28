"""Hedgehog: velvet cream face, fluffy belly, a back full of real quills.
Quill growth is stored in _EXTRA = (direction xyz, length 0..1); src/hedgehog.js plants the needles."""
from sculpt import *
import sys,time
from scipy.spatial import cKDTree
t0=time.time()
H=np.array([0,1.20,.12])
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.28,-.06),parent='root'),dict(name='spine',head=(0,.50,-.10),parent='hips'),dict(name='chest',head=(0,.74,-.08),parent='spine'),
 dict(name='neck',head=(0,.94,-.03),parent='chest'),dict(name='head',head=(0,1.07,.03),parent='neck'),dict(name='jaw',head=H+[0,-.105,.09],parent='head')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='ear'+S,head=H+[s*.265,.135,-.05],parent='head'),dict(name='brow'+S,head=H+[s*.13,.15,.20],parent='head'),
     dict(name='arm'+S,head=(s*.27,.83,.05),parent='chest'),dict(name='fore'+S,head=(s*.46,.67,.17),parent='arm'+S),dict(name='hand'+S,head=(s*.56,.59,.36),parent='fore'+S),
     dict(name='thigh'+S,head=(s*.20,.24,.08),parent='hips'),dict(name='shin'+S,head=(s*.31,.22,.40),parent='thigh'+S),dict(name='foot'+S,head=(s*.345,.14,.58),parent='shin'+S)]
b=Clay(); D=(0,-1,-.1); LIMB='#b58a62'; SKIN='#d99a86'
# body: a round pear, with a mantle on the back that carries the quills
b.ell((0,.40,-.03),(.485,.39,.44),k=.14,bone='hips',flow=D)
b.ell((0,.64,-.05),(.435,.34,.39),k=.18,bone='spine',flow=D)
b.ell((0,.86,-.07),(.33,.27,.30),k=.18,bone='chest',flow=D)
b.ell((0,.44,-.24),(.475,.41,.32),k=.16,bone='hips',flow=D)
b.ell((0,.78,-.22),(.41,.34,.29),k=.16,bone='chest',flow=D)
b.cone((0,.92,-.04),(0,1.10,.04),.27,.25,k=.14,bone='neck',flow=D)
b.ell((0,.17,-.50),(.055,.05,.07),k=.05,bone='hips',flow=(0,-.4,-1))
# arms
b.cone((.27,.82,.05),(.46,.67,.17),.125,.098,k=.09,bone='armL',m=True,flow=(.6,-1,.4),col=LIMB,fur=.8)
b.cone((.46,.67,.17),(.555,.60,.34),.098,.070,k=.06,bone='foreL',m=True,flow=(.2,-.7,.7),col=LIMB,fur=.5)
b.ell((.565,.572,.405),(.074,.050,.080),k=.045,bone='handL',m=True,rx=24,flow=(0,-.3,1),col=SKIN,fur=.0)
for x,z in ((-.058,.462),(-.020,.488),(.020,.488),(.058,.462)):
    b.cone((.565+x*.8,.560,.425),(.565+x*1.25,.535,z),.024,.019,k=.016,bone='handL',m=True,col=SKIN,fur=0)
b.cone((.525,.585,.39),(.483,.590,.425),.022,.018,k=.016,bone='handL',m=True,col=SKIN,fur=0)
# legs
b.cone((.20,.24,.06),(.31,.225,.38),.20,.135,k=.10,bone='thighL',m=True,flow=(.3,-.3,1),col='#c99f74')
b.cone((.31,.22,.40),(.34,.15,.55),.128,.088,k=.06,bone='shinL',m=True,flow=(.1,-.4,1),col=LIMB,fur=.6)
b.ell((.348,.170,.610),(.086,.130,.056),k=.045,bone='footL',m=True,rx=-12,flow=(0,1,.2),col=SKIN,fur=0)
for x,y in ((-.062,.268),(-.022,.292),(.020,.290),(.060,.264)):
    b.ell((.348+x,y,.606),(.026,.040,.030),k=.016,bone='footL',m=True,col=SKIN,fur=0)
# head: wide soft skull, apple cheeks, a long turned-up snout
def q(*a,f='ell',**k): b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q((0,.045,-.06),(.325,.275,.285),k=.12,bone='head',flow=(0,.25,-1))
q((.165,-.075,.035),(.175,.160,.185),k=.09,bone='head',m=True,flow=(.6,-.35,-.7))
q((0,.095,.12),(.17,.10,.10),k=.09,bone='head',flow=(0,.6,-.6))
q((0,-.035,.15),(0,-.050,.385),.142,.066,f='cone',k=.11,bone='head',flow=(0,.4,-1),fur=.2)
q((.040,-.092,.29),(.066,.044,.085),k=.045,bone='head',m=True,flow=(.5,-.1,-1),fur=.15)
q((.115,.155,.215),(.052,.0105,.020),k=.010,bone='browL',m=True,rz=-8,ry=24,col='#6d4427',flow=(1,.25,-.3),fur=.40)
q((.300,.165,-.045),(.098,.112,.046),k=.035,bone='earL',m=True,rz=-34,ry=22,flow=(.4,1,0),fur=.22,col='#a87a58')
q((.312,.170,.002),(.070,.082,.040),k=.022,m=True,op=1,rz=-34,ry=22)
E=np.array([.135,.035,.212]);ER=.070
q(E+[0,0,.012],(.074,.072,.070),k=.03,m=True,op=1)
q((0,-.128,.265),(.100,.0075,.115),k=.014,op=1,rx=3)
q((0,-.140,.06),(0,-.146,.262),.105,.050,f='cone',k=.03,bone='jaw',flow=(0,-.3,-1),fur=.3)
q((0,-.122,.235),(.060,.013,.070),k=.010,op=1,rx=3)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
CR='#f0d8b0'
P((0,-.06,.33),(.15,.12,.22),col='#f4e0bd',fur=.18,soft=.4)
P((0,.075,.24),(.052,.13,.16),col='#a9774c',fur=.18,soft=.7)
P((0,-.030,.40),(.050,.045,.10),col='#8a5a3a',fur=.12,soft=.6)
P((.215,-.075,.165),(.085,.065,.09),col='#f0a088',fur=.30,soft=.8,m=True,amt=.75)
P((0,-.135,.2),(.066,.028,.10),col='#5a1f24',fur=0,soft=.15)
P((.122,-.098,.222),(.046,.0062,.055),col='#5a3222',fur=0,soft=.5,m=True,rz=42,ry=-25)
P(E+[0,0,.03],(.092,.086,.10),col='#7d5234',fur=.08,soft=.3,m=True)
P((.310,.170,.0),(.068,.078,.045),col='#d98f80',fur=.10,soft=.25,m=True)
b.paint((0,.55,.40),(.27,.38,.25),col='#f3dfbd',fur=1,soft=.6,amt=.8)
b.paint((.348,.150,.672),(.056,.072,.040),col='#e8b0a0',fur=0,soft=.2,m=True,nrm=(0,0,1))
A,v,f,n=mesh(b,(-.80,-.05,-.72),(.80,1.65,.80),h=.0092,tris=int(sys.argv[1]) if len(sys.argv)>1 else 40000)
a=attributes(b,A,v,f,n,bones,sig=.026,csig=.016,base='#e6c698')
# ---- quill field: everything behind the hairline --------------------------
nm=[x['name'] for x in bones];W=a['W'];wi=lambda *k:sum(W[:,nm.index(x)] for x in k)
hd=wi('head','jaw','browL','browR');limb=wi(*[p+S for S in 'LR' for p in('arm','fore','hand','thigh','shin','foot')]);ear=wi('earL','earR')
r=v-H; az=np.abs(np.arctan2(r[:,0],r[:,2]))              # 0 = straight ahead
crown=np.clip((r[:,1]-.172+np.clip(.02-r[:,2],0,1)*1.35+.018*np.sin(az*13))/.05,0,1)   # widow's peak over the brow
azb=np.arctan2(np.abs(v[:,0]),v[:,2]+.10)
back=np.clip((azb-1.62+.06*np.sin(v[:,1]*31))/.16,0,1)
S_=lambda x:x*x*(3-2*x)
qm=S_(crown)*hd+S_(back)*(1-hd);qm*=np.clip(1-limb*2.0,0,1)*np.clip(1-ear*2.4,0,1)*np.clip((v[:,1]-.10)/.10,0,1);qm=lap(f,len(v),qm[:,None],2)[:,0]
fl=np.where((hd>.5)[:,None],np.array([0,.35,-1.]),np.array([0,-.75,-.75]));fl=lap(f,len(v),fl,14)
side=np.sign(v[:,0:1])*np.array([[.35,0,0]]);qd=n*.85+fl*.62+side*np.clip(1-np.abs(n[:,2:3]),0,1);qd/=np.linalg.norm(qd,axis=1,keepdims=True)
a['F']=a['F']*(1-np.clip(qm*1.6,0,1))+.30*np.clip(qm*1.6,0,1);dk=srgb('#4a3020');a['C']+=(dk-a['C'])*np.clip(qm*1.5,0,1)[:,None]
edge=np.clip(qm*(1-qm)*4,0,1)*(1-np.clip(limb*2,0,1));a['F']=np.maximum(a['F'],edge*.75)
g=Glb();g.skeleton(bones);g.add('body',v,f,n,extra=np.c_[qd,qm],**a)
nc=Clay(H+[0,-.030,.437]);nc.ell((0,0,0),(.060,.051,.047),k=.02,bone='head',col='#1c1416');nc.ell((.026,-.012,.036),(.012,.010,.018),k=.012,op=1,m=True,rz=25);nc.ell((0,-.044,.030),(.004,.03,.02),k=.010,op=1)
A2,v2,f2,n2=mesh(nc,H+[-.09,-.12,.36],H+[.09,.05,.52],h=.0035,tris=3000);a2=attributes(nc,A2,v2,f2,n2,bones,smooth=0);g.add('nose',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
tc=Clay(H+[0,-.139,.17]);tc.ell((0,0,0),(.045,.013,.090),k=.02,bone='jaw').cone((0,.022,-.07),(0,.022,.07),.007,.003,k=.015,op=1)
A2,v2,f2,n2=mesh(tc,H+[-.08,-.18,.05],H+[.08,-.10,.30],h=.005,tris=1000);g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#d0707a'),(len(v2),1)))
CV=[];CF=[];CN=[];o=0
def addc(p,d,u,L,r_):
    global o
    P_,F_,N_=claw(p,d,u,L,r_);CV.append(P_);CF.append(F_+o);CN.append(N_);o+=len(P_)
for s in (1,-1):
    for x,z in ((-.058,.462),(-.020,.488),(.020,.488),(.058,.462)): addc((s*(.565+x*1.25),.538,z+.010),(0,-.3,1),(0,1,.3),.034,.0095)
    for x,y in ((-.062,.268),(-.022,.292),(.020,.290),(.060,.264)): addc((s*(.348+x),y+.030,.612),(0,.7,.7),(0,.7,-.7),.034,.0095)
CVa=np.concatenate(CV);k=len(CV[0]);_,ii=cKDTree(v).query(CVa);Wc=np.repeat(np.stack([W[ii[c*k:c*k+10]].mean(0) for c in range(len(CV))]),k,0)
g.add('claws',CVa,np.concatenate(CF),np.concatenate(CN),W=Wc)
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER),brow=(H+[.12,.15,.21]).tolist(),head=H.tolist()),open('../out/hedgehog.json','w'));g.save('../out/hedgehog.glb')
print(len(v),len(f),len(g.b)//1024,'KB','quill area',qm.mean().round(3),round(time.time()-t0,1),'s')
