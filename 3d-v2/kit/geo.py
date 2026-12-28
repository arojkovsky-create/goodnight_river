"""Reusable solids for building homes (taken from cave.py and extended): everything lands in M[material]."""
from sculpt import *; from noise import *
import math,pickle
M={}; lin=srgb
FLOOR=[lambda x,z:np.zeros(np.size(x))]      # a home sets FLOOR[0]=its floor height function
def floor_h(x,z): return FLOOR[0](x,z)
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
def tube(path,r,seg=12,closed=False,col='#fff',mat='cloth',uvs=1,fur=None):
    path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);
    if closed: T_=np.roll(path,-1,0)-np.roll(path,1,0)
    T_/=np.linalg.norm(T_,axis=1,keepdims=True)+1e-9;up=np.array([0,1,0.]);S_=np.cross(T_,up);bad=np.linalg.norm(S_,axis=1)<.1;S_[bad]=np.cross(T_[bad],[1,0,0]);S_/=np.linalg.norm(S_,axis=1,keepdims=True);N_=np.cross(S_,T_)
    r=np.broadcast_to(r,(K,));aa=np.linspace(0,2*math.pi,seg+1);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    v=np.concatenate([path+(S_*math.cos(q)+N_*math.sin(q))*r[:,None] for q in aa]);n=np.concatenate([S_*math.cos(q)+N_*math.sin(q) for q in aa]);f=gridf(seg,K-1)
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*n[f[:,0]]).sum()<0:f=f[:,::-1]
    put(mat,v,f,np.c_[np.tile(L*uvs,seg+1),np.repeat(aa/(2*math.pi),K)],lin(col) if isinstance(col,str) else col,n=n); return v
def leaf(c,s,yaw,tilt,roll,col,seed,kind=0,k=26,m_=12,ground=True):
    t=np.linspace(0,1,k+1);u=np.linspace(-1,1,m_+1);T_,U_=np.meshgrid(t,u,indexing='ij');T_=T_.ravel();U_=U_.ravel()
    w=np.sin(np.clip(T_,0,1)*math.pi)**.75*(.36 if kind else .46); lobes=1+(.34*np.abs(np.sin(T_*math.pi*4.2)) -.2 if kind==0 else .05*np.sin(T_*40)); w=w*lobes*(1-.35*T_)
    x=U_*w;y=.16*np.abs(U_)**1.4*w*2+.22*np.sin(T_*2.4+seed)*T_-.030*np.abs(np.sin(T_*22+np.abs(U_)*3))*np.abs(U_)*.4;v=np.c_[x,y,T_]*s
    v=v@rot(tilt,yaw,roll).T;g=floor_h(c[0],c[1])[0] if ground else 0;v[:,0]+=c[0];v[:,2]+=c[1];v[:,1]+=g+.018-min(0,v[:,1].min())+(c[2] if len(c)>2 else 0)
    vein=np.clip(1-np.abs(U_)*9,0,1)*.35+np.clip(np.sin(T_*22+np.abs(U_)*3)-.86,0,1)*1.6;put('leaf',v,gridf(k,m_),np.c_[U_,T_],lin(col)*(.75+.35*(1-np.abs(U_))[:,None]+vein[:,None]))
    st=np.c_[np.zeros(8),-.02*np.linspace(0,1,8)**2,-np.linspace(0,.28,8)]*s@rot(tilt,yaw,roll).T;st+=v[m_//2]-0;tube(st,.010*s*1.2,6,False,'#6b4524','leaf')
def plank(p,L,W,H,seed,R=np.eye(3),c=1.,SR=np.eye(3),SC=np.zeros(3),nx=60,ny_=24,mat='wood'):
      # rounded box swept along X
    aa=np.linspace(0,2*math.pi,ny_+1);t=np.linspace(-1,1,nx+1);tt,A_=np.meshgrid(t,aa,indexing='ij');tt=tt.ravel();A_=A_.ravel();q=.22
    cy=np.sign(np.sin(A_))*np.abs(np.sin(A_))**q*H/2;cz=np.sign(np.cos(A_))*np.abs(np.cos(A_))**q*W/2
    en=np.clip((1-np.abs(tt))*L/2/.02,0,1)**.5;v=np.c_[tt*L/2,cy*(.72+.28*en),cz*(.92+.08*en)*(1+.045*fbm(np.c_[tt*3.5,np.sign(cz)*3,tt*0+seed],3,seed))]
    v[:,1]+=.010*fbm(np.c_[v[:,0]*2,v[:,2]*9,v[:,0]*0+seed],3,seed+1,ridge=True)+.012*np.sin(tt*2+seed)
    f=gridf(nx,ny_);n=vn(v,f)
    if (n*np.c_[v[:,0]*0,cy,cz]).sum()<0:f=f[:,::-1];n=-n
    n=n.reshape(nx+1,ny_+1,3);m_=n[:,0]+n[:,-1];n[:,0]=m_;n[:,-1]=m_;n=n.reshape(-1,3);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=v@R.T+np.array(p,float);uv=np.c_[v[:,0]/1.0+seed*.37,(A_/(2*math.pi)*2*(W+H))/1.0+seed*.21]
    put(mat,w@SR.T+SC,f,uv,np.ones((len(v),3))*np.asarray(c),n=n@R.T@SR.T)
    for s in (-1,1):   # end caps
        i=0 if s<0 else nx;ring=w.reshape(nx+1,ny_+1,3)[i];ce=ring.mean(0);vv=np.r_[[ce],ring];ff=np.array([(0,j+1,j+2) for j in range(ny_)]);dd=R@np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@dd<0:ff=ff[:,::-1]
        put(mat,vv@SR.T+SC,ff,np.c_[vv[:,2],vv[:,1]],np.ones((len(vv),3))*np.asarray(c)*.9,n=np.tile(dd@SR.T,(len(vv),1)))

def weld_normals(v,f):
    key=np.round(v,4);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();n=vn(v,f);acc=np.zeros((inv.max()+1,3));np.add.at(acc,inv,n);n=acc[inv];return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
def spline(P,n):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1))];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
class Roots:
    """Trunks and roots as chains of cones, melted together; bark runs along every chain."""
    def __init__(s): s.cl=Clay();s.ch=[];s.op=[]
    def chain(s,P,n=12,k=.14):   # P rows: x,y,z,r
        Q=spline(P,n);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:3],axis=0),axis=1))]
        for a,b in zip(Q,Q[1:]): s.cl.cone(a[:3],b[:3],max(a[3],.006),max(b[3],.006),k=k,bone='x')
        s.ch.append((Q,L));return s
    def carve(s,c,r,k=.12,**kw): s.op.append((c,r,k,kw));return s
    def mesh(s,lo,hi,h,tris,amp=.05,seed=1,keep=None,smooth=None):
        for c,r,k,kw in s.op: s.cl.ell(c,r,k=k,op=1,**kw)
        A,v,f,n=mesh(s.cl,lo,hi,h=h,tris=tris)
        if keep is not None:                       # drop what the camera never sees
            m=keep(v)[f].all(1);f=f[m];u=np.unique(f);re=np.full(len(v),-1);re[u]=np.arange(len(u));f=re[f];v=v[u];n=n[u]
        D=[];US=[];RI=[]
        for i,(Q,L) in enumerate(s.ch):
            best=np.full(len(v),1e9);u=np.zeros((len(v),4))
            for j in range(len(Q)-1):
                a,b=Q[j],Q[j+1];ab=b[:3]-a[:3];l2=ab@ab;t=np.clip(((v-a[:3])@ab)/l2,0,1);c=a[:3]+ab*t[:,None];r=a[3]+(b[3]-a[3])*t;w=v-c;d=np.linalg.norm(w,axis=1)-r;m=d<best
                ax=ab/math.sqrt(l2);X_=np.cross(ax,[.31,.2,.93]);X_/=np.linalg.norm(X_);Y_=np.cross(ax,X_)
                best[m]=d[m];u[m]=np.c_[w@X_,w@Y_,L[j]+(L[j+1]-L[j])*t,r][m]
            an=np.arctan2(u[:,1],u[:,0]);rr=np.maximum(u[:,3],.05);q=np.c_[np.cos(an)*rr*7,np.sin(an)*rr*7,u[:,2]*1.5+i*7.7]
            tw=fbm(np.c_[u[:,2]*.9,an*0+i*3.1,an*0],2,seed+50+i)
            a2=an+tw*1.2;q=np.c_[np.cos(a2)*rr*8,np.sin(a2)*rr*8,u[:,2]*1.1+i*7.7]
            RI.append(.7*fbm(q,3,seed+i,ridge=True)+.3*fbm(q*[2.3,2.3,1.4],2,seed+80+i,ridge=True));D.append(best);US.append(np.c_[an*np.maximum(rr,.08),u[:,2]+i*.37])
        D=np.array(D);W=np.exp(-(D-D.min(0))/.05);W/=W.sum(0);R=(W*np.array(RI)).sum(0);rad=np.clip(-D.min(0)*0+1,0,1)
        lr=np.array([np.interp(0,[0],[1])]);m_=0 if smooth is None else np.clip(smooth(v,n),0,1);R=R*(1-m_)+m_*(.55*fbm(v*2.6,4,seed+5)+.25*fbm(v*9,2,seed+6,ridge=True)+.1);v=v+n*(R*amp)[:,None];n=vn(v,f)
        if (n*grad(A,v)[0]).sum()<0:f=f[:,::-1];n=-n
        dom=D.argmin(0);t=dom[f];tc=np.where(t[:,1]==t[:,2],t[:,1],t[:,0]);US=np.array(US)
        # one uv chart per chain, vertices are split where two chains meet and at the angular seam
        U3=US[tc[:,None],f];
        for a_ in (1,2):
            per=2*math.pi*np.maximum(.08,np.abs(US[tc[:,None],f][:,:,0]).max(1)/math.pi);dlt=U3[:,a_,0]-U3[:,0,0];U3[:,a_,0]-=np.round(dlt/per)*per
        key=np.c_[f.ravel(),np.round(U3.reshape(-1,2)*200).astype(int)];uq,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
        vi=f.ravel()[idx];return v[vi],inv.reshape(-1,3),n[vi],U3.reshape(-1,2)[idx],R[vi]
def lantern(c,s=1.,hang=False):
    """Little storm lantern: c = centre of its base. The flame itself lives in JS."""
    c=np.array(c,float);IR='#3a3230'
    def lt(p,m,col=IR,seg=36): v,f,uv,n=lathe(np.array(p,float)*s,seg,c);put(m,v,f,uv,lin(col),n=n)
    lt([(.001,0),(.105,0),(.112,.006),(.112,.020),(.100,.028),(.092,.040),(.094,.048),(.001,.050)],'metal')
    lt([(.001,.330),(.098,.330),(.108,.322),(.112,.312),(.108,.306),(.094,.306),(.001,.306)],'metal')
    lt(smoothprof([(.100,.328),(.088,.352),(.050,.385),(.034,.402),(.040,.412),(.034,.424),(.012,.432),(.001,.433)],26),'metal')
    lt([(.082,.050),(.086,.10),(.086,.25),(.082,.306)],'glass','#ffffff')
    lt([(.001,.052),(.026,.052),(.026,.105),(.022,.112),(.001,.113)],'wax','#f3e2bd',20)
    for i in range(4):
        a=i*math.pi/2+math.pi/4;p=np.array([math.cos(a)*.097,0,math.sin(a)*.097]);tube((np.linspace([0,.03,0],[0,.32,0],6)+p)*s+c,.0062*s,8,False,IR,'metal')
        b_=(i+1)*math.pi/2+math.pi/4
        for u,w in ((a,b_),(b_,a)):
            t=np.linspace(0,1,9)[:,None];P=np.array([math.cos(u)*.097,.055,math.sin(u)*.097])*(1-t)+np.array([math.cos(w)*.097,.30,math.sin(w)*.097])*t;tube(P*s+c,.0032*s,6,False,IR,'metal')
    a=np.linspace(0,2*math.pi,40);tube(np.c_[np.cos(a)*.052,.480+np.sin(a)*.052,a*0]*s+c,.0066*s,8,True,IR,'metal')
def flat(L): return {k:np.concatenate([p[k] for p in L]) for k in('v','n','uv','c','fur','x')}
def save(path,**meta):
    out={}
    for k,L in M.items():
        o=flat(L);o['f']=np.concatenate([p['f']+q for p,q in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])]);out[k]=o
    out['_meta']=meta;pickle.dump(out,open(path,'wb'));print({k:(len(o['v']),len(o['f'])) for k,o in out.items() if k!='_meta'})
