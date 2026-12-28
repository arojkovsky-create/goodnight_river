"""Solid forms shared by every set: rocks, boards, tubes, lathed pots, roofs. Parts collect in M by material."""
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
def tube(path,r,seg=12,closed=False,col='#fff',mat='cloth',uvs=1,fur=None):
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);
    if closed: T_=np.roll(path,-1,0)-np.roll(path,1,0)
    T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;up=np.array([0,1,0.]);S_=np.cross(T_,up);bad=np.linalg.norm(S_,axis=1)<.1;S_[bad]=np.cross(T_[bad],[1,0,0]);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_)
    r=np.broadcast_to(r,(K,));aa=np.linspace(0,2*math.pi,seg+1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v=np.concatenate([path+(S_*math.cos(q)+N_*math.sin(q))*r[:,None] for q in aa]);n=np.concatenate([S_*math.cos(q)+N_*math.sin(q) for q in aa]);f=gridf(seg,K-1)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*n[f[:,0]]).sum()<0:f=f[:,::-1]
    put(mat,v,f,np.c_[np.tile(L*uvs,seg+1),np.repeat(aa/(2*math.pi),K)],lin(col) if isinstance(col,str) else col,n=n); return v
LOD=1.
def log(p,q,r,seed):
    p=np.array(p,float);q=np.array(q,float);K=max(7,int(26*LOD));t=np.linspace(0,1,K);path=p+(q-p)*t[:,None];path[:,1]+=.012*np.sin(t*7+seed)
    dirn=(q-p)/np.linalg.norm(q-p)
    v=tube(path,r*(1+.10*np.sin(t*11+seed)),max(8,int(18*LOD)),False,np.array([1,.8,.62])*.55,'wood',.9)
    P_=M['wood'][-1];d=fbm(np.c_[P_['uv'][:,1]*14,P_['uv'][:,0]*5,P_['uv'][:,0]*0+seed],3,seed,ridge=True);P_['v']=P_['v']+P_['n']*(d*r*.14)[:,None];P_['c']*=(.7+.4*d)[:,None]
    for e_,s in ((p,-1),(q,1)):
        U_=np.cross(dirn,[0,1,.1]);U_/=np.linalg.norm(U_);W_=np.cross(dirn,U_);kk=max(8,int(24*LOD));nr=8 if LOD>=1 else 3;R_=np.linspace(0,1,nr);aa=np.linspace(0,2*math.pi,kk+1);vv=np.concatenate([e_+(U_*math.cos(x_)+W_*math.sin(x_))*(R_*r*1.02)[:,None]+dirn*s*.006 for x_ in aa]);ff=gridf(kk,nr-1);nn=np.tile(dirn*s,(len(vv),1))
        if (np.cross(vv[ff[-1,1]]-vv[ff[-1,0]],vv[ff[-1,2]]-vv[ff[-1,0]])@(dirn*s))<0:ff=ff[:,::-1]
        rr=np.tile(R_,kk+1);put('wood',vv,ff,np.c_[rr*.1,rr*.1],(lin('#e0b27a')*(.75+.25*np.sin(rr*26))[:,None]),n=nn)
def plank(p,L,W,H,seed,R=np.eye(3),c=1.,F=(np.eye(3),np.zeros(3)),mat='wood'):
    nx,ny_=(60,24) if LOD>=1 else (14,12)  # rounded box swept along X
    aa=np.linspace(0,2*math.pi,ny_+1);t=np.linspace(-1,1,nx+1);tt,A_=np.meshgrid(t,aa,indexing='ij');tt=tt.ravel();A_=A_.ravel();q=.22
    cy=np.sign(np.sin(A_))*np.abs(np.sin(A_))**q*H/2;cz=np.sign(np.cos(A_))*np.abs(np.cos(A_))**q*W/2
    en=np.clip((1-np.abs(tt))*L/2/.02,0,1)**.5;v=np.c_[tt*L/2,cy*(.72+.28*en),cz*(.92+.08*en)*(1+.045*fbm(np.c_[tt*3.5,np.sign(cz)*3,tt*0+seed],3,seed))]
    v[:,1]+=.010*fbm(np.c_[v[:,0]*2,v[:,2]*9,v[:,0]*0+seed],3,seed+1,ridge=True)+.012*np.sin(tt*2+seed)
    f=gridf(nx,ny_);n=vn(v,f)
    if (n*np.c_[v[:,0]*0,cy,cz]).sum()<0:f=f[:,::-1];n=-n
    n=n.reshape(nx+1,ny_+1,3);m_=n[:,0]+n[:,-1];n[:,0]=m_;n[:,-1]=m_;n=n.reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=v@R.T+np.array(p,float);uv=np.c_[v[:,0]/1.0+seed*.37,(A_/(2*math.pi)*2*(W+H))/1.0+seed*.21]
    put(mat,w@F[0].T+F[1],f,uv,np.ones((len(v),3))*c,n=n@R.T@F[0].T)
    for s in (-1,1):   # end caps
        i=0 if s<0 else nx;ring=w.reshape(nx+1,ny_+1,3)[i];ce=ring.mean(0);vv=np.r_[[ce],ring];ff=np.array([(0,j+1,j+2) for j in range(ny_)]);dd=R@np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@dd<0:ff=ff[:,::-1]
        put(mat,vv@F[0].T+F[1],ff,np.c_[vv[:,2],vv[:,1]],np.ones((len(vv),3))*.9,n=np.tile(dd@F[0].T,(len(vv),1)))
def flush(path,**extra):
    for k,L in M.items():
        for q in L: assert np.isfinite(q['v']).all() and np.isfinite(q['n']).all(),k
    out={k:dict(v=np.concatenate([p['v'] for p in L]),n=np.concatenate([p['n'] for p in L]),uv=np.concatenate([p['uv'] for p in L]),c=np.concatenate([p['c'] for p in L]),fur=np.concatenate([p['fur'] for p in L]),x=np.concatenate([p['x'] for p in L]),f=np.concatenate([p['f']+o for p,o in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])])) for k,L in M.items()}
    out.update(extra);pickle.dump(out,open(path,'wb'));print({k:(len(o['v']),len(o['f'])) for k,o in out.items() if k[0]!='_'},round(time.time()-t0,1),'s');return out
