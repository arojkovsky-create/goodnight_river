"""Sculpting kit: signed-distance clay -> smooth skinned mesh -> GLB.
Units: metres, Y up, the character faces +Z. 'L' is +X."""
import numpy as np, json, struct, math
from numba import njit, prange
from skimage.measure import marching_cubes
import fast_simplification as fs

def rot(rx=0,ry=0,rz=0):
    rx,ry,rz=[math.radians(a) for a in (rx,ry,rz)]
    X=np.array([[1,0,0],[0,math.cos(rx),-math.sin(rx)],[0,math.sin(rx),math.cos(rx)]])
    Y=np.array([[math.cos(ry),0,math.sin(ry)],[0,1,0],[-math.sin(ry),0,math.cos(ry)]])
    Z=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]])
    return Y@X@Z
def srgb(h):
    c=np.array([int(h[i:i+2],16)/255 for i in (1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)

class Clay:
    def __init__(s,origin=(0,0,0)): s.p=[]; s.paint_=[]; s.o=np.array(origin,float)
    def _add(s,**k): s.p.append(k)
    def ell(s,c,r,k=.05,bone=None,col=None,fur=None,rx=0,ry=0,rz=0,op=0,m=False,flow=None):
        c=np.array(c,float)+s.o
        s._add(t=0,c=c,r=np.array(r,float),R=rot(rx,ry,rz),k=k,bone=bone,col=col,fur=fur,op=op,flow=flow)
        if m: s._add(t=0,c=c*[-1,1,1],r=np.array(r,float),R=rot(rx,-ry,-rz),k=k,bone=mir(bone),col=col,fur=fur,op=op,flow=mirv(flow))
        return s
    def cone(s,a,b,ra,rb,k=.05,bone=None,col=None,fur=None,op=0,m=False,flow=None):
        a=np.array(a,float)+s.o; b=np.array(b,float)+s.o
        for i in range(2 if m else 1):
            f=np.array([-1,1,1]) if i else np.ones(3)
            s._add(t=1,c=a*f,b=b*f,r=np.array([ra,rb,0]),R=np.eye(3),k=k,bone=mir(bone) if i else bone,col=col,fur=fur,op=op,flow=mirv(flow) if i else flow)
        return s
    def paint(s,c,r,col=None,fur=None,soft=.35,rx=0,ry=0,rz=0,m=False,amt=1.,flow=None,nrm=None):
        c=np.array(c,float)+s.o
        for i in range(2 if m else 1):
            f=np.array([-1,1,1]) if i else np.ones(3)
            s.paint_.append(dict(c=c*f,r=np.array(r,float),R=rot(rx,-ry if i else ry,-rz if i else rz),col=None if col is None else srgb(col),fur=fur,soft=soft,amt=amt,flow=mirv(flow) if i else flow,nrm=mirv(nrm) if i else nrm))
        return s
    def arrays(s,only=None):
        P=[p for p in s.p]
        n=len(P); A=np.zeros((n,20))
        for i,p in enumerate(P):
            A[i,0]=p['t'];A[i,1]=p['op'];A[i,2]=p['k'];A[i,3:6]=p['c'];A[i,6:9]=p['r']
            A[i,9:18]=(p['R'].T).ravel()
            if p['t']==1: A[i,9:12]=p['b']
        return A
def mir(b):
    if b and b.endswith('L'): return b[:-1]+'R'
    return b
def mirv(v): return None if v is None else np.array(v,float)*[-1,1,1]

@njit(fastmath=True,inline='always')
def prim(A,i,x,y,z):
    px=x-A[i,3];py=y-A[i,4];pz=z-A[i,5]
    if A[i,0]==0:
        qx=A[i,9]*px+A[i,10]*py+A[i,11]*pz;qy=A[i,12]*px+A[i,13]*py+A[i,14]*pz;qz=A[i,15]*px+A[i,16]*py+A[i,17]*pz
        a=A[i,6];b=A[i,7];c=A[i,8]
        k0=math.sqrt((qx/a)**2+(qy/b)**2+(qz/c)**2);k1=math.sqrt((qx/a/a)**2+(qy/b/b)**2+(qz/c/c)**2)
        if k1<1e-9: return -min(a,b,c)
        return k0*(k0-1)/k1
    bx=A[i,9]-A[i,3];by=A[i,10]-A[i,4];bz=A[i,11]-A[i,5]
    l2=bx*bx+by*by+bz*bz; h=min(1.,max(0.,(px*bx+py*by+pz*bz)/l2))
    dx=px-bx*h;dy=py-by*h;dz=pz-bz*h
    h2=h*h*(3-2*h)*.5+h*.5
    return math.sqrt(dx*dx+dy*dy+dz*dz)-(A[i,6]+(A[i,7]-A[i,6])*h2)
@njit(fastmath=True,inline='always')
def field(A,x,y,z):
    d=1e3
    for i in range(A.shape[0]):
        e=prim(A,i,x,y,z);k=A[i,2]
        if A[i,1]==0:
            h=max(k-abs(d-e),0.)/k; d=min(d,e)-h*h*h*k/6
        else:
            e=-e; h=max(k-abs(d-e),0.)/k; d=max(d,e)+h*h*h*k/6
    return d
@njit(parallel=True,fastmath=True)
def grid(A,o,h,nx,ny,nz):
    g=np.empty((nx,ny,nz),np.float32)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): g[i,j,k]=field(A,o[0]+i*h,o[1]+j*h,o[2]+k*h)
    return g
@njit(parallel=True,fastmath=True)
def evalp(A,P):
    r=np.empty(len(P))
    for i in prange(len(P)): r[i]=field(A,P[i,0],P[i,1],P[i,2])
    return r
@njit(parallel=True,fastmath=True)
def primd(A,P):
    r=np.empty((len(P),A.shape[0]))
    for i in prange(len(P)):
        for j in range(A.shape[0]): r[i,j]=prim(A,j,P[i,0],P[i,1],P[i,2])
    return r
def grad(A,P,e=.004):
    g=np.empty_like(P)
    for a in range(3):
        d=np.zeros(3);d[a]=e; g[:,a]=evalp(A,P+d)-evalp(A,P-d)
    return g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-9), 0

def mesh(cl,lo,hi,h=.012,tris=20000):
    A=cl.arrays(); lo=np.array(lo,float);n=np.ceil((np.array(hi)-lo)/h).astype(int)+1
    g=grid(A,lo,h,*n); v,f,_,_=marching_cubes(g,0,spacing=(h,)*3); v=v+lo
    f=f[:,::-1]
    if len(f)>tris: v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),1-tris/len(f),agg=3)
    v=v.astype(float)
    for _ in range(3):
        nn,_=grad(A,v); v-=nn*np.clip(evalp(A,v),-h,h)[:,None]*.9
    nn,_=grad(A,v)
    # orientation check
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn*nn[f[:,0]]).sum()<0: f=f[:,::-1]
    return A,v,f,nn

def lap(f,n,X,it,lam=.5):
    e=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]])
    from scipy.sparse import coo_matrix,diags
    M=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)).tocsr(); M=diags(1/np.maximum(M.sum(1).A1,1))@M
    for _ in range(it): X=X*(1-lam)+lam*(M@X)
    return X

def attributes(cl,A,v,f,n,bones,base='#7a4a28',sig=.05,csig=.02,smooth=6,flowdef=(0,-1,0),flowsm=12,ao=.25):
    D=primd(A,v); add=np.array([p['op']==0 for p in cl.p]); D[:,~add]=1e3
    names=[b['name'] for b in bones]
    dm=D.min(1,keepdims=True)
    W=np.zeros((len(v),len(bones))); w=np.exp(-(D-dm)/sig); wc=np.exp(-(D-dm)/csig)
    base=srgb(base); C=np.zeros((len(v),3));F=np.zeros(len(v)); FL=np.zeros((len(v),3))
    for i,p in enumerate(cl.p):
        if p['op']: continue
        W[:,names.index(p['bone'])]+=w[:,i]
        c=base if p['col'] is None else srgb(p['col'])
        C+=wc[:,i:i+1]*c; F+=wc[:,i]*(1 if p['fur'] is None else p['fur'])
        FL+=w[:,i:i+1]*np.array(flowdef if p['flow'] is None else p['flow'],float)
    s=wc.sum(1); C/=s[:,None]; F/=s; W/=W.sum(1,keepdims=True)
    for q in cl.paint_:
        l=(v-q['c'])@q['R']/q['r']; d=np.linalg.norm(l,axis=1); a=np.clip((1+q['soft']-d)/(2*q['soft']),0,1); a=a*a*(3-2*a)*q['amt']
        if q['nrm'] is not None: a=a*np.clip((n@(np.array(q['nrm'],float)/np.linalg.norm(q['nrm'])))*2.5-.2,0,1)
        if q['col'] is not None: C+= (q['col']-C)*a[:,None]
        if q['fur'] is not None: F+=(q['fur']-F)*a
        if q['flow'] is not None: FL+=(np.array(q['flow'],float)-FL)*a[:,None]
    if smooth: W=lap(f,len(v),W,smooth)
    FL=lap(f,len(v),FL,flowsm); FL-=n*(FL*n).sum(1,keepdims=True); FL/=np.linalg.norm(FL,axis=1,keepdims=True)+1e-6
    occ=np.zeros(len(v))
    for t in (.02,.05,.1,.18): occ+=np.clip(t-evalp(A,v+n*t),0,None)/t
    AO=np.clip(1-occ*ao,0.25,1); AO=lap(f,len(v),AO,2)
    return dict(W=W,C=C,F=F,FL=FL,AO=AO)

# ---------- small solid helpers -------------------------------------------
def sphere(c,r,seg=32,rings=20,rx=0,ry=0,rz=0,phi=(0,math.pi)):
    P=[];U=[]
    for j in range(rings+1):
        th=phi[0]+(phi[1]-phi[0])*j/rings
        for i in range(seg+1):
            a=2*math.pi*i/seg; P.append((math.sin(th)*math.cos(a),math.cos(th),math.sin(th)*math.sin(a)));U.append((i/seg,j/rings))
    P=np.array(P); f=[]
    for j in range(rings):
        for i in range(seg):
            a=j*(seg+1)+i; f+=[(a,a+1,a+seg+1),(a+1,a+seg+2,a+seg+1)]
    r=np.array(r)*np.ones(3); R=rot(rx,ry,rz); N=P/r; N/=np.linalg.norm(N,axis=1,keepdims=True)
    return (P*r)@R.T+np.array(c),np.array(f),N@R.T,np.array(U)
def claw(a,d,up,L,r,seg=10,rings=8,curl=.5):
    a=np.array(a,float);d=np.array(d,float);d/=np.linalg.norm(d);up=np.array(up,float);up-=d*(up@d);up/=np.linalg.norm(up);s=np.cross(d,up)
    P=[];N=[];f=[]
    for j in range(rings+1):
        t=j/rings; c=a+d*L*t*(1-.15*t)-up*L*curl*t*t; rr=r*(1-t)**.7
        for i in range(seg):
            q=2*math.pi*i/seg; o=up*math.cos(q)*1.25+s*math.sin(q)*.8; P.append(c+o*rr);N.append(o+d*.4)
    for j in range(rings):
        for i in range(seg):
            A_=j*seg+i;B=j*seg+(i+1)%seg; f+=[(A_,B,A_+seg),(B,B+seg,A_+seg)]
    P=np.array(P);f=np.array(f);N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True)
    fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]])
    if (fn*N[f[:,0]]).sum()<0: f=f[:,::-1]
    return P,f,N

# ---------- GLB writer -----------------------------------------------------
class Glb:
    def __init__(s): s.b=bytearray(); s.acc=[];s.bv=[];s.mesh=[];s.nodes=[];s.mats=[];s.skins=[];s.scene=[]
    def _a(s,x,ct,ty,norm=False,target=34962,mm=False):
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); by=x.tobytes(); s.b+=by; s.bv.append(dict(buffer=0,byteOffset=o,byteLength=len(by),**({'target':target} if target else {})))
        a=dict(bufferView=len(s.bv)-1,componentType=ct,count=len(x),type=ty)
        if norm:a['normalized']=True
        if mm:a['min']=x.min(0).tolist();a['max']=x.max(0).tolist()
        s.acc.append(a); return len(s.acc)-1
    def skeleton(s,bones):
        s.bones=bones; base=len(s.nodes); idx={b['name']:base+i for i,b in enumerate(bones)}; H={b['name']:np.array(b['head'],float) for b in bones}
        for b in bones:
            p=b.get('parent'); t=H[b['name']]-(H[p] if p else 0); s.nodes.append(dict(name=b['name'],translation=np.asarray(t,float).tolist()))
        for b in bones:
            if b.get('parent'): s.nodes[idx[b['parent']]].setdefault('children',[]).append(idx[b['name']])
            else: s.scene.append(idx[b['name']])
        ib=np.zeros((len(bones),16),np.float32)
        for i,b in enumerate(bones): M=np.eye(4);M[:3,3]=-H[b['name']]; ib[i]=M.T.ravel()
        s.skins.append(dict(inverseBindMatrices=s._a(ib,5126,'MAT4',target=None),joints=[idx[b['name']] for b in bones])); s.bi={b['name']:i for i,b in enumerate(bones)}
    def add(s,name,v,f,n,W=None,bone=None,C=None,AO=None,FL=None,F=None,uv=None,extra=None):
        at=dict(POSITION=s._a(v.astype(np.float32),5126,'VEC3',mm=True),NORMAL=s._a(n.astype(np.float32),5126,'VEC3'))
        if C is not None:
            c=np.c_[C,np.ones(len(v)) if AO is None else AO]; at['COLOR_0']=s._a((np.clip(c,0,1)*65535).astype(np.uint16),5123,'VEC4',True)
        if FL is not None: at['_FUR']=s._a(np.c_[FL,F].astype(np.float32),5126,'VEC4')
        if uv is not None: at['TEXCOORD_0']=s._a(uv.astype(np.float32),5126,'VEC2')
        if extra is not None: at['_EXTRA']=s._a(extra.astype(np.float32),5126,'VEC4')
        nd=dict(name=name)
        if bone is not None: W=np.zeros((len(v),len(s.bones)));W[:,s.bi[bone]]=1
        if W is not None:
            j=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,j,1); w/=w.sum(1,keepdims=True); q=np.round(w*255).astype(int); q[:,0]+=255-q.sum(1)
            j=np.where(q>0,j,0)
            at['JOINTS_0']=s._a(j.astype(np.uint8),5121,'VEC4'); at['WEIGHTS_0']=s._a(q.astype(np.uint8),5121,'VEC4',True); nd['skin']=0
        ix=s._a(f.astype(np.uint32).ravel(),5125,'SCALAR',target=34963)
        s.mesh.append(dict(name=name,primitives=[dict(attributes=at,indices=ix)])); nd['mesh']=len(s.mesh)-1
        s.nodes.append(nd); s.scene.append(len(s.nodes)-1)
    def save(s,path):
        j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=s.scene)],nodes=s.nodes,meshes=s.mesh,accessors=s.acc,bufferViews=s.bv,buffers=[dict(byteLength=len(s.b))])
        if s.skins:j['skins']=s.skins
        J=json.dumps(j).encode();J+=b' '*(-len(J)%4); B=bytes(s.b)+b'\0'*(-len(s.b)%4)
        open(path,'wb').write(struct.pack('<III',0x46546C67,2,28+len(J)+len(B))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(B),0x4E4942)+B)
