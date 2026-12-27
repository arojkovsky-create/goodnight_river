from sculpt import *; from noise import *
import sys,time,pickle
rng=np.random.default_rng(5); t0=time.time()
M={}   # material -> list of parts
def vn(v,f):
    n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def put(mat,v,f,uv=None,c=None,fur=None,n=None,x=None):
    v=np.asarray(v,float);f=np.asarray(f); n=vn(v,f) if n is None else n
    uv=np.zeros((len(v),2)) if uv is None else np.asarray(uv,float)
    c=np.ones((len(v),3)) if c is None else np.broadcast_to(np.asarray(c,float),(len(v),3)).copy()
    fur=np.zeros(len(v)) if fur is None else fur; x=np.zeros((len(v),4)) if x is None else np.broadcast_to(x,(len(v),4)).copy()
    M.setdefault(mat,[]).append(dict(v=v,f=f,uv=uv,c=c,n=n,fur=fur,x=x))
def gridf(nu,nv,wrap=False,flip=False):
    i,j=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');a=(i*(nv+1)+j).ravel();b=a+nv+1
    f=np.stack([np.c_[a,b,a+1],np.c_[b,b+1,a+1]],1).reshape(-1,3); return f[:,::-1] if flip else f
def seam(v,n,nu,nv):  # average normals over a wrapped seam
    a=np.arange(nv+1);b=nu*(nv+1)+a;m=n[a]+n[b];m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-9;n[a]=m;n[b]=m;return n
def lathe(prof,seg=48,c=(0,0,0),R=np.eye(3),fn=None):
    prof=np.array(prof,float);k=len(prof)-1;a=np.linspace(0,2*math.pi,seg+1)
    A_,J=np.meshgrid(a,np.arange(k+1),indexing='ij');r=prof[J,0];y=prof[J,1]
    v=np.stack([r*np.cos(A_),y,r*np.sin(A_)],-1).reshape(-1,3)
    if fn is not None: v=fn(v,A_.ravel(),J.ravel())
    f=gridf(seg,k,flip=False);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))]
    n=vn(v,f)
    out=(n[:,[0,2]]*v[:,[0,2]]).sum()
    if out<0: f=f[:,::-1];n=-n
    n=seam(v,n,seg,k); uv=np.stack([A_.ravel()/(2*math.pi),L[J.ravel()]],-1)
    return v@R.T+np.array(c),f,uv,n@R.T
def smoothprof(P,n=40):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
lin=srgb
# ---------------- walls -----------------------------------------------------
NU,NV=330,112
a0,a1=math.radians(-38),math.radians(218)
U,V_=np.meshgrid(np.linspace(0,1,NU+1),np.linspace(0,1,NV+1),indexing='ij');ang=a0+(a1-a0)*U
def wall(U,ang,V_):
    h=V_; prof=np.cos(np.clip(h,0,1)**1.7*math.pi/2)**.62; y=3.75*np.sin(h*math.pi/2)**.95
    rx,rz=3.75,3.25; d=np.stack([np.cos(ang),np.zeros_like(ang),-np.sin(ang)],-1).reshape(-1,3); H_=h.ravel()
    w=fbm(np.c_[ang.ravel()*1.3,H_*2.2,H_*0],3,3)*.55
    fold=fbm(np.c_[(ang.ravel()+w*.35)*3.1,H_*.75,H_*0+4],3,11,ridge=True)
    fine=fbm(np.c_[(ang.ravel()+w*.35)*9,H_*2.2,H_*0+8],3,21,ridge=True)
    big=fbm(np.c_[ang.ravel()*1.1,H_*1.5,H_*0+2],2,31)
    but=fbm(np.c_[ang.ravel()*1.05+w*.5,H_*.55,H_*0+6],2,91,ridge=True)
    r=1-.13*fold-.045*fine+.12*big*(1-H_)-.20*np.clip(but,0,1)**1.5
    p=np.stack([d[:,0]*rx,np.zeros(len(d)),d[:,2]*rz],-1)*(r*prof.ravel())[:,None]; p[:,1]=y.ravel()-.12+.10*fold*H_
    return p,fold,fine
v,fold,fine=wall(U,ang,V_)
f=gridf(NU,NV); n=vn(v,f)
if (n*(np.array([0,1.2,0])-v)).sum()<0: f=f[:,::-1]
hh=v[:,1]; tint=(np.clip(.60+.42*fold+.12*fine,.16,1.25)*np.clip(1.08-.30*hh,.35,1))[:,None]
warm=lin('#b98a68');cool=lin('#8d7fae'); mixv=np.clip(.5+.7*fbm(v*.7,2,77),0,1)[:,None]
w1=fbm(v*.8,2,5);w2=fbm(v*.8+5,2,6)
put('rock',v,f,np.c_[U.ravel()*5.0+w1*.45,V_.ravel()*1.5+w2*.35],(cool*mixv+warm*(1-mixv))*tint)
# ---------------- floor -----------------------------------------------------
N=230;X,Z=np.meshgrid(np.linspace(-4.6,4.6,N+1),np.linspace(-3.6,6.0,N+1),indexing='ij');P2=np.c_[X.ravel(),X.ravel()*0,Z.ravel()]
def floor_h(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z]
    d=np.sqrt((x/3.6)**2+((z+.1)/3.1)**2)
    return .05*fbm(P*1.1,3,41)+.018*fbm(P*4,3,42)+np.clip(d-.86,0,None)**1.5*1.1*(z<2.2)+.10*np.exp(-(((x+.55)/1.5)**2+((z+.1)/1.15)**2)**2)
y=floor_h(P2[:,0],P2[:,2]);v=np.c_[P2[:,0],y,P2[:,2]]
# moss ring round the bed, patches near the walls
qd=np.sqrt(((v[:,0]+.55)/1.95)**2+((v[:,2]-.25)/1.45)**2);nz=fbm(v*2.3,3,51)
moss=np.clip((1.10+nz*.28-qd)*3.2,0,1); moss=np.maximum(moss,np.clip((np.sqrt((v[:,0]/3.3)**2+(v[:,2]/2.9)**2)-1.0+nz*.6)*2.5,0,1)*.7*(v[:,2]<1.6))
ql=(v-np.array([-.62,0,.30]))@rot(0,-34,0);inq=np.maximum(np.abs(ql[:,0])/1.5,np.abs(ql[:,2])/1.125);moss*=np.clip((inq-.93)*14,0,1)
fd=np.hypot(v[:,0]-1.30,v[:,2]-1.15); moss*=np.clip((fd-.62)*4,0,1)
ash=np.clip(1.25-fd/.46,0,1)[:,None]
c=lin('#c89a72')*(1-.35*moss[:,None])*(.85+.25*fbm(v*1.7,3,61)[:,None])*(1-ash*.75)
put('soil',v,gridf(N,N,flip=True),np.c_[v[:,0]/2.6,v[:,2]/2.6],c,fur=moss)
# ---------------- boulders, stalactites -------------------------------------
def rockblob(c,r,seed,amp=.22,sub=36,rx=0,ry=0,rz=0,tint='#a58b86',mossy=0,freq=1.6,mat='rock'):
    v,f,n,uv=sphere((0,0,0),1,seg=sub*2,rings=sub); q=v.copy()
    d=1+amp*fbm(q*freq,4,seed,ridge=True)*.6+amp*fbm(q*freq*.6+9,2,seed+5)
    lat=np.sign(q)*np.abs(q)**.82; v=lat/np.linalg.norm(lat,axis=1,keepdims=True)**.35*d[:,None]
    v=(v*np.array(r))@rot(rx,ry,rz).T+np.array(c); n=vn(v,f); 
    if (n*(v-np.array(c))).sum()<0: f=f[:,::-1];n=-n
    n=seam(v,n,sub*2,sub) if True else n
    # sphere() stores rows by ring: weld seam by position instead
    key=np.round(v,4); _,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();acc=np.zeros((inv.max()+1,3));n=vn(v,f);np.add.at(acc,inv,n);n=acc[inv];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    t=(.72+.35*(d-1)/amp)[:,None]; m=np.clip((n[:,1]-.45+.5*fbm(v*3,2,seed+9))*2.4,0,1)*mossy
    put(mat,v,f,np.c_[(v[:,0]+v[:,2]*.7)/1.9,v[:,1]/1.9],lin(tint)*np.clip(t,.35,1.2),fur=m,n=n)
B=[((-3.15,.15,1.75),(1.0,.62,.75),1,.9),((-2.55,.0,2.6),(.62,.42,.55),2,.8),((-3.5,.9,.7),(.75,1.0,.8),3,.9),((-3.05,.05,.35),(.45,.36,.5),4,.6),((3.35,.1,1.9),(.85,.62,.9),5,.5),((3.45,1.0,.75),(.62,1.45,.75),6,.5),((2.95,-.02,2.75),(.5,.36,.45),7,.6),
 ((2.05,.10,-1.35),(.55,.42,.4),8,.5),((1.35,.05,-1.75),(.42,.3,.35),9,.6),((-2.2,.05,-1.75),(.6,.4,.45),10,.7),((-1.75,-.04,2.95),(.42,.22,.34),12,.6)]
for c,r,s,m in B: rockblob(c,r,s,mossy=m,tint='#a08a92' if s%2 else '#a98d7c')
for i in range(26):
    a=rng.uniform(0,2*math.pi);R_=rng.uniform(1.2,3.0);x,z=R_*math.cos(a)*1.05,R_*math.sin(a)*.95+.3; s=rng.uniform(.02,.055)
    if math.hypot(x-1.3,z-1.15)<.7 or (abs(x+.55)<1.6 and abs(z-.2)<1.2): continue
    rockblob((x,float(floor_h(x,z)[0])+s*.35,z),(s*1.3,s*.75,s),100+i,sub=10,amp=.15,ry=rng.uniform(0,180),mat='stone',tint='#b8a294')
def stalactite(c,L,r,seed,up=False):
    prof=[(r*(1-t)**.8*(1+.10*math.sin(t*19+seed))+.002,-t*L) for t in np.linspace(0,1,46)]
    def fn(v,A_,J):
        t=J/45; k=1+.20*fbm(np.c_[np.cos(A_)*1.4,np.sin(A_)*1.4,t*2.2+seed],3,seed,ridge=True); v[:,0]*=k;v[:,2]*=k; v[:,0]+=.10*r*np.sin(t*4+seed)*3*t; return v
    v,f,uv,n=lathe(prof,40,(0,0,0),fn=fn)
    if up: v[:,1]*=-1;f=f[:,::-1];n[:,1]*=-1
    v+=np.array(c); t=np.clip(np.abs(uv[:,1])/L,0,1)[:,None]
    put('rock',v,f,np.c_[uv[:,0]*max(1,round(r*7)),uv[:,1]/1.6],(lin('#8f7f9e')*(1-t)+lin('#c4a184')*t)*.95,n=n)
S=[(-2.55,3.2,1.0,1.75,.26),(-1.95,3.35,.4,.95,.17),(-1.35,3.5,1.2,1.25,.19),(-.95,3.6,.2,.62,.11),(.15,3.65,.6,.9,.15),(.62,3.62,-.3,.45,.09),(1.35,3.5,1.1,.55,.10),(1.85,3.35,.3,.75,.13),(2.35,3.2,1.0,1.35,.21),(2.75,3.05,.2,.8,.15),(-3.0,2.8,-.3,1.0,.2),(-.35,3.5,-1.4,.8,.16),(1.1,3.4,-1.5,.95,.18),(.45,3.75,1.7,.55,.12),(-1.7,3.5,1.9,.7,.15)]
for i,(x,y_,z,L,r) in enumerate(S): stalactite((x,y_,z),L,r,200+i)
stalactite((2.55,-.05,3.0),.75,.20,301,up=True); stalactite((-2.35,-.05,-1.2),.8,.2,302,up=True)
# ---------------- crystals --------------------------------------------------
def crystal(c,L,r,R,col,seed):
    rg=np.random.default_rng(seed);k=6;a=np.arange(k)*2*math.pi/k+rg.uniform(-.13,.13,k);rr=r*rg.uniform(.85,1.12,k)
    b=np.c_[rr*np.cos(a)*.86,np.zeros(k),rr*np.sin(a)*.86];m=np.c_[rr*np.cos(a),np.full(k,L*.74)+rg.uniform(-.05,.05,k)*L,rr*np.sin(a)];tip=np.array([rg.uniform(-.2,.2)*r,L,rg.uniform(-.2,.2)*r])
    V=[];F=[];X_=[];C=[]
    def quad(ps,h,ed):
        o=len(V);V.extend(ps);X_.extend([(hh,e,seed%7/7,0) for hh,e in zip(h,ed)]);F.extend([(o,o+i,o+i+1) for i in range(1,len(ps)-1)])
    # facets with a centre fan so that the edge glow is a real gradient
    def facet(ps,h):
        ps=[np.array(p) for p in ps];ce=sum(ps)/len(ps);hc=sum(h)/len(h);o=len(V);V.append(ce);X_.append((hc,0,seed%7/7,0));V.extend(ps);X_.extend([(q,1,seed%7/7,0) for q in h]);m_=len(ps);F.extend([(o,o+1+(i+1)%m_,o+1+i) for i in range(m_)])
    for i in range(k):
        j=(i+1)%k; facet([b[i],b[j],m[j],m[i]],[0,0,.74,.74]); facet([m[i],m[j],tip],[.74,.74,1])
    V=np.array(V);F=np.array(F);fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);ctr=V[F].mean(1)-[0,L*.45,0]
    if (fn*ctr).sum()<0:F=F[:,::-1]
    v=V@R.T+np.array(c);put('crystal',v,F,None,lin(col),x=np.array(X_))
def cluster(c,items,col): 
    for i,(dx,dz,L,r,rx,rz,ry) in enumerate(items): crystal((c[0]+dx,c[1],c[2]+dz),L,r,rot(rx,ry,rz),col,int(abs(c[0]*100))+i*3+1)
CY='#35c3ff'
cluster((-2.42,.50,1.72),[(0,0,.98,.155,4,4,10),(.24,.10,.55,.10,14,-24,40),(-.22,.04,.50,.10,4,24,20),(.10,.22,.36,.07,34,-10,5),(-.05,-.2,.62,.10,-20,8,50)],CY)
cluster((-1.72,.08,2.75),[(0,0,.40,.055,4,2,10),(.09,.03,.24,.040,10,-24,40),(-.08,.02,.20,.035,8,26,0)],CY)
cluster((2.86,1.95,.75),[(0,0,.85,.14,18,26,12),(.05,.12,.55,.10,28,58,20),(.10,-.1,.50,.09,8,-8,5),(-.1,.1,.42,.08,55,40,5)],CY)
cluster((-2.75,1.35,-.75),[(0,0,.42,.07,20,-52,12),(.02,.1,.34,.06,30,-78,20),(0,-.08,.28,.05,10,-25,5)],CY)
cluster((1.45,2.92,-.35),[(0,0,.48,.075,10,165,10),(.10,.05,.40,.06,20,195,30),(-.12,.04,.40,.06,20,140,30),(0,.12,.30,.05,40,180,0)],CY)
# ---------------- mushrooms -------------------------------------------------
def mushroom(c,h,r,col,seed,lean=0,ry=0,stemc='#8fb4d8'):
    pr=smoothprof([(0.001,r*.62),(r*.45,r*.56),(r*.86,r*.24),(r,-.02*r),(r*.93,-.07*r),(r*.55,.03*r),(r*.16,.06*r)],44)
    R=rot(lean*.7,ry,0);bend=lambda t:np.array([0,h*t,lean/60*h*t*t])
    def fn(v,A_,J): 
        v[:,1]+=np.where(J>24,.012*r*np.sin(A_*26),0); return v
    top=rot(0,ry,0)@bend(1)+np.array(c);v,f,uv,n=lathe(pr,40,top,R,fn=fn)
    t=np.array([J for _ in range(41) for J in range(44)])/43; cc=lin(col);c2=np.where((t<.56)[:,None],cc*(.65+.7*t[:,None]),np.array(lin('#ffffff'))*.55+cc*.6)
    # raised pale spots as real bumps
    rg=np.random.default_rng(seed);sp=np.zeros(len(v));P0=(v-top)@R
    for _ in range(11):
        a=rg.uniform(0,6.28);q=rg.uniform(.15,.86);p=np.array([math.cos(a)*q*r,np.interp(q,[0,.45,.86,1],[.62,.56,.24,0])*r,math.sin(a)*q*r]);sp=np.maximum(sp,np.clip(1.5-np.linalg.norm(P0-p,axis=1)/(r*rg.uniform(.07,.14)),0,1))
    v=v+n*(sp*r*.03)[:,None];c2=c2*(1-sp[:,None])+np.array([.85,.92,1])*sp[:,None]
    put('mush',v,f,uv,c2,n=n,x=np.c_[np.where(t<.56,.35,1.0)+sp*.5,t,t*0+seed%5,t*0])
    K=12;SG=12;q=np.linspace(0,1,K+1);a=np.linspace(0,2*math.pi,SG+1);Vv=[];
    for aa in a:
        for tt in q: rr=r*(.17+.10*(1-tt)**2+.03*tt**4); Vv.append(rot(0,ry,0)@(bend(tt)+np.array([math.cos(aa)*rr,0,math.sin(aa)*rr]))+np.array(c))
    Vv=np.array(Vv);ff=gridf(SG,K);nn=vn(Vv,ff)
    if (nn[:,[0,2]]*(Vv-np.array(c))[:,[0,2]]).sum()<0: ff=ff[:,::-1]
    tt=np.tile(q,SG+1);put('mush',Vv,ff,None,lin(stemc)*(.15+.6*tt[:,None]**1.5)*.8+lin(col)*.2,n=seam(Vv,vn(Vv,ff),SG,K),x=np.c_[.12+.55*tt**1.5,tt,tt*0,tt*0])
PU='#b04be0';TE='#36d0c8'
for m in [((-2.75,.98,.78),.42,.24,PU,1,8,30),((-3.02,.92,1.12),.24,.14,PU,2,-10,10),((-2.45,.74,.98),.20,.10,PU,3,16,60),((-3.05,1.72,.35),.30,.17,TE,4,14,40),((-2.82,1.62,.5),.16,.08,TE,5,20,70),
 ((1.62,.44,-1.30),.40,.20,PU,6,12,20),((1.95,.46,-1.12),.20,.10,TE,7,-10,0),((1.40,.38,-1.12),.16,.075,TE,8,10,0),((3.22,1.75,1.35),.24,.12,TE,9,-14,-60),((-2.02,.22,2.35),.15,.10,PU,10,8,0),((-1.86,.16,2.52),.11,.07,PU,11,14,20),((-2.30,.33,-1.35),.30,.16,TE,12,10,30),((2.72,.27,2.95),.17,.09,PU,13,12,-40)]: mushroom(*m[:4],m[4],m[5],m[6])
# ---------------- quilt and pillows -----------------------------------------
QC=np.array([-.62,0,.30]);QY=-34;QX,QZ=3.0,2.25;PX,PZ=8,6
nu,nv=PX*18,PZ*18
def quilt(side):
    a,b=np.meshgrid(np.linspace(-.5,.5,nu+1),np.linspace(-.5,.5,nv+1),indexing='ij');a=a.ravel();b=b.ravel()
    l=np.c_[a*QX,a*0,b*QZ];w=l@rot(0,QY,0).T+QC
    puff=(np.abs(np.sin((a+.5)*PX*math.pi))*np.abs(np.sin((b+.5)*PZ*math.pi)))**.38
    wr=fbm(np.c_[w[:,0]*3.2,w[:,2]*1.2,w[:,0]*0],3,71);e=np.minimum(.5-np.abs(a),(.5-np.abs(b))*QZ/QX)*QX
    edge=np.clip(e/.09,0,1); y=floor_h(w[:,0],w[:,2])+.065+.050*puff*np.clip(e/.05,.0,1)+.030*wr*(edge)
    y+=np.clip(fbm(w*1.4,2,72),0,1)*.05*(1-np.clip(e/.35,0,1))
    y=np.where(side>0,y,np.minimum(y-.012,floor_h(w[:,0],w[:,2])+.012)); w[:,1]=y-(1-np.sqrt(1-(1-edge)**2))*.045*(side>0)
    return w,a,b,e,puff
w,a,b,e,puff=quilt(1)
st=np.clip(puff*1.5,0,1)[:,None]; put('quilt',w,gridf(nu,nv,flip=True),np.c_[(a+.5)*PX/6,(b+.5)*PZ/6],np.ones((len(w),3))*(.45+.55*st))
# piping round the edge
bd=np.r_[np.c_[np.linspace(-.5,.5,160),np.full(160,-.5)],np.c_[np.full(120,.5),np.linspace(-.5,.5,120)],np.c_[np.linspace(.5,-.5,160),np.full(160,.5)],np.c_[np.full(120,-.5),np.linspace(.5,-.5,120)]]
l=np.c_[bd[:,0]*QX,bd[:,0]*0,bd[:,1]*QZ]@rot(0,QY,0).T+QC; l[:,1]=floor_h(l[:,0],l[:,2])+.045+.02*fbm(l*1.4+3,2,72)
def tube(path,r,seg=12,closed=False,col='#fff',mat='cloth',uvs=1,fur=None):
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);
    if closed: T_=np.roll(path,-1,0)-np.roll(path,1,0)
    T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;up=np.array([0,1,0.]);S_=np.cross(T_,up);bad=np.linalg.norm(S_,axis=1)<.1;S_[bad]=np.cross(T_[bad],[1,0,0]);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_)
    r=np.broadcast_to(r,(K,));aa=np.linspace(0,2*math.pi,seg+1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v=np.concatenate([path+(S_*math.cos(q)+N_*math.sin(q))*r[:,None] for q in aa]);n=np.concatenate([S_*math.cos(q)+N_*math.sin(q) for q in aa]);f=gridf(seg,K-1)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*n[f[:,0]]).sum()<0:f=f[:,::-1]
    put(mat,v,f,np.c_[np.tile(L*uvs,seg+1),np.repeat(aa/(2*math.pi),K)],lin(col) if isinstance(col,str) else col,n=n); return v
tube(l,.026,10,True,'#8d4f73')
def pillow(c,s,R,col,seed):
    k=54;a,b=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');a=a.ravel();b=b.ravel()
    for sd in (1,-1):
        h=((1-a**2)*(1-b**2)).clip(0)**.42; pin=1-.16*(1-np.abs(b)**2)*np.abs(a)**4; pin2=1-.16*(1-np.abs(a)**2)*np.abs(b)**4
        cr=np.exp(-((1-np.abs(a))**2+(1-np.abs(b))**2)*3);v=np.c_[a*pin*s[0],sd*h*s[1]*(1-.35*np.exp(-(a**2+b**2)*5)*(sd>0)),b*pin2*s[2]]
        rad=np.arctan2(b,a);v[:,1]+=sd*h*.030*fbm(np.c_[np.sin(rad*6+seed)*2,np.hypot(a,b)*1.5,a*0+seed],2,seed)*(1+cr); v[:,1]+=.05*np.hypot(a,b)**4*s[1]
        v=v@R.T+np.array(c);f=gridf(k,k,flip=sd>0);put('cloth',v,f,np.c_[a*s[0]*3,b*s[2]*3],lin(col)*(.8+.2*h[:,None]))
    q=np.linspace(-1,1,40);bd=np.r_[np.c_[q,q*0-1],np.c_[q*0+1,q],np.c_[-q,q*0+1],np.c_[q*0-1,-q]];pa=bd[:,0]*(1-.16*(1-bd[:,1]**2)*np.abs(bd[:,0])**4)*s[0];pb=bd[:,1]*(1-.16*(1-bd[:,0]**2)*np.abs(bd[:,1])**4)*s[2]
    p=np.c_[pa,.05*np.hypot(bd[:,0],bd[:,1])**4*s[1],pb]@R.T+np.array(c);tube(p,.013,8,True,col)
pillow((-1.98,.46,.02),(.56,.20,.40),rot(62,38,8),'#b9b2a6',3)
pillow((.92,.36,-.72),(.52,.19,.40),rot(58,-28,-10),'#8f9b62',8)
# ---------------- fire ring --------------------------------------------------
FC=np.array([1.30,float(floor_h(1.30,1.15)[0]),1.15])
for i in range(11):
    a=i*2*math.pi/11+rng.uniform(-.06,.06);s=rng.uniform(.115,.145);x,z=FC[0]+.50*math.cos(a),FC[2]+.50*math.sin(a);rockblob((x,FC[1]+.055,z),(s*1.15,s*.80,s*.92),400+i,amp=.11,sub=22,ry=-math.degrees(a)+90+rng.uniform(-12,12),tint='#cbbfba',freq=1.0,mat='stone')
def log(p,q,r,seed):
    p=np.array(p,float);q=np.array(q,float);K=26;t=np.linspace(0,1,K);path=p+(q-p)*t[:,None];path[:,1]+=.012*np.sin(t*7+seed)
    dirn=(q-p)/np.linalg.norm(q-p)
    v=tube(path,r*(1+.10*np.sin(t*11+seed)),18,False,np.array([1,.8,.62])*.55,'wood',.9)
    P_=M['wood'][-1];d=fbm(np.c_[P_['uv'][:,1]*14,P_['uv'][:,0]*5,P_['uv'][:,0]*0+seed],3,seed,ridge=True);P_['v']=P_['v']+P_['n']*(d*r*.14)[:,None];P_['c']*=(.7+.4*d)[:,None]
    for e_,s in ((p,-1),(q,1)):
        U_=np.cross(dirn,[0,1,.1]);U_/=np.linalg.norm(U_);W_=np.cross(dirn,U_);kk=24;R_=np.linspace(0,1,8);aa=np.linspace(0,2*math.pi,kk+1);vv=np.concatenate([e_+(U_*math.cos(x_)+W_*math.sin(x_))*(R_*r*1.02)[:,None]+dirn*s*.006 for x_ in aa]);ff=gridf(kk,7);nn=np.tile(dirn*s,(len(vv),1))
        if (np.cross(vv[ff[8,1]]-vv[ff[8,0]],vv[ff[8,2]]-vv[ff[8,0]])@(dirn*s))<0:ff=ff[:,::-1]
        rr=np.tile(R_,kk+1);put('wood',vv,ff,np.c_[rr*.1,rr*.1],(lin('#e0b27a')*(.75+.25*np.sin(rr*26))[:,None]),n=nn)
for i,a in enumerate((20,95,160,235,310)): 
    q=math.radians(a);d=np.array([math.cos(q),0,math.sin(q)]);log(FC+d*.34+[0,.07,0],FC-d*.03+[0,.21+.02*i,0],.045,500+i)
# ---------------- shelf ------------------------------------------------------
SR=rot(0,-34,0);SC=np.array([2.45,0,-.35]);sh=lambda p:np.array(p,float)@SR.T+SC
def plank(p,L,W,H,seed,R=np.eye(3),c=1.):
    nx,ny_=60,24  # rounded box swept along X
    aa=np.linspace(0,2*math.pi,ny_+1);t=np.linspace(-1,1,nx+1);tt,A_=np.meshgrid(t,aa,indexing='ij');tt=tt.ravel();A_=A_.ravel();q=.22
    cy=np.sign(np.sin(A_))*np.abs(np.sin(A_))**q*H/2;cz=np.sign(np.cos(A_))*np.abs(np.cos(A_))**q*W/2
    en=np.clip((1-np.abs(tt))*L/2/.02,0,1)**.5;v=np.c_[tt*L/2,cy*(.72+.28*en),cz*(.92+.08*en)*(1+.045*fbm(np.c_[tt*3.5,np.sign(cz)*3,tt*0+seed],3,seed))]
    v[:,1]+=.010*fbm(np.c_[v[:,0]*2,v[:,2]*9,v[:,0]*0+seed],3,seed+1,ridge=True)+.012*np.sin(tt*2+seed)
    f=gridf(nx,ny_);n=vn(v,f)
    if (n*np.c_[v[:,0]*0,cy,cz]).sum()<0:f=f[:,::-1];n=-n
    n=n.reshape(nx+1,ny_+1,3);m_=n[:,0]+n[:,-1];n[:,0]=m_;n[:,-1]=m_;n=n.reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=v@R.T+np.array(p,float);uv=np.c_[v[:,0]/1.0+seed*.37,(A_/(2*math.pi)*2*(W+H))/1.0+seed*.21]
    put('wood',w@SR.T+SC,f,uv,np.ones((len(v),3))*c,n=n@R.T@SR.T)
    for s in (-1,1):   # end caps
        i=0 if s<0 else nx;ring=w.reshape(nx+1,ny_+1,3)[i];ce=ring.mean(0);vv=np.r_[[ce],ring];ff=np.array([(0,j+1,j+2) for j in range(ny_)]);dd=R@np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@dd<0:ff=ff[:,::-1]
        put('wood',vv@SR.T+SC,ff,np.c_[vv[:,2],vv[:,1]],np.ones((len(vv),3))*.9,n=np.tile(dd@SR.T,(len(vv),1)))
Y1,Y2=.72,1.52
plank((0,Y1,0),2.0,.50,.085,1);plank((.02,Y2,-.05),1.75,.46,.08,2)
for x in(-.80,.82): plank((x,Y1/2,.02),Y1,.17,.10,int(3+x*2),R=rot(0,0,90),c=.8)
for x in(-.62,.68): plank((x,(Y1+Y2)/2,-.12),Y2-Y1,.12,.09,int(7+x*2),R=rot(0,0,90),c=.8)
plank((-.52,Y2-.13,.02),.36,.09,.07,12,R=rot(0,0,48),c=.75)
def jar(p,s,fill,seed,cover='#d9cba8'):
    c=sh(p) if len(p)==3 else np.array(p[:3],float); o=[(.001,0),(.10,0),(.142,.022),(.155,.08),(.155,.19),(.140,.235),(.112,.258),(.112,.29),(.116,.296)]
    pr=smoothprof(np.array(o)*s,60);v,f,uv,n=lathe(pr,56,c);put('glass',v,f,uv,None,n=n)
    top=fill*.235*s;ip=[(.001,.012*s)]+[(max(.001,x-.012*s),min(max(y_,.012*s),top)) for x,y_ in pr if y_<top and x>.02]+[(np.interp(top,pr[pr[:,0]>.1*s][:,1],pr[pr[:,0]>.1*s][:,0])-.012*s,top)]
    ip=np.array(ip);e=ip[-1];ip=np.r_[ip,[[e[0]*.93,top+.0035*s]],[[e[0]*.6,top+.001*s]],[[.001,top]]];v,f,uv,n=lathe(ip,48,c);put('honey',v,f,uv,None,n=n,x=np.c_[(v[:,1]-c[1])/(.24*s),v[:,1]*0,v[:,1]*0,v[:,1]*0])
    cover_(c+[0,.293*s,0],.118*s,seed,cover,s)
def cover_(c,r,seed,col,s):
    pr=smoothprof([(.001,.026*s),(r*.6,.027*s),(r*.98,.012*s),(r*1.06,-.012*s),(r*1.02,-.032*s),(r*1.30,-.062*s),(r*1.46,-.085*s)],40)
    def fn(v,A_,J):
        t=np.clip((J-26)/13,0,1);k=1+.085*t*np.sin(A_*13+seed)+.05*t*np.sin(A_*7+seed*2);v[:,0]*=k;v[:,2]*=k;v[:,1]+=.012*s*t*np.sin(A_*13+seed+1)+.003*s*(1-t)*np.sin(A_*21+seed)*(J>8);return v
    v,f,uv,n=lathe(pr,104,c,fn=fn);put('cloth',v,f,np.c_[(v[:,0]-c[0])*4,(v[:,2]-c[2])*4],lin(col),n=n)
    a=np.linspace(0,2*math.pi,60);tube(np.c_[c[0]+np.cos(a)*r*1.045,c[1]-.028*s+a*0,c[2]+np.sin(a)*r*1.045],.0065*s,8,True,'#8a6238')
def pot(p,s,kind,lid=False,col='#b5623c',world=False):
    c=np.array(p,float) if world else sh(p); K={0:[(.001,0),(.085,0),(.10,.012),(.15,.09),(.165,.17),(.135,.27),(.10,.31),(.098,.335),(.122,.362),(.114,.366),(.088,.34),(.09,.30),(.10,.25)],1:[(.001,0),(.08,0),(.12,.05),(.135,.12),(.118,.18),(.10,.20),(.118,.225),(.110,.23),(.09,.205),(.10,.16)]}[kind]
    pr=smoothprof(np.array(K)*s,90)
    def fn(v,A_,J): k=1+.012*fbm(np.c_[np.cos(A_)*2,np.sin(A_)*2,J*.12],2,int(s*90));v[:,0]*=k;v[:,2]*=k;return v
    v,f,uv,n=lathe(pr,56,c,fn=fn);h=(v[:,1]-c[1])/s;A_=uv[:,0]*2*math.pi;top=max(k[1] for k in K);base=lin(col)*(.85+.25*np.sin(h*90))[:,None]*.95
    bnd=(np.abs(h-top*.50)<.030);zig=np.abs(((A_*18/(2*math.pi))%1)-.5)*2;line=np.abs((h-top*.50)/.030-(zig*1.4-.7))<.32;edge=np.abs(np.abs(h-top*.50)-.034)<.005
    cc=base.copy();cc[bnd]*=.72;cc[(line&bnd)|edge]=lin('#ecc596')
    put('clay',v,f,uv,cc,n=n)
    if lid:
        pl=smoothprof(np.array([(.001,.060),(.018,.058),(.020,.042),(.012,.032),(.06,.024),(.118,.006),(.124,-.004),(.10,-.006),(.001,-.006)])*s,50);v,f,uv,n=lathe(pl,48,c+[0,(top+.002)*s,0]);put('clay',v,f,uv,lin(col)*.9,n=n)
jar((-.66,Y1+.045,.03),.98,.86,1);jar((-.20,Y1+.045,.0),1.28,.92,2);pot((.30,Y1+.045,.02),1.12,0);jar((.68,Y1+.045,.04),.9,.7,9,'#c9b0a0')
jar((-.42,Y2+.042,-.04),1.12,.80,3);pot((.08,Y2+.042,-.05),1.30,0,True,'#c06a42');pot((.52,Y2+.042,-.02),.95,1,col='#a65a3a')
pot((-.42,.02,.18),1.15,1,col='#a9583a');jar((.08,.02,.22),1.30,.9,4)
pot((2.95,.0,2.35),1.9,0,False,'#8f4b33',world=True);cover_(np.array([2.95,.70,2.35]),.21,6,'#c9b594',1.7)
# honey spoon with a slow drip
a_=sh((-.78,Y2+.075,.10));b_=sh((-.30,Y2+.17,.16));tube(np.linspace(a_,b_,24),np.linspace(.013,.017,24),12,False,np.array([1,.85,.7]),'wood',1.)
v,f,n,uv=sphere(a_-[0.045,.004,0],(.075,.036,.055),32,20);put('wood',v,f,np.c_[v[:,0],v[:,2]],np.array([1,.85,.7]),n=n)
v,f,n,uv=sphere(a_-[0.045,-.018,0],(.064,.022,.046),32,20);put('honey',v,f,uv,None,n=n,x=[.95,0,0,0])
dr=lambda x,z,L,r,s:(lambda t:(np.c_[np.full(40,a_[0]+x)+.004*np.sin(t*5+s),a_[1]+.005-t*L,np.full(40,a_[2]+z)],r*(.55-.35*t+np.exp(-((t-.95)/.055)**2)*.75)*np.clip((1.01-t)*60,0,1)**.5))(np.linspace(0,1,40))
for x,z,L,r,s in((-.055,.05,.34,.017,0),(-.09,.03,.17,.013,2),(-.02,.052,.11,.012,4)):
    p,r=dr(x,z,L,r,s);tube(p,np.maximum(r,.0008),14,False,'#ffffff','honey');M['honey'][-1]['x'][:,0]=.9
# the bear's own honey pot, a separate prop
# ---------------- leaves -----------------------------------------------------
def leaf(c,s,yaw,tilt,roll,col,seed,kind=0):
    k,m_=26,12;t=np.linspace(0,1,k+1);u=np.linspace(-1,1,m_+1);T_,U_=np.meshgrid(t,u,indexing='ij');T_=T_.ravel();U_=U_.ravel()
    w=np.sin(np.clip(T_,0,1)*math.pi)**.75*(.36 if kind else .46); lobes=1+(.34*np.abs(np.sin(T_*math.pi*4.2)) -.2 if kind==0 else .05*np.sin(T_*40)); w=w*lobes*(1-.35*T_)
    x=U_*w;y=.16*np.abs(U_)**1.4*w*2+.22*np.sin(T_*2.4+seed)*T_-.030*np.abs(np.sin(T_*22+np.abs(U_)*3))*np.abs(U_)*.4;v=np.c_[x,y,T_]*s
    v=v@rot(tilt,yaw,roll).T;g=floor_h(c[0],c[1])[0];v[:,0]+=c[0];v[:,2]+=c[1];v[:,1]+=g+.018-min(0,v[:,1].min())+(c[2] if len(c)>2 else 0)
    vein=np.clip(1-np.abs(U_)*9,0,1)*.35+np.clip(np.sin(T_*22+np.abs(U_)*3)-.86,0,1)*1.6;put('leaf',v,gridf(k,m_),np.c_[U_,T_],lin(col)*(.75+.35*(1-np.abs(U_))[:,None]+vein[:,None]))
    st=np.c_[np.zeros(8),-.02*np.linspace(0,1,8)**2,-np.linspace(0,.28,8)]*s@rot(tilt,yaw,roll).T;st+=v[m_//2]-0;tube(st,.010*s*1.2,6,False,'#6b4524','leaf')
LC=['#d9772b','#c45a22','#e0a03a','#a8562a','#b8862f','#7d8a35']
pts=[(-1.55,2.25),(-.75,2.55),(.35,2.35),(.72,2.75),(-.15,2.05),(1.95,2.15),(1.75,.35),(2.15,1.45),(.55,1.70),(1.05,2.25),(-2.0,1.55),(-1.25,2.95),(.05,3.1),(2.3,2.55),(1.45,2.85),(.95,.05),(-2.35,.75),(1.55,-.55),(.62,.95)]
for i,(x,z) in enumerate(pts): leaf((x,z),rng.uniform(.14,.24),rng.uniform(0,360),rng.uniform(-14,6),rng.uniform(-22,22),LC[i%6],i,i%2)
out={k:dict(v=np.concatenate([p['v'] for p in L]),n=np.concatenate([p['n'] for p in L]),uv=np.concatenate([p['uv'] for p in L]),c=np.concatenate([p['c'] for p in L]),fur=np.concatenate([p['fur'] for p in L]),x=np.concatenate([p['x'] for p in L]),f=np.concatenate([p['f']+o for p,o in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])])) for k,L in M.items()}
out['_fire']=FC
pickle.dump(out,open('../out/cave.pkl','wb'))
print({k:(len(o['v']),len(o['f'])) for k,o in out.items() if k[0]!='_'},'fire',FC,round(time.time()-t0,1),'s')
