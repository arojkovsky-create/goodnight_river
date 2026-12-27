"""Set-building helpers shared by the homes: grids, lathes, tubes, planks, pillows, leaves, roses."""
from sculpt import *
from noise import *
import pickle
M={}
lin=srgb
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
def save(path,**spec):
    out={k:dict(v=np.concatenate([p['v'] for p in L]),n=np.concatenate([p['n'] for p in L]),uv=np.concatenate([p['uv'] for p in L]),c=np.concatenate([p['c'] for p in L]),fur=np.concatenate([p['fur'] for p in L]),x=np.concatenate([p['x'] for p in L]),f=np.concatenate([p['f']+o for p,o in zip(L,np.r_[0,np.cumsum([len(q['v']) for q in L])[:-1]])])) for k,L in M.items()}
    print({k:(len(o['v']),len(o['f'])) for k,o in out.items()},'total verts',sum(len(o['v']) for o in out.values()))
    out['_spec']=spec; pickle.dump(out,open(path,'wb'))
I3=np.eye(3)
def orient(v,f,c):
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    return f[:,::-1] if (fn*(v[f].mean(1)-c)).sum()<0 else f
def board(p,L,W,H,R=I3,mat='wood',c=1.,seed=0,r=.012,nx=10,wear=.004,uvs=1.,taper=None):
    """rounded plank: L along local X, H thick (Y), W wide (Z); soft bevels, slight wobble, end caps"""
    k=3;cs=[]
    rr=min(r,W*.45,H*.45)
    for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
        for j in range(k+1):
            a=math.radians(a0+90*j/k);cs.append((sx*(W/2-rr)+rr*math.cos(a),sy*(H/2-rr)+rr*math.sin(a),math.cos(a),math.sin(a)))
    # extra points on the wide faces so that light bakes well
    fine=[]
    for i,q in enumerate(cs):
        fine.append(q);w=cs[(i+1)%len(cs)];d=math.hypot(w[0]-q[0],w[1]-q[1]);m=int(min(6,d/.08))
        for j in range(1,m+1): t=j/(m+1);fine.append(tuple(q[z]*(1-t)+w[z]*t for z in range(4)))
    cs=np.array(fine);ny=len(cs);cs=np.r_[cs,cs[:1]];t=np.linspace(-1,1,nx+1);t=np.sort(np.r_[t,[-1+2*rr/L*.35,1-2*rr/L*.35]]);nx=len(t)-1
    T_,J=np.meshgrid(t,np.arange(ny+1),indexing='ij');T_=T_.ravel();J=J.ravel();e=np.where(np.abs(T_)>1-1e-9,1.,0.);ins=e*rr*.6
    z=cs[J,0]-np.sign(cs[J,0])*np.minimum(ins,abs(cs[J,0]));y=cs[J,1]-np.sign(cs[J,1])*np.minimum(ins,abs(cs[J,1]))
    if taper is not None: k_=1+(taper-1)*(T_+1)/2;z=z*k_;y=y*k_
    v=np.c_[T_*L/2,y,z];w=wear*fbm(np.c_[v[:,0]*2.2,v[:,2]*6+seed,v[:,1]*3+seed*3.1],2,seed%97);n=np.c_[e*np.sign(T_)*1.2,cs[J,3],cs[J,2]];n/=np.linalg.norm(n,axis=1,keepdims=True);v=v+n*w[:,None]
    f=orient(v,gridf(nx,ny),np.zeros(3));P0=np.array(p,float);S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cs[:,:2],axis=0),axis=1))]
    col=np.broadcast_to(np.asarray(lin(c) if isinstance(c,str) else c,float),(3,)) if not isinstance(c,(int,float)) else np.ones(3)*c
    put(mat,v@R.T+P0,f,np.c_[v[:,0]*uvs+seed*.37,S[J]*uvs+seed*.213],col,n=n@R.T)
    for s in(-1,1):
        i=0 if s<0 else nx;ring=v.reshape(nx+1,ny+1,3)[i];vv=np.r_[[ring[:-1].mean(0)],ring];ff=np.array([(0,j+1,j+2) for j in range(ny)]);d=np.array([s,0,0.])
        if np.cross(vv[1]-vv[0],vv[3]-vv[0])@d<0: ff=ff[:,::-1]
        put(mat,vv@R.T+P0,ff,np.c_[vv[:,2]*.3+seed*.1,vv[:,1]*.3],col*.85,n=np.tile(R@d,(len(vv),1)))
def beam(a,b,W,H,**k):
    """a board from point a to b; W is horizontal width"""
    a=np.array(a,float);b=np.array(b,float);d=b-a;L=np.linalg.norm(d);x=d/L;up=np.array(k.pop('up',(0,1,0)),float);
    if abs(x@up)>.95: up=np.array([0,0,1.])
    z=np.cross(x,up);z/=np.linalg.norm(z);y=np.cross(z,x);board((a+b)/2,L,W,H,R=np.c_[x,y,z],**k)
def pillow(c,s,R,col,seed,mat='cloth',k=54,uvs=3,pipe=None,uvo=(0,0)):
    a,b=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');a=a.ravel();b=b.ravel()
    for sd in(1,-1):
        h=((1-a**2)*(1-b**2)).clip(0)**.42;pin=1-.12*(1-b**2)*np.abs(a)**4;pin2=1-.12*(1-a**2)*np.abs(b)**4
        v=np.c_[a*pin*s[0],sd*h*s[1]*(1-.18*np.exp(-(a**2+b**2)*3)*(sd>0)),b*pin2*s[2]];rad=np.arctan2(b,a)
        v[:,1]+=sd*h*.022*fbm(np.c_[np.sin(rad*6+seed)*2,np.hypot(a,b)*1.5,a*0+seed],2,seed)
        if sd<0: v[:,1]=np.maximum(v[:,1],-s[1]*.55)
        v=v@R.T+np.array(c);put(mat,v,gridf(k,k,flip=sd>0),np.c_[a*s[0]*uvs+uvo[0],b*s[2]*uvs+uvo[1]],lin(col)*(.8+.2*h[:,None]))
    q=np.linspace(-1,1,40);bd=np.r_[np.c_[q,q*0-1],np.c_[q*0+1,q],np.c_[-q,q*0+1],np.c_[q*0-1,-q]];pa=bd[:,0]*(1-.12*(1-bd[:,1]**2)*np.abs(bd[:,0])**4)*s[0];pb=bd[:,1]*(1-.12*(1-bd[:,0]**2)*np.abs(bd[:,1])**4)*s[2]
    p=np.c_[pa,pa*0,pb]@R.T+np.array(c);tube(p,.018,8,True,pipe or col,mat='cloth');return p
def basis(d,up=(0,1,0),roll=0):
    """rotation whose Y axis is d"""
    y=np.array(d,float);y/=np.linalg.norm(y);u=np.array(up,float)
    if abs(u@y)>.93:u=np.array([1,0,.2])
    z=u-y*(u@y);z/=np.linalg.norm(z);x=np.cross(y,z);R=np.c_[x,y,z];return R@rot(0,roll,0)
def petal(R,c,r,open_,h,w,col,col2,mat='petal',nu=6,nv=5,curl=.5):
    """one cupped petal growing from c along R's Y, leaning outwards by open_ (radians) towards R's Z"""
    t=np.linspace(0,1,nv+1);u=np.linspace(-1,1,nu+1);T_,U_=np.meshgrid(t,u,indexing='ij');T_=T_.ravel();U_=U_.ravel()
    ww=w*np.sin(np.clip(T_*.86+.14,0,1)*math.pi*.62)**.8*np.sqrt(np.clip(1-(np.clip(T_-.55,0,1)/.45*.0+np.abs(U_)*0),0,1));top=1-.22*np.abs(U_)**2.5*T_
    ang=open_*(T_**.8)+curl*np.clip(T_-.65,0,1)**1.5*3;a2=np.cumsum
    # integrate along the lean
    st=np.linspace(0,1,nv+1);an=open_*(st**.6)+curl*np.clip(st-.6,0,1)**1.3*3;dy=np.cos(an);dz=np.sin(an);Y=np.r_[0,np.cumsum((dy[1:]+dy[:-1])/2)]/nv*h;Z=np.r_[0,np.cumsum((dz[1:]+dz[:-1])/2)]/nv*h
    j=(T_*nv+.5).astype(int);y=Y[j]*top;z=r+Z[j]*top;x=U_*ww;z=z-np.abs(U_)**2*ww*.55*(1-.5*T_*min(1,open_));v=np.c_[x,y,z]@R.T+c
    cc=lin(col)*(1-T_[:,None])+lin(col2)*T_[:,None];put(mat,v,gridf(nv,nu),np.c_[U_,T_],cc*(1-.12*np.abs(U_)[:,None]),x=np.c_[T_,T_*0,T_*0,T_*0])
def rose(c,d,s,seed,cols=('#a8233c','#f08a90')):
    rg=np.random.default_rng(seed);c=np.array(c,float);R0=basis(d,roll=rg.uniform(0,360));i=0
    for n,r,op,h,w in((3,.03,.02,.62,.26),(4,.09,.20,.66,.34),(5,.13,.50,.68,.40),(6,.15,.95,.66,.44)):
        for k in range(n):
            a=360*k/n+i*47+rg.uniform(-10,10);R=R0@rot(0,a,0);petal(R,c,r*s,op+rg.uniform(-.06,.06),h*s,w*s,cols[0],cols[1],curl=.55 if op>.3 else .1)
        i+=1
    for k in range(5): petal(R0@rot(0,72*k+rg.uniform(-9,9),0),c-R0[:,1]*.03*s,.02*s,1.35,.42*s,.09*s,'#3d6b2c','#5d8a3c',mat='leaf',nu=2,nv=3)
def leaf(c,d,up,s,col,w=.42,mat='leaf',k=5,m_=4,bend=.35,x=None):
    """leaf from c along d, face towards up"""
    t=np.linspace(0,1,k+1);u=np.linspace(-1,1,m_+1);T_,U_=np.meshgrid(t,u,indexing='ij');T_=T_.ravel();U_=U_.ravel();ww=np.sin(np.clip(T_*.97+.02,0,1)**.82*math.pi)**.85*w
    y=np.array(d,float);y/=np.linalg.norm(y);z=np.array(up,float);z=z-y*(z@y);n_=np.linalg.norm(z);z=z/n_ if n_>.05 else np.array([0,0,1.]);x_=np.cross(y,z)
    v=(x_*(U_*ww)[:,None]+y*T_[:,None]+z*(.22*np.abs(U_)*ww-bend*T_**2)[:,None])*s+np.array(c,float)
    put(mat,v,gridf(k,m_),np.c_[U_,T_],lin(col)*(.78+.30*np.abs(U_)+.12*T_)[:,None],x=np.c_[T_*0+1,T_*0,T_*0,T_*0] if x is None else x)
def spline(P,n=40):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
GR=['#3f6b2f','#557f35','#2f5a34','#6d9440','#3a6a45']
def vine(P,rg,r=.016,leaves=16,ls=.15,roses=(),rs=.13,nrm=None,n=48,cols=('#a8233c','#f08a90')):
    """a climbing stem with leaves (and roses at given fractions); nrm: which way it faces"""
    p=spline(P,n);tube(p,np.linspace(r,r*.45,n),7,False,'#5a4a2a','leaf')
    for i in range(leaves):
        j=int((i+rg.uniform(.1,.9))/leaves*(n-1));T_=p[min(j+1,n-1)]-p[max(j-1,0)];T_/=np.linalg.norm(T_)+1e-9;up=np.array(nrm if nrm is not None else (0,.6,.8),float);S=np.cross(T_,up);S/=np.linalg.norm(S)+1e-9
        d=S*(1 if i%2 else -1)*rg.uniform(.6,1)+T_*rg.uniform(.1,.8)+up*rg.uniform(0,.5)+rg.normal(0,.12,3)
        for q in range(3 if rg.random()<.5 else 1): leaf(p[j]+d*.03*q,d+[0,.35*(q-1)*(q>0),0]+S*(q-1)*.5*(q>0),up+rg.normal(0,.3,3),ls*rg.uniform(.7,1.25),GR[rg.integers(5)],k=4,m_=4)
    for t in roses:
        j=int(t*(n-1));up=np.array(nrm if nrm is not None else (0,.4,1),float);d=up+rg.normal(0,.28,3);rose(p[j]+up/np.linalg.norm(up)*.07,d,rs*rg.uniform(.8,1.25),int(rg.integers(1e6)),cols)
def bush(c,r,rg,n,ls,cols=GR,roses=0,rs=.13,dark=.5,rcol=('#a8233c','#f08a90'),front=True):
    """a leafy mass: leaves on a lumpy ellipsoid, a dark core inside"""
    c=np.array(c,float);r=np.array(r,float);v,f,nn,uv=sphere(c,r*.80,24,16);d=1+.16*fbm((v-c)*2.2,3,int(rg.integers(99)));put('leaf',c+(v-c)*d[:,None],f,uv,lin('#16301c')*.8)
    for i in range(n):
        q=rg.normal(0,1,3);q[1]=abs(q[1])*.9-.15;q[2]=abs(q[2])*1.0-.25 if front else q[2];q/=np.linalg.norm(q);p=c+q*r*(.80+.26*rg.random())*(1+.14*math.sin(q[0]*7+c[0])*math.sin(q[1]*6+q[2]*5));k=.55+.45*max(0,q[1])
        t=np.cross(q,rg.normal(0,1,3));t/=np.linalg.norm(t);leaf(p,t+q*.55+[0,-.15,0],q+rg.normal(0,.25,3),ls*rg.uniform(.7,1.3),cols[rg.integers(len(cols))],k=3,m_=2);M['leaf'][-1]['c']*=k
    for i in range(roses):
        q=np.array([rg.uniform(-.9,.9),rg.uniform(-.1,.95),rg.uniform(.35,1)]);q/=np.linalg.norm(q);rose(c+q*r*1.0,q+[0,.15,.2],rs*rg.uniform(.8,1.2),int(rg.integers(1e6)),rcol)

def lantern(c0,k=1.):
    """hurricane lamp standing at c0; glass is a separate material, the flame is live"""
    c0=np.array(c0,float);n0={m:len(M.get(m,[])) for m in('brass','glass')}
    def lat(pr,mat,col,n=50,seg=40,c=c0): v,f,uv,nn=lathe(smoothprof(pr,n),seg,c);put(mat,v,f,uv,lin(col),n=nn)
    lat([(.001,0),(.13,.0),(.140,.012),(.137,.03),(.125,.042),(.118,.085),(.10,.11),(.06,.118),(.055,.135),(.075,.14),(.075,.152),(.03,.156)],'brass','#a5672f')
    lat([(.066,.152),(.098,.19),(.112,.25),(.100,.31),(.076,.35),(.070,.362)],'glass','#ffffff')
    lat([(.074,.358),(.082,.362),(.080,.385),(.060,.395),(.062,.430),(.088,.436),(.090,.448),(.05,.478),(.022,.49),(.020,.505),(.001,.51)],'brass','#a5672f')
    for s in(-1,1):
        p=spline([(s*.105,.05,0),(s*.165,.09,0),(s*.172,.22,0),(s*.158,.36,0),(s*.085,.425,0)],40)+c0;tube(p,.0125,10,False,'#a5672f','brass')
    for a in(0,90): 
        for s in(-1,1): q=np.linspace(-1,1,26);r_=.117*np.sqrt(1-(q*.42)**2);an=np.radians(a+45)+s*q*.75;tube(np.c_[c0[0]+np.cos(an)*r_,c0[1]+.255+q*.082,c0[2]+np.sin(an)*r_],.0042,6,False,'#a5672f','brass');tube(np.c_[c0[0]-np.cos(an)*r_,c0[1]+.255+q*.082,c0[2]-np.sin(an)*r_],.0042,6,False,'#a5672f','brass')
    p=spline([(-.166,.20,0),(-.19,.42,.01),(-.10,.62,.02),(0,.665,.02),(.10,.62,.02),(.19,.42,.01),(.166,.20,0)],60)+c0;tube(p,.0065,8,False,'#8a5a30','brass')
    for m in n0:
        for p in M[m][n0[m]:]: p['v']=c0+(p['v']-c0)*k
