"""Ева, 2: blue eyes, sparse wheat curls, pink bandana with a rose, lavender sleepsuit with stars."""
from wear import *
t0=time.time()
c=dict(name='eva',hs=1.11,head_y=.680,head_z=.018,skin='#ffe0cd',blush='#f47f78',hairc=['#cf9a48','#fbe0a0'],iris=['#7cc2ec','#2d73bd','#12305a'],lipc='#de7f78',
 lip=.60,mw=.0215,fw=1.02,cheek=1.12,jaw=1.0,chin=-.002,nose=.74,nose_y=-.032,mouth_y=-.0680,eye=(.0540,-.005,.0730),er=.0370,eu=.70,el=.62,etilt=.02,lash=1.0,nlash=4,llen=.18,ear=.95,nk=.72,
 brow=(.054,.045,.110),browl=.029,browt=.0032,browa=.0040,teeth=4,toothw=.0066,
 sh_x=.078,sh_y=.518,ua=.114,fa=.106,hip_x=.050,hip_y=.262,knee_y=.150,ank_y=.050,belly=.112,chest=.094,neckr=.046,r_arm=.0365,r_leg=.0500,hand=.74,foot=1.0,pz=1.10,fold=.85,panty=.030,tummy=.010)
rg=np.random.default_rng(9); hs=c['hs']
B=skeleton(c,[('tl1',(.022,-.045,-.150),'head'),('tl2',(.040,-.080,-.165),'tl1'),('tr1',(-.022,-.045,-.150),'head'),('tr2',(-.040,-.080,-.165),'tr1')]); J=c['_j']; H=J['H']; g=G2(); g.skeleton(B)
pn_=nrm(np.array([0,1.,-.52])); po=np.array([0,.095,.105]); plane=lambda P:(P-po)@pn_
c['scalp']=('#e2b478',lambda v:.75*np.maximum(ss(-.016,.006,plane(v)),ss(.01,-.04,v[:,2])*ss(-.09,-.065,v[:,1])))
hd=build_head(c,g,B,H); build_hands(c,g,B)
LV='#b79ae0'; DV='#9476c8'
t=top(c,J,LV,DV,0.); p=pants(c,J,LV,DV); b=Clay(); b.p=[q for q in t.p[:-2]]+[q for q in p.p]+[t.p[-1]]
sf=garment(c,g,'top',b,B,(-.28,.035,-.17),(.28,.60,.18),.0064,LV,J,spot=(.044,.0105))[::2]
sn=[]; 
trims(c,g,B,J,[buttons(c,sf,np.linspace(c['hip_y']+.035,c['sh_y']-.035,5),.0075,'#fff1d8'),slippers(c,J,'#a58a7c','#87705f','foot')]+cuffs(c,J,'#a68ad6',None))
trims(c,g,B,J,[neckband(c,DV,.0070)],'neckband')
# ---- bandana
PK='#ee7f9c'
def sk_(P): return evalp(hd.A[:2],P)   # skull only
kn=np.array([0,-.040,-.156])
def cloth_(P):
    d=sk_(P); pl=plane(P); q=P-kn; az=np.arctan2(q[:,0],q[:,1]+.02); r=np.linalg.norm(q,axis=1); cr=.0030*np.sin(az*13+noise(P*20)*1.6)*np.exp(-r/.085)+.0012*noise(P*22)
    dome=np.abs(d-.0085-cr)-.0042; band=smax(dome,-(pl-.001),.004); hem=np.sqrt(np.maximum(d-.0085-cr*.5,-1)**2+(pl-.001)**2)-.0060; return smin(band,hem,.004)
def W1(v,b='head'): w=np.zeros((len(v),len(B)));w[:,bidx(B,b)]=1; return w
v,f,n=fmesh(cloth_,(-.17,-.09,-.19),(.17,.20,.16),.0050,relax=2,frac=.7); ao=occl(cloth_,v,n,f,.12,(.006,.02,.05)); K=poisson(v,f,n,.030,(sk_(v)>.009).astype(float),3); v,f,n,uv,(ao,)=spots(v,f,n,K,np.full(len(K),.0056),[ao])
g.add('bandana',v*hs+H,f,n,W=W1(v),C=np.tile(srgb(PK),(len(v),1)),AO=ao,uv=uv)
kt=Clay(); kt.ell(kn+[0,.004,-.010],(.017,.014,.013),k=.006,bone='head',col=PK)
for s,S_ in((1,'L'),(-1,'R')):
    a='tl' if s>0 else 'tr'; pts=[kn+np.array(q)*[s,1,1] for q in((.006,.0,-.012),(.026,-.012,-.022),(.044,-.042,-.026),(.052,-.074,-.018))]
    for i,(w0,w1) in enumerate(((.006,.012),(.012,.017),(.017,.005))):
        for u in np.linspace(-1,1,9): x=lambda p,w:p+np.array([s*.62*u*w,.55*u*w,-.35*abs(u)*w+.004*math.sin(u*5)]); kt.cone(x(pts[i],w0),x(pts[i+1],w1),.0034,.0034,k=.004,bone=('head',a+'1',a+'2')[i],col=PK)
A=kt.arrays(); fn=lambda P:evalp(A,P); v,f,n=fmesh(fn,(-.10,-.15,-.22),(.10,.0,-.13),.0030,relax=2,frac=.5); g.add('knot',v*hs+H,f,n,W=bweights(kt,v,f,B,.006,3),C=np.tile(srgb(PK),(len(v),1)),AO=occl(fn,v,n,f,.2,(.006,.015)),uv=np.full((len(v),2),9.))
# rose with leaves, over her left temple
rc=np.array([.092,.078,.062]); rc=rc-nrm(rc-[0,.03,-.016])*0
for _ in range(5): rc=rc+fgrad(sk_,rc[None])[0]*(.012-sk_(rc[None])[0])
nz=fgrad(sk_,rc[None])[0]; ux=nrm(np.cross([0,1.,0],nz)); uy=np.cross(nz,ux); Fr=np.c_[ux,uy,nz]
def rose(P):
    q=(P-rc)@Fr; r=np.hypot(q[:,0],q[:,1]); a=np.arctan2(q[:,1],q[:,0]); z=q[:,2]; pit=.0062; rr=r+.0011*np.sin(a*3+r*500)+.0007*np.sin(a*5+1)
    k=(rr-pit*a/(2*np.pi))/pit; sh=np.abs(k-np.floor(k)-.5); d=(sh-.5+.23)*-pit; d=np.abs((k-np.floor(k)-.5))*pit-.0021  # spiral petals
    topz=.0165-14*r*r-.25*pit*np.abs(k-np.floor(k)-.5); d=smax(d,z-topz,.0016); d=smax(d,-z-.002,.001); d=np.maximum(d,r-.0262-.0016*np.sin(a*5)); core=np.sqrt((q[:,0]/.024)**2+(q[:,1]/.024)**2+((z-.0)/.0095)**2); return smin(d,(core-1)*.0095,.0015)
R=.03; v,f,n=fmesh(rose,rc-R,rc+R,.0018,relax=1,frac=.8); q=(v-rc)@Fr; r=np.hypot(q[:,0],q[:,1]); dep=ss(.000,.0165-0*r,q[:,2]+14*r*r); C=srgb('#a81f45')+(srgb('#f2557c')-srgb('#a81f45'))*dep[:,None]
lf=Clay()
for a,L in((2.5,.036),(-.7,.034),(-2.2,.028)):
    d=np.array([math.cos(a),math.sin(a),0]); m_=rc+Fr@(d*(.018+L*.5)+[0,0,.0015]); lf.ell(m_,(L*.62,L*.32,.0024),k=.002,bone='head',col='#6fa865'); lf.p[-1]['R']=np.c_[Fr@d,Fr@np.array([-d[1],d[0],0]),nz]
A2=lf.arrays(); fl=lambda P:evalp(A2,P); v2,f2,n2=fmesh(fl,rc-.055,rc+.055,.0022,relax=1); 
g.add('rose',np.r_[v,v2]*hs+H,np.r_[f,f2+len(v)],np.r_[n,n2],W=W1(np.r_[v,v2]),C=np.r_[C,np.tile(srgb('#5f9a58'),(len(v2),1))],AO=np.r_[occl(rose,v,n,f,.22,(.002,.005,.01)),np.ones(len(v2))],uv=np.full((len(v)+len(v2),2),9.)); print('rose',len(v))
# ---- curls
S=Strands(B); S.K=22; brows(S,hd,c,H,rg,80); hb=bidx(B,'head'); wh=lambda P:np.tile([hb,hb,0],(len(P),1)); SA=lambda P:evalp(hd.A,P); gr=lambda P:fgrad(SA,P,.002)
def curl(az,L,R_,turns,side=0,cnt=30,down=1.,rad=.0056,start=-.001):
    q=np.array([math.sin(az)*.13,0,math.cos(az)*.14-.016]); q[1]=po[1]-((q-po)@(pn_*[1,0,1]))/pn_[1]+start
    for _ in range(5): q=q+gr(q[None])[0]*(.004-SA(q[None])[0])
    P=[];ph=rg.uniform(0,6.28);sg=rg.choice([-1,1]); n_=44
    for k in range(n_):
        t=k/(n_-1); n=gr(q[None])[0]; d=np.array([side*math.cos(az),-down,-side*math.sin(az)]); d=nrm(d-n*(d@n)); x=np.cross(d,n); rr=R_*ss(0,.25,t)*(1-.35*t); a=ph*0+sg*t*turns*6.283
        P.append(q+x*math.sin(a)*rr+n*(rr*(1-math.cos(a))*.9+.001)); q=q+d*L/n_; s=SA(q[None])[0]
        if s<.005: q=q+n*(.005-s)
    P=np.array(P); clump(S,P*hs+H,gr(P),cnt,rad,.0034,rg,0,wh,taper=.70,tint=(.62,.2),flat=.9)
# only a few wisps, as a two year old has: soft open curls, thin at the tip
for a,L,R_,tn,sd in((-.52,.052,.0105,1.15,-.8),(-.12,.040,.0095,1.0,.7),(.16,.056,.0125,1.25,.9),(.40,.046,.0105,1.1,.8),(-.80,.055,.0110,1.3,-.4),(.78,.055,.0110,1.3,.4)): curl(a,L,R_,tn,sd,cnt=18,rad=.0050)
for sd in(1,-1):
    for i in range(5): curl(sd*(1.02+.13*i+rg.uniform(-.04,.04)),rg.uniform(.055,.080),rg.uniform(.0095,.0130),rg.uniform(1.2,1.8),sd*.15,cnt=18,rad=.0056)
    for i in range(12): curl(sd*rg.uniform(1.66,3.05),rg.uniform(.035,.060),rg.uniform(.0100,.0130),rg.uniform(1.1,1.7),rg.uniform(-.3,.3),cnt=18,rad=.0056)
finish(c,g,B,hd,'eva',S,dict(brow=['#b88a48','#dbb070'],chains=['tl','tr'],cloth=dict(top=dict(motif='star',col='#fbe08a'),bandana=dict(motif='dot',col='#ffe3ea')))); print(round(time.time()-t0,1),'s')
