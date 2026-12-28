"""Ульяша, 10: long red hair, green eyes, freckles, pink pajamas with a round collar."""
from wear import *
t0=time.time()
c=dict(name='uly',hs=1.10,head_y=1.150,head_z=.016,skin='#fbd0b4',blush='#e8705c',hairc=['#c8481a','#e8742a'],iris=['#86ab58','#356b40','#142a1c'],lipc='#cc5a58',
 fw=.96,cheek=.95,jaw=.95,chin=.004,nose=.76,nose_y=-.030,mouth_y=-.0725,eye=(.0485,.012,.0765),er=.0390,eu=.74,el=.60,etilt=-.03,lash=1.15,nlash=5,llen=.15,ear=.95,nk=.93,
 brow=(.049,.064,.108),browl=.040,browt=.0046,browa=.0075,freckles=44,teeth=6,
 sh_x=.100,sh_y=.925,ua=.172,fa=.155,hip_x=.050,hip_y=.605,knee_y=.340,ank_y=.070,belly=.101,chest=.103,neckr=.053,r_arm=.034,r_leg=.0445,hand=.92,foot=1.10,pz=1.08,fold=1.0,panty=.050)
rg=np.random.default_rng(11)
line=lambda az:np.interp(np.abs(az),[0,.5,1.0,1.32,1.7,2.2,3.15],[.104,.095,.056,.012,-.030,-.062,-.085])
PX=.014
def scalp(v): az=np.arctan2(v[:,0],v[:,2]+.016); return ss(-.004,.006,v[:,1]-line(az))
c['scalp']=('#b04a1a',scalp)
chains=[]
for nm,x,z in(('hB',0,-.13),('hL',.105,-.05),('hR',-.105,-.05)):
    for i,y in enumerate((-.02,-.15,-.28)): chains.append((nm+str(i+1),(x,y,z),'head' if i==0 else nm+str(i)))
B=skeleton(c,chains); J=c['_j']; H=J['H']; g=G2(); g.skeleton(B); hd=build_head(c,g,B,H); build_hands(c,g,B)
PK='#e88fa6';PD='#d96f8c'
tp=top(c,J,PK,'#fbe3e6',.012); TA=tp.arrays(); sf=garment(c,g,'top',tp,B,(-.36,.55,-.17),(.36,1.02,.17),.0056,PK,J)[::2]
pn=pants(c,J,PD,'#fbe3e6'); garment(c,g,'pants',pn,B,(-.2,.06,-.16),(.2,.75,.16),.0056,PD,J,seed=6)
trims(c,g,B,J,[neckband(c,'#f3b4c3'),collar(c,TA,'#fbe3e6',w=.036,pts=0,gap=.10),buttons(c,sf,np.linspace(c['hip_y']+.065,c['sh_y']-.050,5),.0080,'#fff3ea'),placket(c,sf,-.0135,c['hip_y']+.022,c['sh_y']-.028,'#f6bccb'),slippers(c,J,'#f0a9bb','#c65f7c')]+cuffs(c,J,'#fbe3e6','#fbe3e6'))
feet(c,g,B,J)
# ---- hair
S=Strands(B); brows(S,hd,dict(c),H,rg)
body=Clay()
for p in tp.p:
    if p['bone'] in('hips','spine','chest') and not p['op']: q=dict(p); body.p.append(q)
BA=body.arrays(); hs=c['hs']
def F(P): # head-local field the hair slides on
    return smin(evalp(hd.A,P),evalp(BA,P*hs+H)/hs,.05)
def grd(P): return fgrad(F,P,.002)
face=lambda P:np.linalg.norm((P-[0,-.045,.105])/[.0905,.128,.10],axis=1)
hi_=lambda n:bidx(B,n)
def weights(P):
    p=(np.asarray(P)-H)/hs; y=p[:,1]; o=np.zeros((len(p),3)); az=np.arctan2(p[:,0],p[:,2]+.03); m=np.mean(az[len(az)//2:]); nm='hB' if abs(m)>2.0 else('hL' if m>0 else 'hR')
    lv=np.clip((-y-.045)/.13,0,2.999); i=lv.astype(int); fr=ss(.0,1.,lv-i); nms=['head',nm+'1',nm+'2',nm+'3']
    for k in range(len(p)): o[k]=(hi_(nms[i[k]]),hi_(nms[i[k]+1]),fr[k])
    return o
roots=[]
for _t in range(9000):
    if len(roots)>=360: break
    d=nrm(rg.normal(size=3)); az=math.atan2(d[0],d[2]); p=np.array([0,.03,-.016])+d*.14
    for _ in range(3): p=p-grd(p[None])[0]*F(p[None])[0]
    a2=math.atan2(p[0],p[2]+.016)
    if p[1]<line(a2)+.003: continue
    if roots and np.min(np.linalg.norm(np.array(roots)-p,axis=1))<.0155*(.75 if p[2]>.03 else 1): continue
    roots.append(p)
    if len(roots)>150 and rg.random()<.004: break
print('locks',len(roots))
for p in roots:
    sg=1 if p[0]>PX else -1; back=ss(.03,-.08,p[2]); L=rg.uniform(.47,.56)-.07*(p[1]<0); top_=ss(.05,.14,p[1]); off=.005+.011*top_*rg.uniform(.5,1.2)*ss(.0,.045,abs(p[0]-PX))+.007*rg.random(); q=p.copy(); P=[q.copy()]; ds=.0085
    vel=nrm(np.array([sg*(1.0-.5*back),.10,-.30-.6*back])); s_=0; ph=rg.uniform(0,6.28); am=rg.uniform(.10,.24); fwd=rg.random()<.20 and p[2]>-.02
    while s_<L:
        n=grd(q[None])[0]; t=s_/L
        dn=np.array([sg*.55*(1-back)*ss(.0,.10,q[1])+sg*.10*(q[1]<-.02)*(1-t), -1., (-.62*ss(-.04,.08,q[1])-.35*(1-ss(-.15,-.03,q[1])*1) if not fwd else -.25*ss(0,.08,q[1])+.05)])
        dn[0]-=(q[0]-sg*.085)*5.5*ss(-.0,-.06,q[1]); dn[2]-=.5*ss(.03,.08,p[2])*ss(-.10,.02,q[1])
        dn=dn-n*min(0,dn@n)*1.; dn=nrm(dn); vel=nrm(vel*.74+dn*.26)
        w=am*ss(.35,.8,t); d=vel+np.array([math.sin(s_*34+ph),0,math.cos(s_*31+ph)])*w
        q=q+nrm(d)*ds; f_=F(q[None])[0]; of=off*min(1,s_/.03)+.004
        if f_<of: q=q+grd(q[None])[0]*(of-f_)
        r=face(q[None])[0]
        if r<1 and q[2]>.0: q=q+np.array([sg*(1-r)*.095,0,-(1-r)*.045])
        P.append(q.copy()); s_+=ds
    P=np.array(P); O=grd(P); far=ss(.02,.07,F(P)); O=nrm(O*(1-far)[:,None]+nrm(P*[1,0,1]+[0,0,.03])*far[:,None])
    clump(S,P*hs+H,O,20,.0115,.0043,rg,0,weights,taper=.62,tint=(.5,.2),wave=(.0035,9),flat=.55)
# wisps at the hairline
for i in range(26):
    az=rg.uniform(-.75,.75); y=line(az)+.004; x=math.sin(az)*.12; z=hd.surfz(x,y); p=np.array([x,y,z]); sg=1 if x>PX else -1; Q=[p]
    for k in range(7): q=Q[-1]+np.array([sg*.011,.0035-.0024*k,-.0045]); q=q+grd(q[None])[0]*max(0,.007-F(q[None])[0]); Q.append(q)
    clump(S,np.array(Q)*hs+H,grd(np.array(Q)),4,.004,.0028,rg,0,lambda P:np.tile([bidx(B,'head')]*2+[0],(len(P),1)),tint=(.75,.15))
finish(c,g,B,hd,'uly',S,dict(brow=['#7a3014','#a8481e'],chains=['hB','hL','hR'])); print(round(time.time()-t0,1),'s')
