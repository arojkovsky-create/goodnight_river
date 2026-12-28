"""Beaver: broad cheeks, big front teeth, webbed feet, scaly paddle tail, patchwork waistcoat (separate skinned shell)."""
from sculpt import *
from skimage.measure import marching_cubes
from scipy.spatial import cKDTree
import sys,time
t0=time.time()
H=np.array([0,1.50,.12])
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.34,-.06),parent='root'),dict(name='spine',head=(0,.64,-.09),parent='hips'),dict(name='chest',head=(0,.94,-.07),parent='spine'),
 dict(name='neck',head=(0,1.20,-.02),parent='chest'),dict(name='head',head=(0,1.36,.03),parent='neck'),dict(name='jaw',head=H+[0,-.13,.07],parent='head'),
 dict(name='tail',head=(0,.14,-.42),parent='hips'),dict(name='tail2',head=(0,.115,-.74),parent='tail'),dict(name='tail3',head=(0,.10,-1.04),parent='tail2')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='ear'+S,head=H+[s*.255,.205,-.10],parent='head'),dict(name='brow'+S,head=H+[s*.125,.165,.19],parent='head'),
     dict(name='arm'+S,head=(s*.33,1.05,.02),parent='chest'),dict(name='fore'+S,head=(s*.57,.83,.14),parent='arm'+S),dict(name='hand'+S,head=(s*.68,.72,.38),parent='fore'+S),
     dict(name='thigh'+S,head=(s*.27,.28,.08),parent='hips'),dict(name='shin'+S,head=(s*.41,.26,.46),parent='thigh'+S),dict(name='foot'+S,head=(s*.45,.16,.68),parent='shin'+S)]
D=(0,-1,-.12);SK='#3b2a26'
torso=Clay()
torso.ell((0,.44,-.03),(.53,.43,.49),k=.15,bone='hips',flow=D)
torso.ell((0,.72,-.03),(.475,.38,.44),k=.2,bone='spine',flow=D)
torso.ell((0,1.00,-.05),(.40,.33,.36),k=.2,bone='chest',flow=D)
b=Clay();b.p=list(torso.p)
b.cone((0,1.14,-.04),(0,1.40,.04),.32,.30,k=.16,bone='neck',flow=(0,-1,0))
b.cone((0,.17,-.36),(0,.13,-.56),.17,.10,k=.12,bone='tail',flow=(0,-.1,-1))
b.cone((.33,1.03,.02),(.57,.83,.14),.165,.130,k=.11,bone='armL',m=True,flow=(.6,-1,.4))
b.cone((.57,.83,.14),(.675,.735,.36),.132,.088,k=.07,bone='foreL',m=True,flow=(.1,-.7,.7))
b.ell((.685,.700,.425),(.092,.062,.095),k=.055,bone='handL',m=True,rx=26,flow=(0,-.4,1),col=SK,fur=.10)
for x,z in ((-.070,.500),(-.024,.530),(.024,.530),(.070,.500)):
    b.cone((.685+x*.8,.685,.455),(.685+x*1.25,.655,z),.031,.024,k=.020,bone='handL',m=True,col=SK,fur=0)
b.cone((.635,.715,.41),(.585,.722,.455),.029,.022,k=.020,bone='handL',m=True,col=SK,fur=0)
b.cone((.27,.30,.05),(.41,.265,.43),.255,.165,k=.12,bone='thighL',m=True,flow=(.3,-.3,1))
b.cone((.41,.26,.46),(.445,.17,.64),.155,.098,k=.07,bone='shinL',m=True,flow=(.1,-.4,1))
# hind feet: long toes with webs between them, soles towards the child
b.ell((.455,.180,.715),(.095,.115,.052),k=.05,bone='footL',m=True,rx=-12,col=SK,fur=0)
T=[(-.125,.385),(-.066,.430),(0,.448),(.066,.430),(.125,.385)]
for x,y in T: b.cone((.455+x*.45,.21,.712),(.455+x,y,.682),.036,.027,k=.022,bone='footL',m=True,col=SK,fur=0)
for (x0,y0),(x1,y1) in zip(T,T[1:]):
    b.ell((.455+(x0+x1)*.42,.30+(y0+y1-.8)*.2,.700),(.032,.085,.010),k=.022,bone='footL',m=True,rx=-9,rz=-(x0+x1)*150,col='#5a3f38',fur=0)
def q(*a,f='ell',**k): b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q((0,.050,-.05),(.320,.270,.300),k=.12,bone='head',flow=(0,.25,-1))
q((.185,-.085,.02),(.195,.180,.215),k=.09,bone='head',m=True,flow=(.6,-.45,-.7))
q((0,.115,.13),(.17,.09,.10),k=.09,bone='head',flow=(0,.6,-.6))
q((0,-.030,.17),(0,-.040,.285),.150,.112,f='cone',k=.10,bone='head',flow=(0,.5,-1),fur=.25)
q((.074,-.082,.275),(.098,.072,.105),k=.05,bone='head',m=True,flow=(.6,-.2,-1),fur=.22)
q((.118,.172,.212),(.050,.0115,.022),k=.012,bone='browL',m=True,rz=-13,ry=24,col='#4a2a16',flow=(1,.25,-.3),fur=.45)
q((.270,.225,-.10),(.082,.090,.044),k=.040,bone='earL',m=True,rz=-32,ry=20,flow=(.4,1,0),fur=.45,col='#6a3818')
q((.280,.230,-.058),(.054,.060,.038),k=.022,m=True,op=1,rz=-32,ry=20)
E=np.array([.135,.060,.205]);ER=.066
q(E+[0,0,.012],(.070,.068,.067),k=.03,m=True,op=1)
q((0,-.158,.235),(.118,.010,.130),k=.016,op=1,rx=2)
q((0,-.176,.03),(0,-.190,.215),.140,.080,f='cone',k=.03,bone='jaw',flow=(0,-.3,-1),fur=.35)
q((0,-.152,.225),(.080,.022,.078),k=.010,op=1,rx=2)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
P((0,-.075,.32),(.17,.095,.18),col='#d3a673',fur=.24,soft=.35)
P((0,-.21,.20),(.11,.05,.10),col='#c99a66',fur=.28,soft=.5)
P((.215,-.08,.13),(.10,.09,.11),col='#b06a38',fur=.7,soft=.8,m=True,amt=.8)
P((0,-.165,.17),(.085,.036,.12),col='#4a181c',fur=0,soft=.15)
P((.145,-.128,.200),(.050,.0070,.065),col='#3a1a12',fur=0,soft=.5,m=True,rz=42,ry=-25)
P(E+[0,0,.03],(.090,.083,.10),col='#5a2f18',fur=.10,soft=.3,m=True)
P((.278,.232,-.06),(.054,.060,.04),col='#a8705a',fur=.15,soft=.25,m=True)
b.paint((0,.52,.46),(.30,.42,.26),col='#b87b48',fur=1,soft=.6,amt=.7)
b.paint((.455,.17,.775),(.062,.075,.035),col='#5c4640',fur=0,soft=.2,m=True,nrm=(0,0,1))
A,v,f,n=mesh(b,(-.95,-.05,-.78),(.95,2.02,.86),h=.0105,tris=int(sys.argv[1]) if len(sys.argv)>1 else 40000)
a=attributes(b,A,v,f,n,bones,sig=.028,csig=.012,base='#8c5228')
nm=[x['name'] for x in bones]
# ---- waistcoat: a shell round the torso ------------------------------------
TA=torso.arrays();lo=np.array([-.62,.30,-.60]);h=.0095;N=np.ceil((np.array([.62,1.36,.56])-lo)/h).astype(int)+1
d=grid(TA,lo,h,*N).astype(float);X,Y,Z=[lo[i]+h*np.arange(N[i]) for i in range(3)];X,Y,Z=np.meshgrid(X,Y,Z,indexing='ij')
az=np.arctan2(np.abs(X),Z+.02)
fold=.010*np.sin(az*9+Y*5)*np.clip((.75-Y)*3,0,1)
smax=lambda a,b,k:np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k)
sh=smax(d-(.052+fold),.018-(d-fold),.012)
sh=smax(sh,(.44+.035*np.cos(az*2)+.012*np.sin(az*5))-Y,.016)                       # hem
sh=smax(sh,Y-1.255+.10*np.clip(1.2-az,0,1),.016)                                    # neck
gap=.095+.20*np.clip(Y-.86,0,1)**1.0+.13*np.clip(.62-Y,0,1)                         # open front, V-neck
sh=smax(sh,(gap-np.abs(X))*(Z>-.05)-(Z<=-.05)*1.,.014)
r2=np.sqrt(((np.abs(X)-.46)/.9)**2+(Y-.985)**2+((Z-.045)*1.0)**2);arm=.185-r2;sh=smax(sh,np.where(np.abs(X)>.2,arm,-1.),.014)
V,Fv,_,_=marching_cubes(sh,0,spacing=(h,)*3);V=V+lo;Fv=Fv[:,::-1]
import fast_simplification as fsm
V,Fv=fsm.simplify(V.astype(np.float32),Fv.astype(np.int32),1-26000/len(Fv),agg=3);V=V.astype(float)
Vn=np.zeros_like(V);fn=np.cross(V[Fv[:,1]]-V[Fv[:,0]],V[Fv[:,2]]-V[Fv[:,0]])
for i in range(3): np.add.at(Vn,Fv[:,i],fn)
Vn/=np.linalg.norm(Vn,axis=1,keepdims=True)+1e-9
gt,_=grad(TA,V);dv=evalp(TA,V)
out=dv>.036
if (Vn*gt)[out].sum()<0: Fv=Fv[:,::-1];Vn=-Vn
Vn=lap(Fv,len(V),Vn,1);Vn/=np.linalg.norm(Vn,axis=1,keepdims=True)+1e-9
# torso weights, evaluated straight from the clay so that the coat moves with the belly under it
DD=primd(TA,V);w=np.exp(-(DD-DD.min(1,keepdims=True))/.06);WV=np.zeros((len(V),len(bones)))
for i,p in enumerate(torso.p): WV[:,nm.index(p['bone'])]+=w[:,i]
WV/=WV.sum(1,keepdims=True)
for s,S in ((1,'L'),(-1,'R')):
    k=.30*np.clip(1-np.linalg.norm(V-[s*.40,1.08,.0],axis=1)/.26,0,1);WV*=(1-k)[:,None];WV[:,nm.index('arm'+S)]+=k
# the skin under the coat takes the same weights and loses its fur, so nothing pokes through
dc,ic=cKDTree(V[~out]).query(v);cov=np.clip(1-(dc-.020)/.030,0,1);tb=sum(a['W'][:,nm.index(k)] for k in('hips','spine','chest','neck'));cov*=np.clip(tb*2-.6,0,1)
a['F']*=(1-cov);a['W']=a['W']*(1-cov[:,None])+WV[~out][ic]*cov[:,None];v=v-n*(cov*.012)[:,None]
th=np.arctan2(V[:,0],-(V[:,2]+.02));uv=np.c_[th*.46,V[:,1]]   # metres along the cloth, seam falls in the open front
occ=np.clip(1-np.clip(.03-dv,0,1)*22,.35,1)
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
g.add('vest',V,Fv,Vn,W=WV,C=np.ones((len(V),3)),AO=occ,uv=uv,extra=np.c_[dv,az[0,0,0]*0+np.arctan2(np.abs(V[:,0]),V[:,2]+.02),V[:,1]*0,V[:,1]*0])
# buttons
BV=[];BF=[];BN=[];o=0;BW=[]
for y in (.60,.76,.90):
    x=.095+.20*max(y-.86,0)+.13*max(.62-y,0)+.050;zz=np.linspace(.1,.7,900);dz=evalp(TA,np.c_[zz*0+x,zz*0+y,zz]);z=zz[np.argmin(np.abs(dz-.054))]
    p=np.array([x,y,z]);nn,_=grad(TA,p[None]);nn=nn[0];u=np.cross([0,1,0],nn);u/=np.linalg.norm(u);w_=np.cross(nn,u)
    prof=[(0,.006),(.017,.006),(.019,.012),(.025,.014),(.030,.010),(.031,0),(.028,-.008)];sg=28;P_=[]
    for r_,z_ in prof:
        for k in range(sg):
            t=2*math.pi*k/sg;P_.append(p+(u*math.cos(t)+w_*math.sin(t))*r_+nn*z_)
    P_=np.array(P_);F_=[]
    for j in range(len(prof)-1):
        for k in range(sg): A_=j*sg+k;B_=j*sg+(k+1)%sg;F_+=[(A_,A_+sg,B_),(B_,A_+sg,B_+sg)]
    F_=np.array(F_);N_=np.zeros_like(P_);fn=np.cross(P_[F_[:,1]]-P_[F_[:,0]],P_[F_[:,2]]-P_[F_[:,0]])
    for i in range(3): np.add.at(N_,F_[:,i],fn)
    N_[:sg]=0;N_/=np.linalg.norm(N_,axis=1,keepdims=True)+1e-9
    if (N_[sg*3:sg*4]@nn).sum()<0: N_=-N_;F_=F_[:,::-1]
    N_[:sg]=nn;BV.append(P_);BF.append(F_+o);BN.append(N_);o+=len(P_);BW.append(np.repeat(WV[np.argmin(np.linalg.norm(V-p,axis=1))][None],len(P_),0))
g.add('buttons',np.concatenate(BV),np.concatenate(BF),np.concatenate(BN),W=np.concatenate(BW))
# ---- paddle tail -----------------------------------------------------------
tl=Clay();tl.cone((0,.13,-.50),(0,.11,-.74),.085,.075,k=.06,bone='tail').ell((0,.100,-1.02),(.235,.036,.36),k=.10,bone='tail2',rx=1.5)
At,vt,ft,nt=mesh(tl,(-.32,0,-1.48),(.32,.30,-.36),h=.0085,tris=11000)
sm=lambda e0,e1,x:(lambda t:t*t*(3-2*t))(np.clip((x-e0)/(e1-e0),0,1))
z=-vt[:,2];Wt=np.zeros((len(vt),len(bones)));k1=sm(.62,.86,z);k2=sm(.92,1.16,z);Wt[:,nm.index('tail')]=1-k1;Wt[:,nm.index('tail2')]=k1*(1-k2);Wt[:,nm.index('tail3')]=k1*k2
at=attributes(tl,At,vt,ft,nt,bones,smooth=0);g.add('paddle',vt,ft,nt,W=Wt,C=np.ones((len(vt),3)),AO=at['AO'],uv=np.c_[vt[:,0],vt[:,2]])
# ---- nose, tongue, teeth, claws -------------------------------------------
nc=Clay(H+[0,.022,.372]);nc.ell((0,.006,0),(.090,.054,.052),k=.03,bone='head',col='#1d1517').ell((0,-.028,.002),(.050,.036,.042),k=.04,bone='head',col='#1d1517');nc.ell((.040,-.014,.044),(.018,.014,.022),k=.012,op=1,m=True,rz=25);nc.ell((0,-.05,.044),(.005,.036,.02),k=.012,op=1)
A2,v2,f2,n2=mesh(nc,H+[-.13,-.08,.28],H+[.13,.11,.48],h=.004,tris=3500);a2=attributes(nc,A2,v2,f2,n2,bones,smooth=0);g.add('nose',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
tc=Clay(H+[0,-.174,.13]);tc.ell((0,0,0),(.062,.016,.11),k=.02,bone='jaw')
A2,v2,f2,n2=mesh(tc,H+[-.1,-.22,-.02],H+[.1,-.13,.27],h=.006,tris=1000);g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#c4606a'),(len(v2),1)))
te=Clay(H+[0,-.150,.318]);te.ell((.027,-.020,0),(.0265,.052,.017),k=.006,bone='head',m=True,rx=6).ell((0,-.098,0),(.09,.030,.05),k=.008,op=1)
A2,v2,f2,n2=mesh(te,H+[-.08,-.26,.27],H+[.08,-.07,.37],h=.003,tris=3000);g.add('teeth',v2,f2,n2,bone='head',C=np.ones((len(v2),3)))
CV=[];CF=[];CN=[];o=0
def addc(p,d,u,L,r_):
    global o
    P_,F_,N_=claw(p,d,u,L,r_);CV.append(P_);CF.append(F_+o);CN.append(N_);o+=len(P_)
for s in (1,-1):
    for x,zz in ((-.070,.500),(-.024,.530),(.024,.530),(.070,.500)): addc((s*(.685+x*1.25),.658,zz+.012),(0,-.35,1),(0,1,.35),.045,.0125)
    for x,y in T: addc((s*(.455+x),y+.012,.690),(0,.85,.4),(0,.4,-.85),.042,.012)
CVa=np.concatenate(CV);k=len(CV[0]);_,ii=cKDTree(v).query(CVa);Wc=np.repeat(np.stack([a['W'][ii[c*k:c*k+10]].mean(0) for c in range(len(CV))]),k,0)
g.add('claws',CVa,np.concatenate(CF),np.concatenate(CN),W=Wc)
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER),brow=(H+[.12,.165,.21]).tolist(),head=H.tolist()),open('../out/beaver.json','w'));g.save('../out/beaver.glb')
print(len(v),len(f),'vest',len(V),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
