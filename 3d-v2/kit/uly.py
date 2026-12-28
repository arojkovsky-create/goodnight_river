"""Ульяша, 10: long red hair, green eyes, freckles, pink pajamas with a round collar."""
from wear import *
t0=time.time()
c=dict(name='uly',hs=1.17,head_y=1.125,head_z=.016,skin='#ffdcc6',blush='#ee7d74',hairc=['#a9441a','#ec9a4e'],iris=['#9dbb70','#4d7f4e','#1d3524'],lipc='#d9736c',
 lip=.62,mw=.0228,toothw=.0060,fw=.965,cheek=.98,jaw=.96,chin=0,nose=.76,nose_y=-.026,mouth_y=-.0660,eye=(.0520,.006,.0735),er=.0365,eu=.68,el=.60,etilt=.02,lash=1.15,nlash=5,llen=.17,ear=.95,nk=.74,
 brow=(.053,.052,.108),browl=.034,browt=.0034,browa=.0036,freckles=44,teeth=6,
 sh_x=.088,sh_y=.915,ua=.172,fa=.155,hip_x=.050,hip_y=.605,knee_y=.340,ank_y=.070,belly=.101,chest=.103,neckr=.046,r_arm=.034,r_leg=.0445,hand=.92,foot=1.0,pz=1.08,fold=1.0,panty=.050)
rg=np.random.default_rng(11)
line=lambda az:np.interp(np.abs(az),[0,.5,1.0,1.32,1.7,2.2,3.15],[.100,.090,.048,.004,-.034,-.062,-.085])
PX=.014
def scalp(v): az=np.arctan2(v[:,0],v[:,2]+.016); return ss(-.004,.006,v[:,1]-line(az))
c['scalp']=('#cf8a5c',scalp)
chains=[]
for nm,x,z in(('hB',0,-.13),('hL',.105,-.05),('hR',-.105,-.05)):
    for i,y in enumerate((-.02,-.18,-.34)): chains.append((nm+str(i+1),(x,y,z),'head' if i==0 else nm+str(i)))
B=skeleton(c,chains); J=c['_j']; H=J['H']; g=G2(); g.skeleton(B); hd=build_head(c,g,B,H); build_hands(c,g,B)
PK='#f2b3c4';PD='#e08a9f'
tp=top(c,J,PK,'#fbe3e6',.012); TA=tp.arrays(); sf=garment(c,g,'top',tp,B,(-.36,.55,-.17),(.36,1.02,.17),.0072,PK,J)[::2]
pn=pants(c,J,PD,'#fbe3e6'); garment(c,g,'pants',pn,B,(-.2,.06,-.16),(.2,.75,.16),.0072,PD,J,seed=6)
trims(c,g,B,J,[neckband(c,'#e996ab',.0072),slippers(c,J,'#d9748a','#b8566c')]+cuffs(c,J,'#eba0b3','#d67a90',la=.014,ll=.018))
feet(c,g,B,J)
# ---- hair
S=Strands(B); S.K=19; brows(S,hd,dict(c),H,rg)
body=Clay()
for p in tp.p:
    if p['bone'] in('hips','spine','chest') and not p['op']: q=dict(p); body.p.append(q)
BA=body.arrays(); hs=c['hs']
def F(P): # head-local field the hair slides on
    return smin(evalp(hd.A,P),evalp(BA,P*hs+H)/hs,.05)
def grd(P): return fgrad(F,P,.002)
face=lambda P:np.linalg.norm((P-[0,-.060,.105])/[.0830,.156,.10],axis=1)
hi_=lambda n:bidx(B,n)
def weights(P):
    p=(np.asarray(P)-H)/hs; y=p[:,1]; o=np.zeros((len(p),3)); az=np.arctan2(p[:,0],p[:,2]+.03); m=np.mean(az[len(az)//2:]); nm='hB' if abs(m)>2.0 else('hL' if m>0 else 'hR')
    lv=np.clip((-y-.045)/.16,0,2.999); i=lv.astype(int); fr=ss(.0,1.,lv-i); nms=['head',nm+'1',nm+'2',nm+'3']
    for k in range(len(p)): o[k]=(hi_(nms[i[k]]),hi_(nms[i[k]+1]),fr[k])
    return o
roots=[]
for _t in range(9000):
    if len(roots)>=275: break
    d=nrm(rg.normal(size=3)); p=np.array([0,.03,-.016])+d*.14
    for _ in range(3): p=p-grd(p[None])[0]*F(p[None])[0]
    a2=math.atan2(p[0],p[2]+.016)
    if p[1]<line(a2)+.003: continue
    if roots and np.min(np.linalg.norm(np.array(roots)-p,axis=1))<.0190*(.72 if p[2]>.02 or p[1]>.08 else 1)*(.55 if abs(p[0]-PX)<.022 else 1): continue
    roots.append(p)
print('locks',len(roots)); Gd=[]
for p in roots:
    sg=1 if p[0]>PX else -1; a2=math.atan2(p[0]-PX,p[2]+.016); back=ss(1.2,2.3,abs(a2)); front=ss(.0,.08,p[2]); L=rg.uniform(.60,.70)-.06*(p[1]<0); top_=ss(.05,.14,p[1])
    off=.005+.007*top_*rg.uniform(.6,1.1)*ss(.0,.045,abs(p[0]-PX))+.006*rg.random(); q=p.copy(); P=[q.copy()]; ds=.0085
    fwd=front>.3 and rg.random()<.17; tx=sg*((.094 if not fwd else .104) if back<.5 else -.014+.118*math.sin(min(abs(a2),math.pi-.02)))+rg.normal(0,.008+.010*back)
    vel=nrm(np.array([sg*(1.0-.6*back),.06,-.25-.7*back])); s_=0; ph=1.7*abs(a2)+rg.normal(0,.35)+(sg>0)*1.1; am=rg.uniform(.46,.66)
    while s_<L:
        n=grd(q[None])[0]; t=s_/L; low=ss(-.03,-.09,q[1])
        dn=np.array([sg*.50*(1-back)*ss(.0,.10,q[1]), -1., -.50*ss(-.03,.09,q[1])*(1 if not fwd else .45)])
        dn[0]-=(q[0]-tx)*5.0*low; dn[2]-=(q[2]-(.055 if fwd else -.072-.040*back))*4.0*low
        dn=dn-n*min(0,dn@n); dn=nrm(dn); vel=nrm(vel*.76+dn*.24)
        w=am*(.35*ss(.15,.4,t)+.65*ss(.4,.75,t)); d=vel+np.array([math.cos(s_*27+ph)*(.4+.6*abs(vel[1])),0,.8*math.sin(s_*27+ph)])*w
        q=q+nrm(d)*ds; f_=F(q[None])[0]; of=off*min(1,s_/.03)+.004
        if f_<of: q=q+grd(q[None])[0]*(of-f_)
        r=face(q[None])[0]
        if r<1 and q[2]>.0: q=q+np.array([sg*(1-r)*.080,0,-(1-r)*.030])
        P.append(q.copy()); s_+=ds
    P=np.array(P); Gd.append(P); O=grd(P); far=ss(.02,.07,F(P)); O=nrm(O*(1-far)[:,None]+nrm(P*[1,0,1]+[0,0,.03])*far[:,None])
    clump(S,P*hs+H,O,8,.0145,.0096,rg,0,weights,taper=.42,tint=(.5,.16),wave=(.0030,8),flat=.50)
short=[p[:int(len(p)*.90)] for p in Gd]
v,f,n=shell(g,short,weights,None,r=.0060,cut=lambda P:np.maximum(.0015-evalp(hd.A,P),(.92-face(P))*.05*(P[:,2]>.0)))
W=np.zeros((len(v),len(B))); ww=np.concatenate([weights(v[i:i+1]*hs+H) for i in range(len(v))]); W[np.arange(len(v)),ww[:,0].astype(int)]+=1-ww[:,2]; W[np.arange(len(v)),ww[:,1].astype(int)]+=ww[:,2]; W=lap(f,len(v),W,4)
g.add('hairbase',v*hs+H,f,n,W=W,C=np.tile(srgb('#a84a1e'),(len(v),1)),AO=np.ones(len(v)),uv=np.full((len(v),2),9.)); print('hairbase',len(v),len(f))
# wisps at the hairline
for i in range(26):
    az=rg.uniform(-.75,.75); y=line(az)+.004; x=math.sin(az)*.12; z=hd.surfz(x,y); p=np.array([x,y,z]); sg=1 if x>PX else -1; Q=[p]
    for k in range(7): q=Q[-1]+np.array([sg*.011,.0035-.0024*k,-.0045]); q=q+grd(q[None])[0]*max(0,.007-F(q[None])[0]); Q.append(q)
    clump(S,np.array(Q)*hs+H,grd(np.array(Q)),3,.004,.0036,rg,0,lambda P:np.tile([bidx(B,'head')]*2+[0],(len(P),1)),tint=(.75,.15))
finish(c,g,B,hd,'uly',S,dict(brow=['#a65a30','#c98352'],chains=['hB','hL','hR'])); print(round(time.time()-t0,1),'s')
