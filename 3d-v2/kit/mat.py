"""Матюша: wheat hair, blue eyes, striped knitted nightcap with a pompom, blue pajamas with gold stars."""
from wear import *
t0=time.time()
c=dict(name='mat',hs=1.16,head_y=.935,head_z=.016,skin='#ffdcc6',blush='#f07c70',hairc=['#b87a2e','#f0c878'],iris=['#6db4e0','#2463a8','#0f2747'],lipc='#d97a70',
 lip=.58,mw=.0228,toothw=.0060,fw=1.0,cheek=1.06,jaw=1.0,chin=0,nose=.80,nose_y=-.027,mouth_y=-.0670,eye=(.0535,.003,.0735),er=.0365,eu=.69,el=.60,etilt=.02,lash=.85,nlash=0,ear=1.10,nk=.74,
 brow=(.054,.054,.108),browl=.034,browt=.0042,browa=.0036,freckles=16,teeth=6,
 sh_x=.089,sh_y=.735,ua=.142,fa=.130,hip_x=.050,hip_y=.452,knee_y=.258,ank_y=.066,belly=.104,chest=.103,neckr=.047,r_arm=.0365,r_leg=.0480,hand=.88,foot=1.08,pz=1.08,fold=1.05,panty=.036)
rg=np.random.default_rng(4); hs=c['hs']
path=np.array([(0,.02,-.02),(.004,.120,-.034),(.030,.182,-.070),(.082,.196,-.118),(.132,.150,-.150),(.157,.070,-.158),(.160,-.015,-.150),(.156,-.085,-.140)])
rad=[.13,.118,.088,.062,.047,.036,.027,.018]
chain=[('cap%d'%(i+1),tuple(path[i+2]),'head' if i==0 else 'cap%d'%i) for i in range(5)]
B=skeleton(c,chain); J=c['_j']; H=J['H']; g=G2(); g.skeleton(B)
pn_=nrm(np.array([0.10,1.,-.62])); po=np.array([0,.100,.100]); plane=lambda P:(P-po)@pn_   # brim plane, back lower
c['scalp']=('#c08a42',lambda v:np.maximum(ss(-.012,.004,plane(v)),ss(-.0,-.03,v[:,2])*ss(-.062,-.045,v[:,1])))
hd=build_head(c,g,B,H); build_hands(c,g,B)
BL='#5b78b8';TL='#2f8286'
tp=top(c,J,BL,TL,.004); sf=garment(c,g,'top',tp,B,(-.33,.38,-.17),(.33,.84,.17),.0066,BL,J,spot=(.046,.0098))[::2]
pn=pants(c,J,BL,TL); garment(c,g,'pants',pn,B,(-.2,.05,-.16),(.2,.60,.16),.0066,BL,J,spot=(.046,.0098),seed=6)
TA=tp.arrays(); pk=Clay(); px,py=.052,c['hip_y']+.175
for a in np.linspace(-1,1,13):
    x=px+a*.021; z=fz(*sf,x,py)+.0012; pk.cone((x,py-.021,fz(*sf,x,py-.021)+.0012),(x,py+.019,fz(*sf,x,py+.019)+.0012),.0030,.0030,k=.003,bone='chest',col='#5470b0'); pk.cone((x,py+.017,fz(*sf,x,py+.017)+.0014),(x,py+.022,fz(*sf,x,py+.022)+.0014),.0038,.0038,k=.002,bone='chest',col=TL)
sl=slippers(c,J,'#a88a94','#8d707b','foot')
trims(c,g,B,J,[neckband(c,TL),collar(c,TA,TL,w=.034,pts=1.,gap=.16),buttons(c,sf,np.linspace(c['hip_y']+.050,c['sh_y']-.060,4),.0082,'#f2dfb4'),placket(c,sf,-.0135,c['hip_y']+.012,c['sh_y']-.030,TL,.0026),(pk,(px-.04,py-.04,0),(px+.04,py+.04,.25),.0019),sl]+cuffs(c,J,TL,TL)); feet(c,g,B,J)
# ---- nightcap
cp=Clay(); nm=lambda i:'head' if i<2 else 'cap%d'%min(5,i-1)
cp.ell((0,.046,-.019),(.1435,.1385,.154),k=.03,bone='head')
for i in range(1,7): cp.cone(path[i],path[i+1],rad[i],rad[i+1],k=.05 if i<3 else .02,bone=nm(i))
CA=cp.arrays(); CD=CA[:4]; CT=CA[4:]
def cap(P): 
    w=noise(P*np.array([16,16,16])+3)*.0028+noise(P*34)*.0010; return smin(smax(evalp(CD,P)+w*ss(.01,.05,plane(P)),-(plane(P)-.004),.004),evalp(CT,P)+w*.6,.012)
v,f,n=fmesh(cap,(-.17,-.12,-.22),(.20,.29,.16),.0056,relax=3,frac=.7)
# knitting coordinates: rows along the centre line, stitches around it
fine=np.concatenate([np.linspace(path[i],path[i+1],24,endpoint=False) for i in range(7)]+[path[-1:]]); sm=lambda X,k:np.array([np.convolve(np.pad(X[:,i],k,mode='edge'),np.ones(2*k+1)/(2*k+1),'valid') for i in range(3)]).T
fine=sm(fine,8); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(fine,axis=0),axis=1))]; T_=nrm(np.gradient(fine,axis=0)); X=[np.array([0,0,1.])]
for t in T_: x=X[-1]-t*(X[-1]@t); X.append(nrm(x))
X=np.array(X[1:]); Y=np.cross(T_,X)
def uvof(p,grp=None):
    D=((p[:,None]-fine[None])**2).sum(2); w=np.exp(-(D-D.min(1,keepdims=True))/.00025); w/=w.sum(1,keepdims=True); q=p-w@fine; s=w@s_+(q*(w@T_)).sum(1)*.9; return s/.0066,np.arctan2((q*nrm(w@Y)).sum(1),(q*nrm(w@X)).sum(1))/(2*np.pi)
row,an=uvof(v); a3=an[f]; wrap=(a3.max(1)-a3.min(1))>.5; f2=f.ravel(); up=(np.repeat(wrap,3)&(an[f2]<0)); key,ix=np.unique(f2*2+up,return_inverse=True); vi=key//2; an=an[vi]+(key%2)
W=bweights(cp,v,f,B,.012,8); ao=occl(cap,v,n,f,.16)
g.add('cap',(v*hs+H)[vi],ix.reshape(-1,3),n[vi],W=W[vi],C=np.tile(srgb('#8c6a86'),(len(vi),1)),AO=ao[vi],uv=np.c_[row[vi],an*66])
def band(P):
    d=evalp(CA[:1],P); ph=np.arctan2(P[:,0],P[:,2]+.02); pl=plane(P); rib=.0011*np.cos(ph*58); return smax(np.abs(d-.0035)-.0075-rib,np.abs(pl-.0125)-.0150,.009)
v,f,n=fmesh(band,(-.18,-.09,-.21),(.18,.15,.17),.0042,relax=2,frac=.7); wb=np.zeros((len(v),len(B)));wb[:,bidx(B,'head')]=1
ph=np.arctan2(v[:,0],v[:,2]+.02); C=np.tile(srgb('#7b5570'),(len(v),1))*(1+.16*np.cos(ph*58))[:,None]; g.add('band',v*hs+H,f,n,W=wb,C=C,AO=occl(band,v,n,f,.2,(.004,.01,.03)),uv=np.full((len(v),2),9.))
# ---- hair
S=Strands(B); brows(S,hd,c,H,rg,110); hb=bidx(B,'head'); wh=lambda P:np.tile([hb,hb,0],(len(P),1)); SA=lambda P:evalp(hd.A,P); gr=lambda P:fgrad(SA,P,.002)
def lock(az,dy,L,side,lift,cnt=16,rad=.0085,out=.007,curl=0.,w=.0036):
    x,z=math.sin(az),math.cos(az); q=np.array([x*.13,0,z*.14-.016]); q[1]=po[1]-((q-po)@(pn_*[1,0,1]))/pn_[1]+.012+dy
    for _ in range(5): q=q+gr(q[None])[0]*(.003-SA(q[None])[0])
    P=[q.copy()]; n_=26
    for k in range(n_):
        t=k/n_; n=gr(q[None])[0]; d=np.array([side*(.55+.65*t)*abs(math.cos(az))+math.sin(az)*.15, -1.05+1.15*t*curl-.0*t, -abs(math.sin(az))*side*np.sign(az+1e-6)*.6*(.3+t)]); d=d-n*(d@n); d=nrm(d)+n*(lift*(1-1.2*t)); q=q+d*L/n_
        s=SA(q[None])[0]; tg=.004+out*math.sin(min(1,t*1.25)*math.pi*.62)
        if s<tg: q=q+gr(q[None])[0]*(tg-s)
        P.append(q.copy())
    P=np.array(P); clump(S,P*hs+H,gr(P),cnt,rad,w,rg,0,wh,taper=.80,tint=(.62,.2),flat=.6)
for i in range(40):   # tousled fringe, swept to his left, tips lift off the brow
    az=-1.10+2.05*(i+rg.uniform(-.4,.4))/39; lay=i%4; lock(az,-.001-.002*lay,rg.uniform(.070,.100)*(1-.12*abs(az)),1.25,.30+.16*lay,cnt=13,rad=.0100,out=.010+.0075*lay,curl=rg.uniform(.75,1.35),w=.0052)
for i in range(7):    # a few cheeky tufts
    az=rg.uniform(.2,.95); lock(az,.001,rg.uniform(.060,.080),1.5,.95,cnt=12,rad=.0085,out=.030,curl=rg.uniform(1.3,1.8),w=.0050)
for sd in(1,-1):
    for i in range(14): lock(sd*rg.uniform(1.05,1.55),-.003,rg.uniform(.045,.066),sd*.10,.20,cnt=13,rad=.0095,out=.009,curl=.25,w=.0050)
for i in range(62):   # nape
    a=rg.uniform(1.75,3.14)*(1 if rg.random()<.5 else -1); lock(a,-.006*rg.random(),rg.uniform(.050,.080),0,.18,cnt=12,rad=.011,out=.009,curl=rg.uniform(-.1,.7),w=.0054)
# pompom
tip=path[-1]+np.array([-.002,-.020,.002]); c5=bidx(B,'cap5')
for i in range(750):
    d=nrm(rg.normal(size=3)); L=.030*rg.uniform(.82,1.08); q=nrm(d+rg.normal(size=3)*.12); P=np.array([tip+d*L*t*.35+q*L*t*.65 for t in np.linspace(.12,1,S.K)]); S.add(P*hs+H,np.tile(nrm(d*.8+rg.normal(size=3)*.35),(S.K,1)),.0036,(2/8+.001,rg.random(),.35+.5*rg.random(),rg.random()),np.tile([c5,c5,0],(S.K,1)))
finish(c,g,B,hd,'mat',S,dict(brow=['#8a5a24','#b98438'],pal=[['#d9c3a0','#fff4dc']],chains=['cap'],cloth=dict(top=dict(motif='star',col='#f3c85c'),pants=dict(motif='star',col='#f3c85c'),cap=dict(rows=2,cols=['#8c6a86','#8c6a86','#8c6a86','#4c8790','#8c6a86','#8c6a86','#d3a765','#8c6a86','#8c6a86','#4c8790'])))); print(round(time.time()-t0,1),'s')
