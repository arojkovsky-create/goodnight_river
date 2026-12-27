"""Дед Мороз: red velvet coat with silver snowflakes, white fur, long strand beard, mittens, felt boots."""
from wear import *
t0=time.time()
c=dict(name='ded',hs=1.16,head_y=1.262,head_z=.034,skin='#f6c3a4',blush='#e0402f',hairc=['#dfe3ea','#ffffff'],iris=['#8cc4e8','#3a78b4','#152c4c'],lipc='#c9605a',
 fw=1.04,cheek=1.32,jaw=1.04,chin=.0,nose=1.42,nose_y=-.022,mouth_y=-.0760,eye=(.0475,.018,.0830),er=.0335,eu=.62,el=.50,etilt=-.03,lash=.8,nlash=0,lashc='#6a4a40',ear=1.1,nk=1.15,
 brow=(.050,.063,.113),browl=.056,browt=.0125,browa=.006,teeth=6,
 sh_x=.160,sh_y=.985,ua=.205,fa=.190,hip_x=.082,hip_y=.560,knee_y=.310,ank_y=.095,belly=.235,chest=.185,neckr=.088,r_arm=.066,r_leg=.075,hand=1.32,foot=1.75,pz=1.,fold=1.5,panty=.0,tummy=.022)
rg=np.random.default_rng(24); hs=c['hs']
path=np.array([(0,.05,-.02),(.004,.140,-.036),(.038,.206,-.078),(.098,.216,-.124),(.150,.168,-.150),(.176,.092,-.156),(.182,.014,-.146),(.178,-.052,-.134)])
rad=[.14,.128,.094,.066,.050,.039,.030,.020]
chain=[('cap%d'%(i+1),tuple(path[i+2]),'head' if i==0 else 'cap%d'%i) for i in range(5)]
B=skeleton(c,chain); J=c['_j']; H=J['H']; g=G2(); g.skeleton(B)
pn_=nrm(np.array([0,1.,-.26])); po=np.array([0,.108,.106]); plane=lambda P:(P-po)@pn_
c['scalp']=('#efeae6',lambda v:np.maximum(ss(-.012,.004,plane(v)),ss(-.0,-.04,v[:,2])))
hd=build_head(c,g,B,H)
RED='#b3121f'; WH='#f3f4f8'
# ---- coat: one solid bell, legs carry the lower half
hy,sy,sx=c['hip_y'],c['sh_y'],c['sh_x']; HEM=.150; b=Clay(); ra=c['r_arm']
b.ell((0,hy+.09,.030),(.240,.20,.225),k=.05,bone='hips'); b.ell((0,hy+.20,.028),(.226,.18,.208),k=.07,bone='spine'); b.ell((0,hy+.33,.0),(.186,.16,.148),k=.07,bone='chest')
b.cone((0,sy-.02,-.012),(0,sy+.055,-.010),.118,.092,k=.06,bone='chest'); b.ell((sx*.92,sy-.006,-.012),(ra*1.16,ra*1.08,ra*1.12),k=.06,bone='chest',m=True)
b.cone((0,hy+.02,.008),(0,HEM+.10,.006),.226,.255,k=.06,bone='hips'); b.cone((.075,hy-.06,.010),(.082,HEM+.10,.012),.150,.182,k=.07,bone='thighL',m=True)
b.cone((.080,.33,.010),(.086,HEM-.05,.016),.165,.196,k=.07,bone='shinL',m=True); b.cone((0,.36,.0),(0,HEM-.05,.0),.215,.250,k=.07,bone='hips')
w=J['wr']-J['fd']*.012
b.cone(J['sh'],J['el'],ra*1.06,ra*1.0,k=.03,bone='armL',m=True); b.cone(J['el'],w,ra*1.0,ra*1.14,k=.02,bone='foreL',m=True); b.ell(w+J['fd']*(.012+ra),(ra*.98,)*3,k=.008,op=1,m=True)
b.ell((0,HEM-.60,0),(3,.60,3),k=.012,op=1); b.ell((0,sy+.10,-.004),(.080,.05,.080),k=.01,op=1)
A=b.arrays()
def bell(P,d):   # deep soft pleats that open toward the hem
    a=np.arctan2(P[:,0],P[:,2]); k=ss(hy+.02,HEM+.04,P[:,1])*ss(.10,.19,np.hypot(P[:,0],P[:,2])); return d-.011*k*np.cos(a*11+.4*np.sin(a*3))*ss(.18,.5,np.abs(a))
co=lambda P:bell(P,evalp(A,P))
v,f,n=garment(c,g,'top',b,B,(-.46,HEM-.02,-.32),(.46,sy+.12,.34),.0082,RED,J,extra=bell,spot=(.070,.0215,lambda v:(ss(.026,.05,np.abs(v[:,0]))+(v[:,2]<0)).clip(0,1)),sig=.05,smooth=10)
sf=(v,n)
# belt
bt=Clay(); BY=hy+.165
TB=A[[i for i,p in enumerate(b.p) if p['bone'] and p['bone'][:3] not in('arm','for')]]
def belt(P):
    d=bell(P,evalp(TB,P)); return smax(np.abs(d-.004)-.009,np.abs(P[:,1]-BY+.25*0)-.024,.006)
def part(name,fn,lo,hi,h,col,cl=b,bone=None,sig=.05,rel=2,post=None,sm=6):
    v,f,n=fmesh(fn,lo,hi,h,relax=rel)
    if bone: W=np.zeros((len(v),len(B)));W[:,bidx(B,bone)]=1
    else: W=bweights(cl,v,f,B,sig,sm)
    C=np.tile(srgb(col),(len(v),1)); C=C if post is None else post(v,n,C); g.add(name,v,f,n,W=W,C=C,AO=occl(fn,v,n,f,.2,(.008,.02,.045)),uv=np.full((len(v),2),9.)); print(name,len(v)); return v,f,n,W
part('belt',belt,(-.34,BY-.04,-.30),(.34,BY+.04,.36),.0050,'#f3f4fa')
bz=float(sf[0][(np.abs(sf[0][:,0])<.03)&(np.abs(sf[0][:,1]-BY)<.03)][:,2].max())
def buckle(P):
    q=P-[0,BY,bz+.018]; r=np.maximum(np.abs(q[:,0])/.050,np.abs(q[:,1])/.037); o=np.sqrt(((np.maximum(np.abs(q[:,0])-.036,0))**2+(np.maximum(np.abs(q[:,1])-.024,0))**2))-.012; i=np.sqrt(((np.maximum(np.abs(q[:,0])-.022,0))**2+(np.maximum(np.abs(q[:,1])-.012,0))**2))-.006
    return smax(smax(o,-i,.003),np.abs(q[:,2]+.10*q[:,0]**2*20*.1)-.007,.004)
part('buckle',buckle,(-.07,BY-.05,bz-.01),(.07,BY+.05,bz+.05),.0030,'#e9b64a',bone='spine')
# ---- white fur: hem, front band, cuffs, big collar, hat brim
def fz_(P,k=1.): return (noise(P*42)*.0050+noise(P*95+7)*.0028)*k
furs=[]
def hem(P):
    P2=P.copy(); P2[:,1]=np.maximum(P[:,1],HEM+.02); d=co(P2); return smax(np.abs(d-.006)-.020,np.abs(P[:,1]-HEM-.030)-.034,.024)-fz_(P)
furs.append(part('trim',hem,(-.36,HEM-.03,-.33),(.36,HEM+.09,.35),.0080,WH))
def band(P):
    d=co(P); return smax(smax(np.abs(d-.005)-.015,np.abs(P[:,0])-.034,.020),-(P[:,2]-.04),.01)-fz_(P,.8)
furs.append(part('band',band,(-.06,HEM+.04,.05),(.06,sy+.02,.36),.0070,WH))
cu=Clay(); cu.cone(w-J['fd']*.030,w+J['fd']*.006,ra*1.24,ra*1.36,k=.01,bone='foreL',m=True); CU=cu.arrays()
def cuff(P):
    m=np.sign(P[:,0:1]+1e-9); q=(P*np.c_[m,np.ones((len(P),2))]-w); t=q@J['fd']; r=np.linalg.norm(q-t[:,None]*J['fd'],axis=1); return np.sqrt(np.maximum(r-ra*1.20,-.012*0-1)**2*1.0+(np.abs(t+.012)*.62)**2)-.024-fz_(P)
furs.append(part('cuff',cuff,(-.52,w[1]-.13,-.10),(.52,w[1]+.13,.20),.0070,WH,cl=cu))
col_=Clay(); 
def collar_(P):
    q=P-[0,sy+.034,-.004]; a=np.arctan2(q[:,0],q[:,2]); R=.118+.030*ss(.4,2.4,np.abs(a)); r=np.hypot(q[:,0],q[:,2]*1.06); y=q[:,1]-.030*ss(.6,2.6,np.abs(a))+.030*np.exp(-(a/.45)**2); return np.sqrt((np.maximum(np.abs(r-R)-.022,0))**2+(np.maximum(np.abs(y+(r-R)*.62)-.004,0)*.9)**2)-.028-fz_(P)
furs.append(part('collar',collar_,(-.23,sy-.09,-.22),(.23,sy+.15,.22),.0070,WH,bone='chest'))
# ---- mittens: a warm paw with a thumb, on the finger bones
wr,fr,k,P_=c['_hf']; M=Clay(); PX=lambda *a:P_(*a)
M.cone(PX(-.020,0,0),PX(.030,0,0),.026*k,.030*k,k=.02,bone='handL',m=True); 
for z in(-.011,.011): M.cone(PX(.030,0,z),PX(.062,0,z),.022*k,.022*k,k=.02,bone='handL',m=True); M.cone(PX(.066,0,z),PX(.082,0,z*.9),.021*k,.019*k,k=.018,bone='fin1L' if z<0 else 'idx1L',m=True); M.cone(PX(.086,0,z*.9),PX(.102,-.002,z*.7),.018*k,.016*k,k=.018,bone='fin2L' if z<0 else 'idx2L',m=True)
M.cone(PX(.012,-.004,.018),PX(.040,-.006,.040),.016*k,.015*k,k=.018,bone='thb1L',m=True); M.cone(PX(.042,-.006,.042),PX(.060,-.006,.050),.015*k,.013*k,k=.014,bone='thb2L',m=True)
MA=M.arrays(); pts=[PX(x,y,z) for x in(-.06,.14) for y in(-.05,.05) for z in(-.06,.08)]; lo=np.min(pts,0);hi=np.max(pts,0); hi2=np.array([hi[0],hi[1],hi[2]]); lo2=np.array([-hi[0],lo[1],lo[2]])
mf=lambda P:evalp(MA,P)-noise(P*30)*.0016
v,f,n=fmesh(mf,lo,hi,.0048,relax=3); fl=np.array([-1,1,1]); W=bweights(M,np.r_[v,v*fl],np.r_[f,f[:,::-1]+len(v)],B,.012,3); v2=np.r_[v,v*fl]; g.add('hands_',v2,np.r_[f,f[:,::-1]+len(v)],np.r_[n,n*fl],W=W,C=np.tile(srgb('#a01522'),(len(v2),1)),AO=np.tile(occl(mf,v,n,f,.2,(.008,.02)),2),uv=np.full((len(v2),2),9.))
c['_axes']=dict(curl=(fr[:,2]).tolist(),spread=(fr[:,1]).tolist(),dir=fr[:,0].tolist(),wrist=wr.tolist(),palm=P_(.050,-.030,0).tolist())
# ---- felt boots
bo=Clay(); an=J['an']; x=an[0]; bo.ell((x+.012,.048,.075),(.062,.050,.088),k=.04,bone='footL',m=True); bo.ell((x,.055,-.012),(.058,.055,.068),k=.05,bone='footL',m=True); bo.cone((x,.08,-.012),(x,.27,-.012),.060,.068,k=.05,bone='shinL',m=True); bo.ell((0,-.5,0),(3,.5,3),k=.008,op=1); BA=bo.arrays()
part('boots',lambda P:evalp(BA,P)-noise(P*36)*.0015,(-.19,-.006,-.11),(.19,.30,.19),.0062,'#8d8478',cl=bo,sig=.02)
# ---- hat
cp=Clay(); nm=lambda i:'head' if i<2 else 'cap%d'%min(5,i-1)
cp.ell((0,.052,-.016),(.152,.150,.160),k=.04,bone='head')
for i in range(1,7): cp.cone(path[i],path[i+1],rad[i],rad[i+1],k=.05 if i<3 else .02,bone=nm(i))
CA=cp.arrays()
def cap(P): w_=noise(P*13+3)*.0050+noise(P*30)*.0016; return smin(smax(evalp(CA[:1],P)+w_,-(plane(P)-.0),.006),evalp(CA[1:],P)+w_*.7,.03)
v,f,n=fmesh(cap,(-.19,-.13,-.24),(.24,.34,.19),.0055,relax=3); W=bweights(cp,v,f,B,.014,8); g.add('cap_',v*hs+H,f,n,W=W,C=np.tile(srgb(RED),(len(v),1)),AO=occl(cap,v,n,f,.18),uv=np.full((len(v),2),9.))
def brim(P):
    d=evalp(CA[:1],P); pl=plane(P); return np.sqrt((np.maximum(np.abs(d-.010)-.004,0))**2+(np.maximum(np.abs(pl-.020)-.014,0))**2)-.020-fz_(P*hs+H,.8)
v,f,n=fmesh(brim,(-.22,-.05,-.24),(.22,.20,.20),.0055,relax=2); W=np.zeros((len(v),len(B)));W[:,bidx(B,'head')]=1; g.add('brim',v*hs+H,f,n,W=W,C=np.tile(srgb(WH),(len(v),1)),AO=occl(brim,v,n,f,.2,(.006,.015,.03)),uv=np.full((len(v),2),9.)); furs.append((v*hs+H,f,n,W))
# ---- strands
S=Strands(B); brows(S,hd,c,H,rg,300); hb=bidx(B,'head'); jb=bidx(B,'jaw'); cb=bidx(B,'chest'); SA=lambda P:evalp(hd.A,P); gr=lambda P:fgrad(SA,P,.002)
def fuzz(v,f,n,W,cnt,L):
    ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); t=rg.choice(len(f),cnt,p=ar/ar.sum()); bb=rg.dirichlet((1,1,1),cnt); P=(v[f[t]]*bb[:,:,None]).sum(1); N=nrm((n[f[t]]*bb[:,:,None]).sum(1)); w_=W[f[t,0]]; o=np.argsort(-w_,1)[:,:2]; u=np.linspace(0,1,S.K)[:,None]
    for i in range(cnt):
        d=nrm(N[i]+rg.normal(size=3)*.35+[0,-.15,0]); e=nrm(d+rg.normal(size=3)*.45+[0,-.3,0]); l=L*rg.uniform(.55,1.15); a,b_=o[i]; q=w_[i,b_]/(w_[i,a]+w_[i,b_]+1e-9)
        S.add(P[i]-N[i]*.004+d*l*u*(1-u*.5)+e*l*u*u*.5,np.tile(nrm(N[i]*.8+rg.normal(size=3)*.3),(S.K,1)),.0034,(2/8+.001,rg.random(),.45+.5*rg.random(),rg.random()),np.tile([a,b_,q],(S.K,1)))
for (v,f,n,W),cnt in zip(furs,(3600,1500,1700,3000,2600)): fuzz(v,f,n,W,cnt,.021)
for sd,nm_ in((1,'browL'),(-1,'browR')):
    for i in range(26):
        t=i/25; x=.026+.056*t; y=.064+.012*math.sin(t*2.6); q=np.array([sd*x,y,float(hd.surfz(x,y))+.002]); L=.030*(1-.25*t)*rg.uniform(.8,1.1); G=resample(np.array([q,q+[sd*L*.35,L*.16,.010],q+[sd*L*.8,L*.02,.012],q+[sd*L*1.1,-L*.35,.007]]),10); clump(S,G*hs+H,np.tile(nrm([sd*.2,.45,.85]),(10,1)),9,.0052,.0032,rg,0,lambda P:np.tile([bidx(B,nm_),hb,0],(len(P),1)),taper=.7,tint=(.75,.15))
# beard: locks that leave the jaw and cheeks, fall over the chest and end in a soft point
fc=lambda x,y:float(hd.surfz(x,y))
def bones_beard(P):
    y=(P[:,1]-H[1])/hs; t=ss(-.12,-.34,y); return np.c_[np.full(len(P),jb),np.full(len(P),cb),t*.75]
def bw_face(P): return np.tile([hb,jb,.35],(len(P),1))
yc=hd.yc
for i in range(250):
    s=rg.uniform(-1,1); lay=rg.random(); a=s*1.28   # around the jaw from ear to ear
    y0=yc-.030-.045*rg.random()+ .080*ss(.45,1.,abs(s))*(.6+.6*rg.random()); x0=.112*math.sin(a)*(1.02); 
    q=np.array([x0,y0,.118*math.cos(a)-.004])
    for _ in range(7): q=q+gr(q[None])[0]*(.001-SA(q[None])[0])
    n0=gr(q[None])[0]; L=(.40-.20*abs(s)**1.4)*rg.uniform(.80,1.06)/hs; end=np.array([x0*.42+.012*math.sin(i*2.4),q[1]-L,.150-.050*abs(s)+.030*lay]); mid=q+n0*(.056+.030*lay)+np.array([x0*.10,-L*.34,.010]); m2=np.array([x0*1.12+.012*math.sin(i*1.7),q[1]-L*.66,.168-.045*abs(s)+.028*lay+.012*math.sin(i)])
    T=np.linspace(0,1,14)[:,None]; G=(1-T)**3*q+3*(1-T)**2*T*mid+3*(1-T)*T**2*m2+T**3*end
    clump(S,G*hs+H,np.tile(nrm(n0*.5+[s*.5,.12,.8]),(14,1)),17,.0165,.0050,rg,0,bones_beard,taper=.72,tint=(.62,.2),wave=(.011,rg.uniform(9,14)),flat=.7)
# moustache: two generous curls
for sd in(1,-1):
    for i in range(40):
        u=rg.random(); q=np.array([sd*(.004+.018*u),yc+.0145+.007*rg.random()+.002*u,0]); q[2]=fc(q[0],q[1])+.002; L=.104*rg.uniform(.75,1.1); lay=rg.random()
        G=np.array([q,q+[sd*L*.30,-.001-.004*lay,.012+.008*lay],q+[sd*L*.68,-.020-.008*u,.004+.006*lay],q+[sd*L*.95,-.030+.004*u,-.014],q+[sd*L*1.10,-.016+.012*u,-.022]]); G=resample(G,12)
        clump(S,G*hs+H,np.tile(nrm([sd*.35,.25,.9]),(12,1)),18,.0088,.0042,rg,0,bw_face,taper=.80,tint=(.72,.16),flat=.8)
# hair below the hat and side whiskers
for i in range(120):
    a=rg.uniform(1.15,3.14)*(1 if i%2 else -1); q=np.array([.135*math.sin(a),.060-.05*rg.random(),.140*math.cos(a)-.016])
    for _ in range(6): q=q+gr(q[None])[0]*(.002-SA(q[None])[0])
    n0=gr(q[None])[0]; L=rg.uniform(.11,.17); lay=rg.random(); G=np.array([q,q+n0*(.018+.014*lay)+[0,-L*.35,0],q+n0*(.030+.018*lay)+[0,-L*.72,0],q+n0*(.036+.02*lay)+[0,-L,0]]); G=resample(G,12)
    clump(S,G*hs+H,np.tile(n0,(12,1)),15,.0130,.0046,rg,0,lambda P:np.tile([hb,cb,0],(len(P),1)),taper=.7,tint=(.6,.2),wave=(.005,11),flat=.6)
# pompom
tip=path[-1]+np.array([-.002,-.026,.002]); c5=bidx(B,'cap5')
for i in range(1100):
    d=nrm(rg.normal(size=3)); L=.044*rg.uniform(.82,1.08); q=nrm(d+rg.normal(size=3)*.12); P=np.array([tip+d*L*t*.35+q*L*t*.65 for t in np.linspace(.12,1,S.K)]); S.add(P*hs+H,np.tile(nrm(d*.8+rg.normal(size=3)*.35),(S.K,1)),.0050,(2/8+.001,rg.random(),.45+.5*rg.random(),rg.random()),np.tile([c5,c5,0],(S.K,1)))
finish(c,g,B,hd,'ded',S,dict(brow=['#d8dce4','#ffffff'],pal=[['#dfe6f2','#ffffff']],chains=['cap'],cloth={})); print(round(time.time()-t0,1),'s')
