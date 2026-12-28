"""Building helpers for sets: patches, lathes, tubes, planks, straw beds, leaves, flowers."""
from sculpt import *; from noise import *
import sys,time,pickle
M={}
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
def tube(path,r,seg=12,closed=False,col='#fff',mat='cloth',uvs=1,fur=None):
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);
    if closed: T_=np.roll(path,-1,0)-np.roll(path,1,0)
    T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;up=np.array([0,1,0.]);S_=np.cross(T_,up);bad=np.linalg.norm(S_,axis=1)<.1;S_[bad]=np.cross(T_[bad],[1,0,0]);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_)
    r=np.broadcast_to(r,(K,));aa=np.linspace(0,2*math.pi,seg+1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v=np.concatenate([path+(S_*math.cos(q)+N_*math.sin(q))*r[:,None] for q in aa]);n=np.concatenate([S_*math.cos(q)+N_*math.sin(q) for q in aa]);f=gridf(seg,K-1)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*n[f[:,0]]).sum()<0:f=f[:,::-1]
    put(mat,v,f,np.c_[np.tile(L*uvs,seg+1),np.repeat(aa/(2*math.pi),K)],lin(col) if isinstance(col,str) else col,n=n); return v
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

def grid2(nu,nv):
    a,b=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij');return a.ravel(),b.ravel()
def plank(p,R,L,W,H,seed,c=1.,segs=(26,16),tone=None,wob=1.,mat='wood'):
    """board with soft worn edges: length along local X, width along Z, thickness along Y"""
    nx,ny_=segs;aa=np.linspace(0,2*math.pi,ny_+1);t=np.linspace(-1,1,nx+1);tt,A_=np.meshgrid(t,aa,indexing='ij');tt=tt.ravel();A_=A_.ravel();q=.20;rg=np.random.default_rng(seed)
    cy=np.sign(np.sin(A_))*np.abs(np.sin(A_))**q*H/2;cz=np.sign(np.cos(A_))*np.abs(np.cos(A_))**q*W/2
    en=np.clip((1-np.abs(tt))*L/2/.025,0,1)**.5
    v=np.c_[tt*L/2*(1-.004*np.abs(cz/W)*rg.uniform(0,4)),cy*(.75+.25*en),cz*(.93+.07*en)*(1+wob*.05*fbm(np.c_[tt*L*1.6,np.sign(cz)*3,tt*0+seed],3,seed))]
    v[:,1]+=wob*(.006*fbm(np.c_[v[:,0]*2,v[:,2]*16,v[:,0]*0+seed],3,seed+1,ridge=True)+.010*np.sin(tt*2+seed));v[:,2]+=wob*.008*np.sin(tt*2.3+seed*1.7)
    f=gridf(nx,ny_);n=vn(v,f)
    if (n*np.c_[v[:,0]*0,cy,cz]).sum()<0:f=f[:,::-1];n=-n
    n=n.reshape(nx+1,ny_+1,3);m_=n[:,0]+n[:,-1];n[:,0]=m_;n[:,-1]=m_;n=n.reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    u0=rg.uniform(.04,.30) if L<1.6 else .035;ul=min(.93-u0+.03,L/1.6 if L<1.6 else .93);b=rg.integers(0,3)/3
    fl=1 if rg.random()<.5 else -1;uv=np.c_[u0+(tt*fl*.5+.5)*ul,b+.167+cz/W*.27*fl+cy/H*.02]
    col=np.ones(3)*c*rg.uniform(.80,1.12)*np.array([1,rg.uniform(.94,1.02),rg.uniform(.86,1.02)])
    if tone is not None:col=col*np.array(tone)
    edge=(1-.35*(np.abs(cz/W*2)**14))[:,None]*(1-.25*(1-en))[:,None]
    w=v@R.T+np.array(p,float);put(mat,w,f,uv,col*edge,n=n@R.T)
    for s in(-1,1):
        i=0 if s<0 else nx;ring=w.reshape(nx+1,ny_+1,3)[i];ce=ring.mean(0);vv=np.r_[[ce],ring];ff=np.array([(0,j+1,j+2) for j in range(ny_)]);dd=R@np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@dd<0:ff=ff[:,::-1]
        put(mat,vv,ff,np.c_[.5+(vv[:,2]-ce[2])*.3,b+.167+(vv[:,1]-ce[1])*.3],col*1.15*np.ones((len(vv),1)),n=np.tile(dd,(len(vv),1)))
def beam(a,b,W,H,seed,**k):
    a=np.array(a,float);b=np.array(b,float);x=b-a;L=np.linalg.norm(x);x/=L;up=np.array([0,1,0.]) if abs(x[1])<.95 else np.array([0,0,1.]);z=np.cross(x,up);z/=np.linalg.norm(z);y=np.cross(z,x);plank((a+b)/2,np.stack([x,y,z],1),L,W,H,seed,**k)
def patch(P,mat,col,c0=None,uv=None,nu=6,nv=6,shade=None):
    c=np.broadcast_to(np.asarray(lin(col) if isinstance(col,str) else col,float),(len(P),3)).copy()
    if shade is not None:c*=shade[:,None]
    put(mat,P,gridf(nu,nv),uv,c)
def petal(c,R,s,cup=.5,w=.9,col='#e8a0a0',tip='#f7d0c8',nu=4,nv=4,ruf=.05,seed=0,mat='leaf'):
    u,v=grid2(nu,nv);x=(v-.5)*2;ww=w*np.sin(np.clip(u*.86+.10,0,1)*math.pi)**.55*.5;P=np.c_[x*ww,cup*(u**1.8)*.55+.35*cup*np.abs(x)**2*ww+ruf*np.sin(x*5+seed)*u*u,u*(1-.10*cup)]*s
    cc=lin(col)*(1-u[:,None])+lin(tip)*u[:,None];put(mat,P@R.T+np.array(c,float),gridf(nu,nv),np.c_[u,v],cc*(.62+.38*u[:,None]))
def leafy(c,R,s,col,seed=0,w=.55,fold=.25,mat='leaf'):
    u,v=grid2(5,2);x=(v-.5)*2;ww=w*np.sin(np.clip(u,0,1)**.8*math.pi)**.9*.5+.004;P=np.c_[x*ww,fold*np.abs(x)*ww-.28*u*u+.05*np.sin(u*9+seed)*np.abs(x),u]*s
    put(mat,P@R.T+np.array(c,float),gridf(5,2),np.c_[u,v],lin(col)*(.72+.45*np.abs(x)[:,None]*0+.40*(np.abs(x)<.2)[:,None]+.25*u[:,None]))
def rose(c,d,s,col,tip,seed):
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross([0,1,.01],d);x/=np.linalg.norm(x);y=np.cross(d,x);B=np.stack([x,d,y],1);rg=np.random.default_rng(seed)
    for k,(n_,op,sz,off) in enumerate(((3,1.9,.62,.10),(4,1.35,.80,.05),(5,.85,1.0,.0),(5,.35,1.15,-.04))):
        for i in range(n_):
            a=360*i/n_+k*37+rg.uniform(-8,8);R=B@rot(0,a,0)@rot(-math.degrees(min(1.35,op*.72)),0,0);petal(np.array(c)+d*s*off,R,s*sz*.62,cup=.75-.12*k,w=1.15,col=col,tip=tip,seed=i+k)
def daisy(c,d,s,col,tip,seed,n_=7,mid='#e9a92c'):
    d=np.array(d,float);d/=np.linalg.norm(d);x=np.cross([0,1,.01],d);x/=np.linalg.norm(x);y=np.cross(d,x);B=np.stack([x,d,y],1)
    for i in range(n_): petal(np.array(c),B@rot(0,360*i/n_+seed*13,0)@rot(-14,0,0),s*.5,cup=.45,w=.85,col=col,tip=tip,seed=i+seed)
    v,f,n,uv=sphere((0,0,0),(s*.13,s*.07,s*.13),14,8);put('leaf',v@B.T+np.array(c)+d*s*.03,f,uv,lin(mid),n=n@B.T)
def stem(p,r,col='#5d7d34',seg=6): return tube(p,r,seg,False,col,'leaf')
def save(path,**meta):
    out={k:dict(v=np.concatenate([p['v'] for p in L]),n=np.concatenate([p['n'] for p in L]),uv=np.concatenate([p['uv'] for p in L]),c=np.concatenate([p['c'] for p in L]),fur=np.concatenate([p['fur'] for p in L]),x=np.concatenate([p['x'] for p in L]),f=np.concatenate([p['f']+o for p,o in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])])) for k,L in M.items()}
    print({k:(len(o['v']),len(o['f'])) for k,o in out.items()},sum(len(o['v']) for o in out.values()));out['_meta']=meta;pickle.dump(out,open(path,'wb'))
