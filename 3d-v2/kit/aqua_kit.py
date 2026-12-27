"""Building helpers for the water homes, taken from cave.py so that they can be imported."""
from sculpt import *; from noise import *
import pickle
M={}
lin=srgb
rng=np.random.default_rng(5)
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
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
def stalactite(c,L,r,seed,up=False):
    prof=[(r*(1-t)**.8*(1+.10*math.sin(t*19+seed))+.002,-t*L) for t in np.linspace(0,1,46)]
    def fn(v,A_,J):
        t=J/45; k=1+.20*fbm(np.c_[np.cos(A_)*1.4,np.sin(A_)*1.4,t*2.2+seed],3,seed,ridge=True); v[:,0]*=k;v[:,2]*=k; v[:,0]+=.10*r*np.sin(t*4+seed)*3*t; return v
    v,f,uv,n=lathe(prof,40,(0,0,0),fn=fn)
    if up: v[:,1]*=-1;f=f[:,::-1];n[:,1]*=-1
    v+=np.array(c); t=np.clip(np.abs(uv[:,1])/L,0,1)[:,None]
    put('rock',v,f,np.c_[uv[:,0]*max(1,round(r*7)),uv[:,1]/1.6],(lin('#8f7f9e')*(1-t)+lin('#c4a184')*t)*.95,n=n)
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
def tube(path,r,seg=12,closed=False,col='#fff',mat='cloth',uvs=1,fur=None,up=(0,1,0)):
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);
    if closed: T_=np.roll(path,-1,0)-np.roll(path,1,0)
    T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;up=np.array(up,float);S_=np.cross(T_,up);bad=np.linalg.norm(S_,axis=1)<.1;S_[bad]=np.cross(T_[bad],[1,0,0]);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_)
    r=np.broadcast_to(r,(K,));aa=np.linspace(0,2*math.pi,seg+1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v=np.concatenate([path+(S_*math.cos(q)+N_*math.sin(q))*r[:,None] for q in aa]);n=np.concatenate([S_*math.cos(q)+N_*math.sin(q) for q in aa]);f=gridf(seg,K-1)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*n[f[:,0]]).sum()<0:f=f[:,::-1]
    put(mat,v,f,np.c_[np.tile(L*uvs,seg+1),np.repeat(aa/(2*math.pi),K)],lin(col) if isinstance(col,str) else col,n=n); return v
def pillow(c,s,R,col,seed):
    k=54;a,b=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');a=a.ravel();b=b.ravel()
    for sd in (1,-1):
        h=((1-a**2)*(1-b**2)).clip(0)**.42; pin=1-.16*(1-np.abs(b)**2)*np.abs(a)**4; pin2=1-.16*(1-np.abs(a)**2)*np.abs(b)**4
        cr=np.exp(-((1-np.abs(a))**2+(1-np.abs(b))**2)*3);v=np.c_[a*pin*s[0],sd*h*s[1]*(1-.35*np.exp(-(a**2+b**2)*5)*(sd>0)),b*pin2*s[2]]
        rad=np.arctan2(b,a);v[:,1]+=sd*h*.030*fbm(np.c_[np.sin(rad*6+seed)*2,np.hypot(a,b)*1.5,a*0+seed],2,seed)*(1+cr); v[:,1]+=.05*np.hypot(a,b)**4*s[1]
        v=v@R.T+np.array(c);f=gridf(k,k,flip=sd>0);put('cloth',v,f,np.c_[a*s[0]*3,b*s[2]*3],lin(col)*(.8+.2*h[:,None]))
    q=np.linspace(-1,1,40);bd=np.r_[np.c_[q,q*0-1],np.c_[q*0+1,q],np.c_[-q,q*0+1],np.c_[q*0-1,-q]];pa=bd[:,0]*(1-.16*(1-bd[:,1]**2)*np.abs(bd[:,0])**4)*s[0];pb=bd[:,1]*(1-.16*(1-bd[:,0]**2)*np.abs(bd[:,1])**4)*s[2]
    p=np.c_[pa,.05*np.hypot(bd[:,0],bd[:,1])**4*s[1],pb]@R.T+np.array(c);tube(p,.013,8,True,col)
def plank(p,L,W,H,seed,R=np.eye(3),c=1.,mat='wood',q=.22):
    """rounded, slightly warped board along X, with end caps"""
    nx,ny_=int(max(14,L*40)),24;aa=np.linspace(0,2*math.pi,ny_+1);t=np.linspace(-1,1,nx+1);tt,A_=np.meshgrid(t,aa,indexing='ij');tt=tt.ravel();A_=A_.ravel()
    cy=np.sign(np.sin(A_))*np.abs(np.sin(A_))**q*H/2;cz=np.sign(np.cos(A_))*np.abs(np.cos(A_))**q*W/2;en=np.clip((1-np.abs(tt))*L/2/(H*.25),0,1)**.5
    v=np.c_[tt*L/2,cy*(.72+.28*en),cz*(.92+.08*en)*(1+.03*fbm(np.c_[tt*3.5,np.sign(cz)*3,tt*0+seed],3,seed))];v[:,1]+=H*.10*fbm(np.c_[v[:,0]*2,v[:,2]*9,v[:,0]*0+seed],3,seed+1,ridge=True)
    f=gridf(nx,ny_);n=vn(v,f)
    if (n*np.c_[v[:,0]*0,cy,cz]).sum()<0:f=f[:,::-1];n=-n
    n=n.reshape(nx+1,ny_+1,3);m_=n[:,0]+n[:,-1];n[:,0]=m_;n[:,-1]=m_;n=n.reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=v@R.T+np.array(p,float);uv=np.c_[v[:,0]+seed*.37,(A_/(2*math.pi)*2*(W+H))+seed*.21];col=lin(c) if isinstance(c,str) else np.ones(3)*c
    put(mat,w,f,uv,col,n=n@R.T)
    for s in(-1,1):
        i=0 if s<0 else nx;ring=w.reshape(nx+1,ny_+1,3)[i];ce=ring.mean(0);vv=np.r_[[ce],ring];ff=np.array([(0,j+1,j+2) for j in range(ny_)]);dd=R@np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@dd<0:ff=ff[:,::-1]
        put(mat,vv,ff,np.c_[vv[:,2],vv[:,1]],col*.9,n=np.tile(dd,(len(vv),1)))
def clay_put(mat,c,lo,hi,h,tris,base='#ffffff',colf=None,fur=None,x=None,uvs=1.,post=None):
    """marching-cubes clay straight into the set"""
    A,v,f,n=mesh(c,lo,hi,h=h,tris=tris);bn=[dict(name='r',head=(0,0,0))]
    for q in c.p:q['bone']='r'
    C=attributes(c,A,v,f,n,bn,base=base,smooth=0,flowsm=0)['C']
    if colf is not None:C=C*colf(v,n)
    if post is not None:v=post(v);n=vn(v,f)
    put(mat,v,f,np.c_[(v[:,0]+v[:,2]*.7)*uvs,v[:,1]*uvs],C,n=n,x=x(v) if callable(x) else x);return v
def ribbon(path,width,col,mat='kelp',seed=0,ruf=.35,seg=6,yaw=0,phase=0,twist=0.,xs=None):
    """a soft ruffled blade along a path; _extra = height 0..1, phase, side, kind"""
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;s=np.linspace(0,1,K);u=np.linspace(-1,1,seg+1)
    an=yaw+twist*s;S_=np.c_[np.cos(an),an*0,np.sin(an)];S_-=T_*(S_*T_).sum(1,keepdims=True);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_);w=np.broadcast_to(width,(K,))
    U_,I=np.meshgrid(u,np.arange(K),indexing='ij');U_=U_.ravel();I=I.ravel();L=np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
    v=path[I]+S_[I]*(U_*w[I])[:,None]+N_[I]*(ruf*w[I]*np.abs(U_)**1.5*np.sin(s[I]*L*9/np.maximum(w.max()*6,.2)+U_*1.2+seed)+.25*w[I]*(1-U_**2))[:,None]
    f=gridf(seg,K-1);c=(lin(col) if isinstance(col,str) else col[I])*(.62+.5*s[I][:,None])*(1+.55*np.exp(-(U_/.10)**2))[:,None]*(.9+.2*np.abs(U_))[:,None]
    put(mat,v,f,np.c_[U_,s[I]*L],c,x=np.c_[s[I] if xs is None else xs[I],np.full(len(v),phase%1),np.abs(U_),np.zeros(len(v))])
def save(name,lights,strength,**kw):
    out={k:dict(v=np.concatenate([p['v'] for p in L]),n=np.concatenate([p['n'] for p in L]),uv=np.concatenate([p['uv'] for p in L]),c=np.concatenate([p['c'] for p in L]),fur=np.concatenate([p['fur'] for p in L]),x=np.concatenate([p['x'] for p in L]),f=np.concatenate([p['f']+o for p,o in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])])) for k,L in M.items()}
    pickle.dump(dict(set=out,lights=lights,strength=strength,**kw),open(f'../out/{name}.pkl','wb'));print({k:(len(o['v']),len(o['f'])) for k,o in out.items()})
# ---------------- transforms ------------------------------------------------
def mark(): return {k:len(x) for k,x in M.items()}
def place(m,t=(0,0,0),R=np.eye(3),s=1.):
    """move everything added since mark()"""
    for k,L in M.items():
        for p in L[m.get(k,0):]: p['v']=(p['v']*s)@R.T+np.array(t,float);p['n']=p['n']@R.T
def ball(mat,c,r,col,seg=20,rings=14,x=None,R=(0,0,0)):
    v,f,n,uv=sphere(c,r,seg,rings,*R);f=f if (np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])*n[f[:,0]]).sum()>0 else f[:,::-1];put(mat,v,f,uv,lin(col) if isinstance(col,str) else col,n=n,x=x)
# ---------------- sea things ------------------------------------------------
def coral(c,size,col,seed,depth=4,planar=.35,r=.055,yaw=0,spread=38,h=.017,tip='#ffd9c0',trunk=.30,tris=9000,mat='coral',up=.55):
    """one branching coral: clay cones grown recursively, knobbly, pale at the tips"""
    g=np.random.default_rng(seed);k=Clay();ends=[]
    def grow(p,d,L,rr,n):
        q=p+d*L;k.cone(p,q,rr,rr*.80,k=rr*.7)
        if n==0: k.ell(q,(rr*.98,)*3,k=rr*.5);ends.append(q);return
        m=2 if g.random()<.72 else 3;base=g.uniform(-1,1)
        for i in range(m):
            a=math.radians(spread)*((i-(m-1)/2)*(2/(m-1))*.75+g.uniform(-.25,.25));b=g.uniform(-1,1)*planar
            s=np.cross(d,[0,0,1.]);s/=np.linalg.norm(s)+1e-9;e=d*math.cos(a)+s*math.sin(a)+np.array([0,0,b]);e[1]+=up*.35;e/=np.linalg.norm(e);grow(q,e,L*g.uniform(.68,.92),rr*.84,n-1)
    grow(np.array([0,-.05,0.]),np.array([g.uniform(-.1,.1),1,0.]),trunk,r,depth)
    P=np.array([q['c'] for q in k.p]+ends);lo=P.min(0)-r*1.6;hi=P.max(0)+r*1.6;m=mark();E=np.array(ends);H=hi[1]
    def cf(v,n):
        d=np.min(np.linalg.norm(v[:,None]-E[None],axis=2),axis=1);t=(1-sm(d/(r*2.2)))[:,None]*.42;b=fbm(v*26,2,seed);return (.50+.55*np.clip(v[:,1:2]/H,0,1))*(1+.22*b[:,None])*(1-t)+t*lin(tip)/np.maximum(lin(col),.05)
    clay_put(mat,k,lo,hi,h,tris,base=col,colf=cf,post=lambda v:v+vn_noise(v,seed,r*.16),x=lambda v:np.c_[np.clip(v[:,1]/H,0,1),v[:,0]*0+seed%7/7,v[:,0]*0,v[:,0]*0]);place(m,c,rot(0,yaw,0),size)
def vn_noise(v,seed,a): return np.c_[noise(v*24,seed),noise(v*24+7,seed),noise(v*24+13,seed)]*a
def starfish(t,R,s,col,seed,dots='#ffd9a0'):
    k=Clay();g=np.random.default_rng(seed)
    for i in range(5):
        a=i*2*math.pi/5+g.uniform(-.08,.08);L=1*g.uniform(.92,1.06);d=np.array([math.cos(a),0,math.sin(a)]);b=np.array([math.cos(a+.25*g.uniform(-1,1)),0,math.sin(a+.25*g.uniform(-1,1))]);k.cone((0,.06,0),d*.55+[0,.05,0],.27,.19,k=.16);k.cone(d*.55+[0,.05,0],d*.55+b*L*.45+[0,.03,0],.185,.085,k=.05)
    for i in range(5):
        a=i*2*math.pi/5
        for j in range(7):
            for q in(-1,1,0):
                p=np.array([math.cos(a),0,math.sin(a)])*(.16+j*.12)+np.array([-math.sin(a),0,math.cos(a)])*q*.10*(1-j/8);k.ell(p+[0,.30-.030*j-abs(q)*.03,0],(.028,.035,.028),k=.02,col=dots)
    m=mark();clay_put('coral',k,(-1.25,-.35,-1.25),(1.25,.55,1.25),.026,7000,base=col,colf=lambda v,n:(.8+.25*fbm(v*8,2,seed))[:,None]);place(m,t,R,s)
def scallop(t,R,s,col,col2,seed=0):
    nu,nv=66,26;a=np.linspace(-1.12,1.12,nu+1);q=np.linspace(0,1,nv+1);A_,Q=np.meshgrid(a,q,indexing='ij');A_=A_.ravel();Q=Q.ravel();rb=np.cos(A_*13)*.5+.5;edge=1-.045*(1-rb)*Q**2
    m=mark()
    for sd in(1,-1):
        h=np.sin(np.clip(Q,0,1)*math.pi)**.6*.30*np.cos(A_*1.2)**.6*sd+sd*.035*rb*Q*(1-Q**8);v=np.c_[np.sin(A_)*Q*edge,h*(1 if sd>0 else .2),np.cos(A_)*Q*edge];f=gridf(nu,nv,flip=False);n=vn(v,f)
        if n[:,1].sum()*sd<0:f=f[:,::-1];n=-n
        c=lin(col)*(1-Q[:,None])+lin(col2)*Q[:,None];c=c*(.70+.35*rb)[:,None]*(1+.25*np.sin(Q*34)*.5)[:,None];put('shell',v,f,None,c,n=n)
    ball('shell',(0,.02,-.02),(.24,.08,.09),col,16,10);place(m,t,R,s)
def conch(t,R,s,col,col2,turns=4.2,flat=.0):
    K=220;u=np.linspace(0,1,K);a=u*turns*2*math.pi;gr=np.exp((u-1)*2.9);p=np.c_[np.cos(a)*gr*.42,(1-gr)*(1.15-flat),np.sin(a)*gr*.42];m=mark();tube(p,np.maximum(gr*.36,.004)*(1+.05*np.sin(a*5)),20,False,lin(col)*(1-u[:,None])+lin(col2)*u[:,None] if 0 else col,'shell');q=M['shell'][-1];t_=np.tile(u,21)[:,None];q['c']=(lin(col2)*(1-t_)+lin(col)*t_)*(.8+.25*np.sin(np.tile(a,21)*7)[:,None]);place(m,t,R,s)
def anemone(c,h,r,col,glow,seed,n=26,L=.42):
    g=np.random.default_rng(seed);pr=smoothprof([(r*1.05,-.05),(r*.92,h*.25),(r*.78,h*.6),(r*.86,h*.88),(r*.72,h*1.0),(r*.35,h*.985),(.001,h*.97)],40);sp=[(g.uniform(0,6.28),g.uniform(.12,.85)) for _ in range(26)]
    v,f,uv,nn=lathe(pr,40,(0,0,0),fn=lambda v,A_,J:v*np.c_[1+.05*np.sin(A_*7),A_*0+1,1+.05*np.sin(A_*7)]);d=np.zeros(len(v))
    for a,y in sp:
        p=np.array([math.cos(a)*r*.86,y*h,math.sin(a)*r*.86]);d=np.maximum(d,np.clip(1.6-np.linalg.norm(v-p,axis=1)/(r*.10),0,1))
    v=v+nn*(d*r*.03)[:,None];m=mark();y=np.clip(v[:,1:2]/h,0,1);put('coral',v,f,uv,lin(col)*(.45+.6*y)*(1-d[:,None])+lin(glow)*d[:,None],n=nn,x=np.c_[v[:,0]*0,v[:,0]*0,d*.8,v[:,0]*0])
    for i in range(n):
        a=i*2.39996;q=math.sqrt((i+.5)/n);e=np.array([math.cos(a),0,math.sin(a)]);t=np.linspace(0,1,18)[:,None];l=L*(1-.35*(1-q))*g.uniform(.85,1.1);p=e*q*r*.62+[0,h*.97,0]+e*l*(t**1.15)*(.25+.75*q)+np.array([0,1,0])*l*(t*(1.05-.55*q)-.55*q*t**2.5)+np.c_[np.sin(t*5+i)*.02,t*0,np.cos(t*5+i)*.02];w=r*.085*(1-.55*t[:,0])+r*.055*np.exp(-((t[:,0]-.97)/.05)**2);w[-1]*=.35
        k0=len(M.get('tent',[]));tube(p,w,9,False,glow,'tent');P_=M['tent'][-1];tt=np.tile(t[:,0],10);P_['x']=np.c_[tt,tt*0+(i*.37)%1,tt*0,tt*0];P_['c']=P_['c']*(.35+.75*tt[:,None])
    place(m,c)
def kelp(c,H,w,col,seed,lean=(0,0),wav=.10,K=46,mat='kelp'):
    g=np.random.default_rng(seed);t=np.linspace(0,1,K);p=np.c_[c[0]+lean[0]*t**1.5+wav*np.sin(t*7+seed)*t,c[1]+H*t,c[2]+lean[1]*t**1.5+wav*.6*np.cos(t*6+seed*2)*t];W=w*np.sin(np.clip(t*.93+.05,0,1)*math.pi)**.55*(1-.35*t);ribbon(p,W,col,mat,seed,yaw=g.uniform(-.7,.7),phase=g.random(),twist=g.uniform(-1.6,1.6))
def quiltbox(c,yaw,LX,LZ,Hh,col,dia=.21,r=.13,mat='quilt',puff=.040):
    """tufted quilt that hangs over a mattress"""
    nu,nv=170,130;A,B=LX/2,LZ/2;su=np.linspace(-(A+Hh*.86),A+Hh*.86,nu+1);sv=np.linspace(-(B+Hh*.86),B+Hh*.86,nv+1)
    def prof(s,W):
        a=np.abs(s);fl=W-r;q=np.clip((a-fl)/(r*math.pi/2),0,1)*math.pi/2;x=np.minimum(a,fl)+np.sin(q)*r;d=(1-np.cos(q))*r+np.maximum(a-fl-r*math.pi/2,0);return np.sign(s)*x,d
    U_,V=np.meshgrid(su,sv,indexing='ij');U_=U_.ravel();V=V.ravel();x,dx=prof(U_,A);z,dz=prof(V,B);d=(dx**4+dz**4)**.25;pf=(np.abs(np.sin((U_+V)/dia*math.pi/1.414))*np.abs(np.sin((U_-V)/dia*math.pi/1.414)))**.42
    hang=np.clip(d-r,0,None);v=np.c_[x*(1+.10*hang/Hh*(1+.6*np.sin(V*9))),Hh-d,z*(1+.10*hang/Hh*(1+.6*np.sin(U_*9)))];f=gridf(nu,nv,flip=True);n=vn(v,f)
    if n[:,1].sum()<0:f=f[:,::-1];n=-n
    v=v+n*(pf*puff+.022*fbm(v*3,3,7))[:,None];v[:,1]=np.maximum(v[:,1],.015);co=lin(col[0])*(1-pf[:,None])+lin(col[1])*pf[:,None];co=co*(1+.18*fbm(v*2.2,2,3))[:,None]
    m=mark();put(mat,v,f,np.c_[U_,V],co);place(m,c,rot(0,yaw,0))

class Stick:
    """drop decorations on the rock where a screen point (u,v) of the wide camera hits it"""
    def __init__(s,cam,to,w,hh,mats=('rock',)):
        s.c=np.array(cam,float);f=np.array(to,float)-s.c;s.d=np.linalg.norm(f);s.f=f/s.d;s.r=np.cross(s.f,[0,1,0]);s.r/=np.linalg.norm(s.r);s.u=np.cross(s.r,s.f);s.w=w;s.h=hh
        T=np.concatenate([p['v'][p['f']] for m in mats for p in M[m]]);s.a=T[:,0];s.e1=T[:,1]-T[:,0];s.e2=T[:,2]-T[:,0]
    def __call__(s,u,v,spin=0,lift=0.):
        D=s.f*s.d+s.r*u*s.w+s.u*v*s.h;D/=np.linalg.norm(D);h=np.cross(D,s.e2);a=(s.e1*h).sum(1);a=np.where(np.abs(a)<1e-12,1e-12,a);q=s.c-s.a;U=(q*h).sum(1)/a;k=np.cross(q,s.e1);V=(k@D)/a;t=(s.e2*k).sum(1)/a;ok=(U>=0)&(V>=0)&(U+V<=1)&(t>.1);i=np.where(ok,t,1e9).argmin();P=s.c+D*t[i]
        near=np.argsort(np.linalg.norm(s.a-P,axis=1))[:60];n=np.cross(s.e1[near],s.e2[near]).sum(0);n/=np.linalg.norm(n);n=n if n@D<0 else -n;n=n-D*.6;n/=np.linalg.norm(n)
        x=np.cross([0,1,0],n);x/=np.linalg.norm(x)+1e-9;z=np.cross(x,n);R=np.stack([x,n,z],1);return P+n*lift,R@rot(0,spin,0)
