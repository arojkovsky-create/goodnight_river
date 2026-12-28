"""Children: parametric sculpt -> smooth head with real lids, lips and expression morphs, hands with
finger bones, clothes with folds, strand hair. Config files: mat.py, uly.py, eva.py.
Head-local units: y up, +Z face, crown .167, chin -.145 (times cfg.hs). 'L' is +X."""
import sys,os,time,math,json
import numpy as np
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import fast_simplification as fs
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sculpt import *
from noise import noise,fbm
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','out')
_evalp=evalp
@njit(fastmath=True)
def _evals(A,P):
    r=np.empty(len(P))
    for i in range(len(P)): r[i]=field(A,P[i,0],P[i,1],P[i,2])
    return r
def evalp(A,P): return _evals(A,P) if len(P)<300 else _evalp(A,P)   # threads cost more than a few points
def smin(a,b,k): h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*h*k/6
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def nrm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
class G2(Glb):
    def _a(s,x,ct,ty,*a,**k):
        # fewer mantissa bits: nothing visible changes, gzip packs it 2-3 times better
        if ct==5126 and ty!='MAT4' and len(x): q=16384. if k.get('mm') else 512.; x=(np.round(x*q)/q).astype(np.float32)+np.float32(0)
        return Glb._a(s,x,ct,ty,*a,**k)
    def save(s,path):
        Glb.save(s,path); import gzip; b=open(path,'rb').read(); open(path,'wb').write(gzip.compress(b,9))
    def morphs(s,V0,N0,T):
        """T: {name:(V,N)}; sparse int16 deltas on the last added mesh"""
        m=s.mesh[-1]; pr=m['primitives'][0]; pr['targets']=[]; m['extras']=dict(targetNames=list(T)); m['weights']=[0]*len(T)
        def sp(D,ix):
            q=np.round(np.clip(D[ix],-1,1)*32767).astype(np.int16)
            def bv(x):
                while len(s.b)%4: s.b.append(0)
                o=len(s.b); by=x.tobytes(); s.b+=by; s.bv.append(dict(buffer=0,byteOffset=o,byteLength=len(by))); return len(s.bv)-1
            a=dict(componentType=5122,normalized=True,count=len(D),type='VEC3',sparse=dict(count=len(ix),indices=dict(bufferView=bv(ix.astype(np.uint32)),componentType=5125),values=dict(bufferView=bv(q),componentType=5122)))
            a['min']=(D.min(0)).tolist();a['max']=(D.max(0)).tolist(); s.acc.append(a); return len(s.acc)-1
        for n,(V,N) in T.items():
            ix=np.nonzero(np.abs(V-V0).max(1)>2e-5)[0]
            if len(ix)==0: ix=np.array([0])
            pr['targets'].append(dict(POSITION=sp(V-V0,ix),NORMAL=sp(N-N0,ix)))

# ---------- meshing of an arbitrary field ----------------------------------
def fgrad(fn,P,e=.0012):
    n=len(P); D=np.eye(3)*e; q=fn(np.concatenate([P+D[0],P-D[0],P+D[1],P-D[1],P+D[2],P-D[2]])).reshape(6,n); return nrm(np.c_[q[0]-q[1],q[2]-q[3],q[4]-q[5]])
def fmesh(fn,lo,hi,h,relax=4,tris=None,proj=3,frac=None):
    lo=np.array(lo,float); n=np.ceil((np.array(hi)-lo)/h).astype(int)+1
    ax=[lo[i]+h*np.arange(n[i]) for i in range(3)]; g=np.empty(n,np.float32)
    Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij'); yz=np.c_[Y.ravel(),Z.ravel()]
    for i0 in range(0,n[0],16):
        xs=ax[0][i0:i0+16]; P=np.empty((len(xs)*len(yz),3)); P[:,0]=np.repeat(xs,len(yz)); P[:,1:]=np.tile(yz,(len(xs),1)); g[i0:i0+16]=fn(P).reshape(len(xs),n[1],n[2])
    v,f,_,_=marching_cubes(g,0,spacing=(h,)*3); v=v.astype(float)+lo; f=f[:,::-1].astype(np.int64)
    # keep parts bigger than crumbs
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _,lb=connected_components(coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(v),)*2),directed=False)
    big=np.bincount(lb)[lb]>150; keep=big[f[:,0]]; f=f[keep]; u,ix=np.unique(f,return_inverse=True); v=v[u]; f=ix.reshape(-1,3)
    if frac: tris=int(len(f)*frac)
    if tris and len(f)>tris: v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),1-tris/len(f),agg=3); v=v.astype(float)
    for r in range(max(relax,proj)):
        if r<relax:
            nn=fgrad(fn,v); d=lap(f,len(v),v,1,1.)-v; v=v+.6*(d-nn*(d*nn).sum(1,keepdims=True))
        nn=fgrad(fn,v); v=v-nn*np.clip(fn(v),-h,h)[:,None]*.9
    nn=fgrad(fn,v); fn_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (fn_*nn[f[:,0]]).sum()<0: f=f[:,::-1]
    return v,f,nn
def vnormals(v,f):
    n=np.zeros_like(v); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],c)
    return nrm(n)
def occl(fn,v,n,f,amt=.25,ts=(.012,.03,.06,.11)):
    o=np.zeros(len(v))
    for t in ts: o+=np.clip(t-fn(v+n*t),0,None)/t
    return lap(f,len(v),np.clip(1-o*amt,.2,1),2)
def bweights(cl,v,f,bones,sig,smooth=5):
    A=cl.arrays(); D=primd(A,v); D[:,[p['op']==1 for p in cl.p]]=1e3
    w=np.exp(-(D-D.min(1,keepdims=True))/sig); nm=[b['name'] for b in bones]; W=np.zeros((len(v),len(bones)))
    for i,p in enumerate(cl.p):
        if not p['op']: W[:,nm.index(p['bone'])]+=w[:,i]
    W/=W.sum(1,keepdims=True)
    return lap(f,len(v),W,smooth) if smooth else W
def spots(v,f,n,C,R,attrs):
    """Crisp motifs (stars, freckles, dots): every triangle takes the nearest motif; its vertices get that
    motif's flat coordinates. Vertices on the border between two motifs are duplicated."""
    cen=v[f].mean(1); _,own=cKDTree(C).query(cen); 
    key=(f.astype(np.int64)*len(C)+own[:,None]).ravel(); u,ix=np.unique(key,return_inverse=True); vi=u//len(C); sp=u%len(C)
    _,ci=cKDTree(v).query(C); N=n[ci]; up=np.array([0,1.,0])-N*N[:,1:2]; up=nrm(up+1e-6); sd=np.cross(up,N)
    rg=np.random.default_rng(5).uniform(-.5,.5,len(C)); a,b=sd*np.cos(rg)[:,None]+up*np.sin(rg)[:,None],up*np.cos(rg)[:,None]-sd*np.sin(rg)[:,None]
    d=v[vi]-C[sp]; uv=np.c_[(d*a[sp]).sum(1),(d*b[sp]).sum(1)]/R[sp][:,None]; depth=np.abs((d*N[sp]).sum(1))/R[sp]; uv=np.where((depth>6)[:,None],uv+np.sign(uv)*99,uv)
    return v[vi],ix.reshape(-1,3),n[vi],uv,[None if x is None else x[vi] for x in attrs]
def poisson(v,f,n,r,mask=None,seed=1):
    rg=np.random.default_rng(seed); ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
    if mask is not None: ar=ar*mask[f].min(1)
    t=rg.choice(len(f),6000,p=ar/ar.sum()); b=rg.dirichlet((1,1,1),6000); P=(v[f[t]]*b[:,:,None]).sum(1); K=[]
    for p in P:
        if not K or (np.linalg.norm(np.array(K)-p,axis=1)>r).all(): K.append(p)
    return np.array(K)

# ---------- head -----------------------------------------------------------
class Head:
    def __init__(s,c):
        s.c=c; b=s.cl=Clay(); fw=c.get('fw',1.); ch=c.get('cheek',1.)
        b.ell((0,.036,-.016),(.130*fw,.131,.139),k=.05,bone='head')
        # a child's lower face: one soft ball, low full cheeks, hardly any chin
        jw=c.get('jaw',1.); b.ell((0,-.040,.016),(.1060*fw*jw,.085,.102),k=.05,bone='head')
        b.ell((.055*fw,-.046,.057),(.046*ch,.040*ch,.042),k=.055,bone='head',m=True)
        b.ell((0,-.108,.074+c.get('chin',0)),(.020,.014,.019),k=.045,bone='head')
        b.cone((0,-.085,-.030),(0,-.26,-.034),.046*c.get('nk',1),.052*c.get('nk',1),k=.035,bone='neck')
        # soft sockets, brow ridge
        ex,ey,ez=s.E=np.array(c['eye'],float); s.er=c['er']
        pass
        ny=c.get('nose_y',-.026); ns=c.get('nose',1.)
        nz=c.get('nose_z',.1225)
        b.cone((0,ny+.026,nz-.020),(0,ny+.005,nz-.007),.008*ns,.0085*ns,k=.030,bone='head')
        b.ell((0,ny,nz),(.0128*ns,.0112*ns,.0128*ns),k=.016,bone='head')
        b.ell((.0088*ns,ny-.0026,nz-.0055),(.0066*ns,.0060*ns,.0075*ns),k=.012,bone='head',m=True)
        # ears
        er=c.get('ear',1.); 
        b.ell((.127*fw,-.004,-.018),(.010,.030*er,.021*er),k=.016,bone='head',m=True,rx=-12,ry=26,rz=-8)
        b.ell((.137*fw,.001,-.012),(.008,.020*er,.0125*er),k=.007,op=1,m=True,rx=-12,ry=26,rz=-8)
        b.ell((.132*fw,-.007,-.004),(.0045,.008,.0055),k=.006,bone='head',m=True)
        s.A=b.arrays()
        # mouth
        s.yc=c['mouth_y']; s.w0=c.get('mw',.0215); s.ms=s.w0/.0265; s.ou0,s.od0=.0045,.0115
        z=np.linspace(.2,.05,1200); P=np.c_[np.zeros(1200),np.full(1200,s.yc),z]; s.zm=z[np.argmax(evalp(s.A,P)<0)]
        l=Clay(); lp=c.get('lip',1.)
        for i,x in enumerate(np.linspace(-1,1,25)):
            u=x*.92; zz=s.surfz(u*s.w0,s.yc)-.0046; t=(1-.62*x*x)
            l.ell((u*s.w0,s.edge(u,1)+.0022,zz),(.0062,.0040*t*lp,.0062*t),k=.008,bone='head')
            l.ell((u*s.w0,s.edge(u,-1)-.0030,zz-.0005),(.0066,.0050*t*lp,.0066*t),k=.008,bone='head')
        s.L=l.arrays()
    def surfz(s,x,y):
        z=np.linspace(.2,.03,900); P=np.c_[np.full(900,x),np.full(900,y),z]; return z[np.argmax(evalp(s.A,P)<0)]
    def edge(s,u,side):
        g=np.maximum(1-np.asarray(u,float)**2,0); return s.yc+.0035*np.asarray(u,float)**2+(s.ou0*g if side>0 else -s.od0*g)
    # lid curves: elevation as a function of azimuth, eye-local, sculpted wide open
    def lid(s,a,up):
        c=s.c; x=np.clip((a-c.get('ea',.24))/c.get('ew',.79),-1.2,1.2); g=np.maximum(1-np.abs(x)**2.7,-.4)
        t=c.get('etilt',.03)*x
        return t+(c.get('eu',.66)*g if up else -c.get('el',.52)*g)
    def eyel(s,P,sd):
        q=P-s.E*[sd,1,1]; q=q*[sd,1,1]; r=np.linalg.norm(q,axis=1)+1e-9; a=np.arctan2(q[:,0],q[:,2]); e=np.arcsin(np.clip(q[:,1]/r,-1,1)); return q,r,a,e
    def skin(s,P,parts=True):
        d=evalp(s.A,P); d=smin(d,evalp(s.L,P),.006)
        for sd in (1,-1):
            q,r,a,e=s.eyel(P,sd); m=r<s.er*2.6
            if not m.any(): continue
            dd=d[m]; r=r[m];a=a[m];e=e[m]
            dd=smin(dd,r-s.er*1.085,.030)
            hole=np.maximum(np.maximum(e-s.lid(a,1),s.lid(a,0)-e)*s.er*.95,(np.abs(a)-1.35)*s.er)
            hole=np.maximum(hole,s.er*.80-r)
            dd=smax(dd,-hole,.0035); d[m]=dd
        m=(np.abs(P[:,0])<.06)&(np.abs(P[:,1]-s.yc)<.05)&(P[:,2]>.02)
        if m.any():
            p=P[m]; u=p[:,0]/s.w0; g=1-u*u; yu=s.yc+.0035*u*u+s.ou0*g; yl=s.yc+.0035*u*u-s.od0*g
            slot=np.maximum(np.maximum(p[:,1]-yu,yl-p[:,1]),s.zm-.028-p[:,2])
            c=(p-[0,s.yc-.005,s.zm-.040])/[.029*s.ms,.0190,.0245]; k=np.linalg.norm(c,axis=1); cav=(k-1)*.0235
            d[m]=smax(smax(d[m],-cav,.004),-slot,.0045)
        return d
    # ---- expression: rest sculpt -> pose. side: +1 above the mouth line, -1 below
    def deform(s,P,side,smile=0,open=0,ooh=0,squint=0,bl=(0,0),laugh=0):
        V=P.copy(); c=s.c; yc=s.yc
        W=s.w0*(1.0+.25*smile-.36*ooh+.10*laugh); cu=(.0030+.0082*smile+.0035*laugh)*s.ms; dip=(-.0030*smile-.001*laugh)*s.ms
        ou=.00045+.0008*open+.0072*ooh+.0055*laugh; od=.00045+.0205*open+.0100*ooh+.0135*laugh; pz=.0085*ooh-.0025*smile
        x,y,z=P.T; u=x/s.w0; au=np.abs(u); g=np.maximum(1-u*u,0); cl=np.minimum(au,1)
        def ed(sd,o,cu,dp,pw): return yc+cu*cl**1.7+dp*(1-cl*cl)+(o*g**pw)*sd
        fr=ss(-.02,.05,z)
        out=np.exp(-(np.maximum(au-1,0)/.80)**2)
        eU0,eL0=ed(1,s.ou0,.0035,0,1.),ed(-1,s.od0,.0035,0,1.)
        pw=1-.38*min(1,open+laugh+ooh); eU,eL=ed(1,ou,cu,dip,pw),ed(-1,od,cu,dip,pw)
        up=side>0; dU=np.maximum(y-eU0,0); dL=np.maximum(eL0-y,0)
        # inside the mouth the walls simply follow their lip
        fU=np.exp(-(dU/.027)**2); fL=np.exp(-(dL/.032)**2)
        dy=np.where(up,(eU-eU0)*fU,(eL-eL0)*fL)*out*fr
        # the chin follows the jaw
        J=od-.00045; chin=np.exp(-((y-(yc-.040))/.034)**2)*np.exp(-(x/.075)**4)*ss(0,.05,z)*(~up)
        dy=np.where(up,dy,np.minimum(dy,0)*1+np.maximum(dy,0)-J*.62*chin*(1-fL*out))
        f=np.where(up,fU,fL)*out*fr
        V[:,1]+=dy; V[:,0]+=x*(W/s.w0-1)*np.exp(-(np.maximum(au-1,0)/1.35)**2)*np.where(up,np.exp(-(dU/.031)**2),np.exp(-(dL/.033)**2))*fr
        V[:,2]+=(pz-.006*(W/s.w0-1)*cl**2*2.2-.10*J*(~up))*f
        # cheeks
        a=smile*.75+laugh*.55+squint*.35
        ck=np.array([.060*c.get('fw',1),yc+.030,.082]); q=(P*[1,1,1]-ck*np.c_[np.sign(x),np.ones(len(x)),np.ones(len(x))])
        w=np.exp(-((q/[.040,.034,.055])**2).sum(1))*fr
        V+=w[:,None]*a*np.c_[np.sign(x)*.0028,np.full(len(x),.0040),np.full(len(x),.0030)]
        # lids travel over the ball
        sq=min(1.,squint*.62+laugh*.45+smile*.10)
        for i,sd in enumerate((1,-1)):
            qe,r,az,e=s.eyel(P,sd); m=(r<s.er*1.9)&(qe[:,2]>-.2*s.er)
            if not m.any(): continue
            r=r[m];az=az[m];e=e[m]; Uo,Lo=s.lid(az,1),s.lid(az,0); b=bl[i]
            R_=Uo-Lo; U0=Uo-R_*(.12-.04*sq); Lt=Lo+R_*(.05+.13*b+.53*sq*(1-.4*b)); Ut=np.maximum(U0+(Lt+.012-U0)*b,Lt)
            mid=(Uo+Lo)/2; hi=e>mid
            wu=np.clip(1-(e-Uo)/.62,0,1); wu=np.where(e<=Uo,1,wu*wu*(3-2*wu)*.55+wu*.45); wl=np.clip(1-(Lo-e)/.42,0,1); wl=np.where(e>=Lo,1,wl*wl*(3-2*wl)*.55+wl*.45)
            de=np.where(hi,(Ut-Uo)*wu,(Lt-Lo)*wl)
            fd=ss(1.9,1.25,r/s.er)*ss(1.5,1.1,np.abs(az)); de=de*np.where(r<1.12*s.er,ss(1.62,1.2,np.abs(az)),fd)
            e2=e+de; r2=r+(np.minimum(r,s.er*1.11)-r)*np.clip(np.abs(de)*.6,0,.6)*(e>Uo)
            Q=np.c_[np.sin(az)*np.cos(e2)*r2,np.sin(e2)*r2,np.cos(az)*np.cos(e2)*r2]-np.c_[np.sin(az)*np.cos(e)*r,np.sin(e)*r,np.cos(az)*np.cos(e)*r]
            Q[:,0]*=sd; V[m]+=Q
        return V
    def posed(s,P,N,side,**k):
        V=s.deform(P,side,**k); e=2e-4; J=np.empty((len(P),3,3))
        for a in range(3):
            d=np.zeros(3);d[a]=e; J[:,:,a]=(s.deform(P+d,side,**k)-s.deform(P-d,side,**k))/(2*e)
        # cofactor matrix = det * J^-T : right normals even where the skin is squeezed
        C=np.empty_like(J)
        for i in range(3):
            for j in range(3):
                i1,i2,j1,j2=(i+1)%3,(i+2)%3,(j+1)%3,(j+2)%3; C[:,i,j]=J[:,i1,j1]*J[:,i2,j2]-J[:,i1,j2]*J[:,i2,j1]
        n=nrm(np.einsum('nij,nj->ni',C,N)); return V,n
NEU=dict(smile=.62)
MORPH=dict(smile=dict(smile=1.15),open=dict(smile=.62,open=1.),laugh=dict(smile=1.,laugh=1.,open=.25),ooh=dict(ooh=1.),squint=dict(smile=.62,squint=1.),
 blinkL1=dict(smile=.62,bl=(.5,0)),blinkL2=dict(smile=.62,bl=(1,0)),blinkR1=dict(smile=.62,bl=(0,.5)),blinkR2=dict(smile=.62,bl=(0,1)))

def build_head(c,g,bones,H,h=.0042):
    hd=Head(c); hs=c['hs']; W3=lambda v:v*hs+H
    v,f,n=fmesh(hd.skin,(-.165,-.235,-.165),(.165,.185,.165),h,relax=5,frac=.72)
    x,y,z=v.T; u=x/hd.w0; side=np.where(y>hd.yc+.0035*np.minimum(u*u,4)-.004*np.maximum(1-u*u,0),1,-1)
    inmouth=(np.abs(x)<.032*hd.ms)&(np.abs(y-hd.yc+.004)<.0225)&(z<hd.zm-.0135-.35*np.abs(x))&(z>hd.zm-.075)
    # colours
    sk=srgb(c['skin']); C=np.tile(sk,(len(v),1)); mix=lambda C,col,a:C+(srgb(col)-C)*np.asarray(a)[:,None]
    red=c.get('blush','#e2685a'); ax=np.abs(x)
    C=mix(C,red,c.get('blusha',.50)*np.exp(-(((ax-.071*c.get('fw',1))/.024)**2+((y-(hd.yc+.022))/.020)**2)**1.3)*ss(.02,.06,z))
    ny=c.get('nose_y',-.026); C=mix(C,red,.34*np.exp(-((x/.016)**2+((y-ny)/.013)**2))*ss(.10,.125,z)); C=mix(C,red,.30*ss(.118,.135,ax)*ss(.04,.0,z)); C=mix(C,red,.15*np.exp(-((y+.125)/.02)**2)*ss(.04,.09,z))
    # nostrils, lids
    C=mix(C,'#9a4a3c',.60*np.exp(-(((ax-.0062)/.0032)**2+((y-ny+.0118)/.0024)**2))*ss(.105,.12,z))
    for sd in(1,-1):
        q,r,a,e=hd.eyel(v,sd); m=(r<hd.er*1.35)&(z>hd.E[2]); up=hd.lid(a,1);lo=hd.lid(a,0); C=mix(C,'#c8705e',m*.12*np.exp(-((np.maximum(e-up,0))/.08)**2)*(e>0)); C=mix(C,'#d98a78',m*.22*np.exp(-((np.maximum(lo-e,0))/.09)**2)*(e<0))
        C=mix(C,'#b5695a',m*.13*np.exp(-((e-up-.30)/.07)**2)*ss(1.2,.7,np.abs(a))) # crease
    # lips
    eU=hd.edge(np.clip(u,-1,1),1); eL=hd.edge(np.clip(u,-1,1),-1); th=np.maximum(1-(np.abs(u)/1.04)**2.4,0); du=(y-eU)/(.0072*c.get('lip',1)*th+1e-4); dl=(eL-y)/(.0088*c.get('lip',1)*th+1e-4)
    lipm=np.where(side>0,ss(1.15,.55,du),ss(1.15,.55,dl))*(np.abs(u)<1.04)*(z>hd.zm-.03); C=mix(C,c.get('lipc','#cf5f5c'),lipm*.72)
    for sd in(1,-1):
        q,r,a,e=hd.eyel(v,sd); C=mix(C,'#f0a294',.8*(r<hd.er*1.07)*(q[:,2]>0))
    C=mix(C,'#5a1518',lap(f,len(v),inmouth.astype(float),1).clip(0,1))
    # scalp under the hair
    if 'scalp' in c: C=mix(C,c['scalp'][0],c['scalp'][1](v))
    ao=occl(hd.skin,v,n,f,.13); ao[inmouth]*=.55
    kind=np.zeros(len(v)); kind[inmouth]=1
    nm=[b['name'] for b in bones]; W=np.zeros((len(v),len(bones))); wn=ss(-.085,-.150,y-.35*np.minimum(z,.03)); wc=ss(-.165,-.215,y); W[:,nm.index('head')]=1-wn; W[:,nm.index('neck')]=wn*(1-wc); W[:,nm.index('chest')]=wn*wc
    def pose(p):
        V,N=hd.posed(v,n,side,**p); V=V+(lap(f,len(v),V,2,.5)-V)*sm; return V,nrm(N+(lap(f,len(v),N,3,.5)-N)*sm)
    sm=np.maximum(ss(1.9,1.3,np.minimum(*[hd.eyel(v,t)[1] for t in(1,-1)])/hd.er)*(z>.03),ss(.065,.045,np.abs(x))*ss(.05,.035,np.abs(y-hd.yc))*(z>.05))[:,None]*.9
    base=pose(NEU); TM={k:pose(p) for k,p in MORPH.items()}
    fk=c.get('freckles'); uv=np.full((len(v),2),9.)
    if fk is not None:
        fc=[];fr=[];rg=np.random.default_rng(8)
        while len(fc)<fk:
            a=rg.normal(0,.036);b=rg.normal(hd.yc+.040,.010)
            if abs(a)<.012 and rg.random()<.6: continue
            p=np.array([a,b,hd.surfz(a,b)])
            if min(np.linalg.norm(p-hd.E*[t,1,1]) for t in(1,-1))<hd.er*1.22 or (fc and np.min(np.linalg.norm(np.array(fc)-p,axis=1))<.0062): continue
            fc.append(p);fr.append(rg.uniform(.0011,.0021))
        keys=list(TM); v,f,n,uv,at=spots(v,f,n,np.array(fc),np.array(fr),[C,ao,W,*base]+[q for k in keys for q in TM[k]]); C,ao,W=at[:3]; base=at[3:5]; TM={k:at[5+2*i:7+2*i] for i,k in enumerate(keys)}
    V0,N0=base
    g.add('skin',W3(V0),f,N0,W=W,C=C,AO=ao,uv=uv); T={}
    for k,(V,N) in TM.items(): T[k]=(V*hs,N)
    g.morphs(V0*hs,N0,T)
    # lashes: a dark rounded line that rides on the lid edge
    LV=[];LF=[];o=0
    def tube(P,R,seg=6):
        nonlocal o
        P=np.array(P);T_=nrm(np.gradient(P,axis=0));A=nrm(np.cross(T_,[.3,.2,1.]));B=np.cross(T_,A);k=len(P)
        for i in range(k):
            for j in range(seg): q=2*math.pi*j/seg; LV.append(P[i]+(A[i]*math.cos(q)+B[i]*math.sin(q))*R[i])
        for i in range(k-1):
            for j in range(seg): a=o+i*seg+j;b=o+i*seg+(j+1)%seg; LF.extend([(a,b,a+seg),(b,b+seg,a+seg)])
        o+=k*seg
    lw=c.get('lash',1.); sph=lambda a,e,r:np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)])*r
    for sd in (1,-1):
        aa=np.linspace(-.90,.96,30)*c.get('ew',.79)+c.get('ea',.24); E=hd.E*[sd,1,1]
        tube([E+sph(a,hd.lid(a,1)-.005,hd.er*1.088)*[sd,1,1] for a in aa],[hd.er*.040*lw*(.25+.75*ss(0,.55,(i/29)))*(1-.7*ss(.86,1,i/29)) for i in range(30)])
        for q in range(c.get('nlash',5)):
            a=.42+.52*q/max(1,c.get('nlash',5)-1); L=c.get('llen',.20)*(.75+.35*math.sin(q*1.1)); e=float(hd.lid(np.array(a),1))
            tube([E+sph(a+.32*L*t,e-.004+L*.75*t+.4*L*t*t,hd.er*(1.088+L*1.2*t*(1-.35*t)))*[sd,1,1] for t in np.linspace(0,1,6)],[hd.er*.021*(1-t)**.7+1e-5 for t in np.linspace(0,1,6)],5)
    LV=np.array(LV);LF=np.array(LF); Ln=vnormals(LV,LF)
    # lashes keep to the lid: evaluate the deformation with the lid's own band
    V0,N0=hd.posed(LV,Ln,np.ones(len(LV)),**NEU); g.add('lash',W3(V0),LF,N0,bone='head',C=np.tile(srgb(c.get('lashc','#2a160e')),(len(LV),1))); T={}
    for k,p in MORPH.items(): V,N=hd.posed(LV,Ln,np.ones(len(LV)),**p); T[k]=(V*hs,N)
    g.morphs(V0*hs,N0,T)
    # teeth and tongue
    tc=Clay(); nt=c.get('teeth',6); tw=c.get('toothw',.0074); 
    hw=nt*tw*.5; arc=lambda x:hd.zm-.0152-x*x*11
    for y,r_ in((.0056,.0034),(.0125,.0040)):
        X_=np.linspace(-hw,hw,25)
        for x0,x1 in zip(X_[:-1],X_[1:]): tc.cone((x0,hd.yc+y+x0*x0*1.5,arc(x0)),(x1,hd.yc+y+x1*x1*1.5,arc(x1)),r_,r_,k=.002,bone='head')
    for i in range(1,nt): x_=(i-nt/2)*tw; tc.ell((x_,hd.yc+.004,arc(x_)+.0042),(.00055,.0085,.0020),k=.0014,op=1)
    tf=lambda P:evalp(tc.arrays(),P); v2,f2,n2=fmesh(tf,(-.04,hd.yc-.01,hd.zm-.04),(.04,hd.yc+.02,hd.zm),.0014,relax=1); g.add('teeth',W3(v2),f2,n2,bone='head',C=np.tile(srgb('#f3ead9'),(len(v2),1)))
    tg=Clay(); tg.ell((0,hd.yc-.0125,hd.zm-.037),(.0215,.0062,.021),k=.01,bone='jaw').cone((0,hd.yc-.004,hd.zm-.055),(0,hd.yc-.0045,hd.zm-.018),.002,.0008,k=.006,op=1); tf=lambda P:evalp(tg.arrays(),P); v2,f2,n2=fmesh(tf,(-.03,hd.yc-.03,hd.zm-.07),(.03,hd.yc+.01,hd.zm),.002,relax=1,frac=.35); g.add('tongue',W3(v2),f2,n2,bone='jaw',C=np.tile(srgb('#d9626b'),(len(v2),1)))
    print('head',len(v),len(f)); return hd

# ---------- skeleton -------------------------------------------------------
def skeleton(c,extra=()):
    a=np.array; H=a([0,c['head_y'],c.get('head_z',.012)]); hs=c['hs']; sh=a([c['sh_x'],c['sh_y'],-.012]); ud=nrm(a([.70,-.70,-.02])); fd=nrm(a([.58,-.77,.24])); el=sh+ud*c['ua']; wr=el+fd*c['fa']
    hp=a([c['hip_x'],c['hip_y'],0.]); kn=a([c['hip_x']*1.10,c['knee_y'],.020]); an=a([c['hip_x']*1.14,c['ank_y'],-.012])
    B=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,c['hip_y']+.03,-.005),parent='root'),dict(name='spine',head=(0,c['hip_y']+(c['sh_y']-c['hip_y'])*.36,-.008),parent='hips'),dict(name='chest',head=(0,c['hip_y']+(c['sh_y']-c['hip_y'])*.68,-.010),parent='spine'),
       dict(name='neck',head=(0,H[1]-.185*hs,H[2]-.034*hs),parent='chest'),dict(name='head',head=H+a([0,-.105,-.022])*hs,parent='neck'),dict(name='jaw',head=H+a([0,-.030,.010])*hs,parent='head')]
    # hand frame: X fingers, Y back of the hand, Z thumb side
    hx=fd; hy=nrm(a([.80,.60,0])-hx*(hx@a([.80,.60,0]))); hz=np.cross(hx,hy)*1.; hz=hz if hz[2]>0 else -hz
    k=c['hand']; fr=np.c_[hx,hy,hz]; P=lambda x,y,z:wr+fr@(a([x,y,z])*k)
    c['_hf']=(wr,fr,k,P)
    for s,S in((1,'L'),(-1,'R')):
        m=a([s,1,1]); be=c['brow']
        B+=[dict(name='brow'+S,head=H+a(be)*hs*m,parent='head'),dict(name='arm'+S,head=sh*m,parent='chest'),dict(name='fore'+S,head=el*m,parent='arm'+S),dict(name='hand'+S,head=wr*m,parent='fore'+S),
            dict(name='idx1'+S,head=P(.058,.002,.017)*m,parent='hand'+S),dict(name='idx2'+S,head=P(.078,.001,.019)*m,parent='idx1'+S),
            dict(name='fin1'+S,head=P(.057,.002,-.008)*m,parent='hand'+S),dict(name='fin2'+S,head=P(.078,.001,-.009)*m,parent='fin1'+S),dict(name='thb1'+S,head=P(.018,-.003,.022)*m,parent='hand'+S),dict(name='thb2'+S,head=P(.041,-.006,.040)*m,parent='thb1'+S),
            dict(name='thigh'+S,head=hp*m,parent='hips'),dict(name='shin'+S,head=kn*m,parent='thigh'+S),dict(name='foot'+S,head=an*m,parent='shin'+S)]
    for n,p,par in extra: B.append(dict(name=n,head=H+a(p)*hs,parent=par))
    c['_j']=dict(H=H,sh=sh,el=el,wr=wr,hp=hp,kn=kn,an=an,ud=ud,fd=fd); return B
def bidx(B,n): return [b['name'] for b in B].index(n)

def build_hands(c,g,B):
    wr,fr,k,P=c['_hf']; b=Clay(); sk=srgb(c['skin'])
    b.cone(P(-.035,0,0),P(.006,0,0),.0175*k,.0170*k,k=.012*k,bone='foreL')
    b.cone(P(.010,0,0),P(.022,.0,.0),.0165*k,.0185*k,k=.012*k,bone='handL')
    for z in(-.0165,-.0055,.0055,.0165): b.cone(P(.020,.0,z*.75),P(.057,.002,z),.0125*k,.0098*k,k=.010*k,bone='handL')
    for i,(z,L) in enumerate(((.0185,.040),(.0062,.045),(-.0062,.042),(-.0180,.033))):
        n='idx' if i==0 else 'fin'; r=(.0091,.0093,.0089,.0080)[i]; z2=z*1.16
        b.cone(P(.058,.002,z),P(.058+L*.52,.001,z2),r*k,r*.95*k,k=.0042*k,bone=n+'1L'); b.cone(P(.058+L*.52,.001,z2),P(.058+L,-.002,z2*1.03),r*.95*k,r*.84*k,k=.0036*k,bone=n+'2L')
    b.cone(P(.016,-.004,.015),P(.041,-.006,.038),.0135*k,.0100*k,k=.013*k,bone='thb1L'); b.cone(P(.041,-.006,.038),P(.062,-.006,.047),.0100*k,.0086*k,k=.006*k,bone='thb2L')
    A=b.arrays(); fn=lambda p:evalp(A,p); lo=np.min([P(x,y,z) for x in(-.05,.13) for y in(-.03,.03) for z in(-.04,.07)],0)-.004; hi=np.max([P(x,y,z) for x in(-.05,.13) for y in(-.03,.03) for z in(-.04,.07)],0)+.004
    v,f,n=fmesh(fn,lo,hi,.0026*max(k,.8),relax=3,frac=.5); W=bweights(b,v,f,B,.0022*k,2); ao=occl(fn,v,n,f,.22,(.005,.012,.025))
    l=(v-wr)@fr/k; C=np.tile(sk,(len(v),1)); tip=ss(.088,.108,l[:,0]); C+=(srgb(c.get('blush','#e2685a'))-C)*(.28*tip+.16*np.exp(-((l[:,0]-.058)/.010)**2)*(l[:,1]>0))[:,None]
    # nails
    for i,(z,L) in enumerate(((.0185,.040),(.0062,.045),(-.0062,.042),(-.0180,.033))):
        q=(l-[.058+L*.97,.008,z*1.19])/[.0068,.006,.0055]; a=ss(1.15,.8,np.linalg.norm(q,axis=1)); C+=(srgb('#f3b3a4')-C)*(a*.8)[:,None]
    fl=np.array([-1,1,1]); nm=[y['name'] for y in B]; sw=lambda q:q[:-1]+{'L':'R','R':'L'}.get(q[-1],q[-1]); perm=[nm.index(sw(x)) if sw(x) in nm else i for i,x in enumerate(nm)]
    W2=np.zeros_like(W); W2[:,perm]=W
    g.add('hands',np.r_[v,v*fl],np.r_[f,f[:,::-1]+len(v)],np.r_[n,n*fl],W=np.r_[W,W2],C=np.r_[C,C],AO=np.r_[ao,ao],uv=np.full((len(v)*2,2),9.)); print('hands',len(v)*2)
    c['_axes']=dict(curl=(fr[:,2]).tolist(),spread=(fr[:,1]).tolist(),dir=fr[:,0].tolist(),wrist=wr.tolist(),palm=P(.045,-.022,0).tolist())

def folds(v,n,c,J,amt=1.,seed=3):
    """Cloth: creases that gather at elbows, knees, hem and armpit."""
    d=np.zeros(len(v)); m=np.sign(v[:,0])+(v[:,0]==0); p=v*np.c_[m,np.ones(len(v)),np.ones(len(v))]
    def limb(a,b,joint,R,A,fq,w=1.):
        ax=nrm(b-a); t=(p-a)@ax; q=p-a-t[:,None]*ax; r=np.linalg.norm(q,axis=1); L=np.linalg.norm(b-a); on=ss(R*2.0,R*1.3,r)*ss(-.35,-.05,t/L)*ss(1.35,1.02,t/L)
        w_=noise(np.c_[p*9]+seed,seed+9); nz=noise(np.c_[t*fq*.62+q@np.array([16.,5,-13.])+w_*1.1,q[:,0]*8+q[:,1]*5,q[:,2]*9]+m[:,None]*seed*1.7,seed); rd=1-np.abs(nz)*2.2; g=np.exp(-((p-joint)**2).sum(1)/(2*(R*1.45)**2)); return A*rd*on*(.22+g*w)
    k=c['fold']; d+=limb(J['sh'],J['el'],J['el'],c['r_arm'],.0042*k,38)+limb(J['el'],J['wr'],J['el'],c['r_arm'],.0042*k,40)+limb(J['el'],J['wr'],J['wr'],c['r_arm'],.0036*k,46,.8)
    d+=limb(J['hp'],J['kn'],J['kn'],c['r_leg'],.0048*k,26)+limb(J['kn'],J['an'],J['an'],c['r_leg'],.0050*k,32,1.)
    tor=ss(c['sh_x']*1.25,c['sh_x']*.8,np.abs(p[:,0]))*ss(c['hip_y']-.05,c['hip_y']+.02,p[:,1]); w_=noise(v*8+seed,seed+8); nz=noise(np.c_[v[:,0]*17+v[:,1]*6*np.sign(v[:,0])+w_,v[:,1]*11+v[:,0]*np.sign(v[:,0])*13,v[:,2]*8]+seed,seed+4); d+=.0036*k*(1-2.2*np.abs(nz))*tor*(.35+.9*np.exp(-((p[:,1]-c['hip_y']-.10)/.06)**2)+.5*np.exp(-((p-J['sh'])**2).sum(1)/.0035))
    cu=np.minimum(ss(.030,.060,np.linalg.norm(p-J['wr'],axis=1)),ss(.055,.085,np.abs(p[:,1]-J['an'][1]-c.get('panty',.028)+.03)+10*(p[:,1]>c['knee_y'])))
    cu=cu*ss(.012,.04,np.hypot(np.hypot(p[:,0],p[:,2]+.012)-c['neckr'],p[:,1]-c['sh_y']-.035))
    return d*amt*cu
def garment(c,g,name,cl,B,lo,hi,h,col,J,amt=1.,spot=None,sig=.018,tris=None,smooth=6,post=None,seed=3,extra=None):
    A=cl.arrays(); fn=(lambda P:evalp(A,P)) if extra is None else (lambda P:extra(P,evalp(A,P))); v,f,n=fmesh(fn,lo,hi,h,relax=3,tris=tris,frac=.75); W=bweights(cl,v,f,B,sig,smooth)
    if amt: v=v+n*lap(f,len(v),folds(v,n,c,J,amt,seed),1)[:,None]; n=lap(f,len(v),vnormals(v,f),1); n=nrm(n)
    ao=occl(fn,v,n,f,.24,(.015,.04,.08,.14)); C=np.tile(srgb(col),(len(v),1))
    D=primd(A,v); D[:,[p['op']==1 for p in cl.p]]=1e3; w=np.exp(-(D-D.min(1,keepdims=True))/.0022); C=np.zeros((len(v),3))
    for i,p in enumerate(cl.p):
        if not p['op']: C+=w[:,i:i+1]*srgb(p['col'] or col)
    C/=w.sum(1,keepdims=True)
    if post: C=post(v,n,C)
    uv=np.full((len(v),2),9.)
    if spot: K=poisson(v,f,n,spot[0],spot[2](v) if len(spot)>2 else None); v,f,n,uv,(C,ao,W)=spots(v,f,n,K,np.full(len(K),spot[1]),[C,ao,W])
    g.add(name,v,f,n,W=W,C=C,AO=ao,uv=uv); print(name,len(v),len(f)); return v,f,n

# ---------- strands --------------------------------------------------------
class Strands: # K points per strand; may be set per child
    K=16
    def __init__(s,B): s.P=[];s.N=[];s.w=[];s.t=[];s.b=[];s.B=B
    def add(s,P,N,w,tint,bones):
        """P (K,3) world rest; N (K,3); bones (K,3): a,b,weight of b"""
        s.P.append(P);s.N.append(N);s.w.append(w);s.t.append(tint);s.b.append(bones)
    def save(s,path):
        P=np.array(s.P);N=np.array(s.N);lo=P.min((0,1));hi=P.max((0,1));n=len(P); b=np.array(s.b,float)
        q=np.round((P-lo)/(hi-lo)*65535).astype(np.uint16); nn=np.round(nrm(N)*127).astype(np.int8); bb=np.c_[b[:,:,0].reshape(-1,1),b[:,:,1].reshape(-1,1),np.round(b[:,:,2].reshape(-1,1)*255)].astype(np.uint8)
        t=np.round(np.clip(np.array(s.t),0,1)*255).astype(np.uint8)  # (n,4): group/8, tint, spare, spare
        raw=struct.pack('<4sII',b'HAIR',n,s.K)+np.r_[lo,hi].astype(np.float32).tobytes()+np.array(s.w,np.float32).tobytes()+q.tobytes()+nn.tobytes()+bb.tobytes()+t.tobytes()
        import gzip; open(path,'wb').write(gzip.compress(raw,9)); print('strands',n,os.path.getsize(path)//1024,'KB')
def resample(P,K):
    P=np.array(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,s[-1],K); return np.c_[[np.interp(t,s,P[:,i]) for i in range(3)]].T
def clump(S,guide,out,count,rad,width,rg,group,weights,taper=.8,tint=(.5,.18),wave=(0,0),flat=.6):
    """A lock: strands around a guide that close up toward the tip. out: (K,3) outward normals"""
    K=S.K; G=resample(guide,K); O=nrm(np.c_[[np.interp(np.linspace(0,1,K),np.linspace(0,1,len(out)),np.array(out)[:,i]) for i in range(3)]].T); T=nrm(np.gradient(G,axis=0)); X=nrm(np.cross(T,O)); O=np.cross(X,T); t=np.linspace(0,1,K); ct=np.clip(rg.normal(tint[0],tint[1]),0,1)
    for _ in range(count):
        a=rg.uniform(0,2*math.pi); r=math.sqrt(rg.random()); x,o=math.cos(a)*r,math.sin(a)*r; e=t*rg.uniform(.86,1.0); k=(1-taper*t**1.3)*rad
        g=np.c_[[np.interp(e,t,G[:,i]) for i in range(3)]].T; wv=wave[0]*np.sin(e*wave[1]+rg.normal(0,.35)+a*.3)[:,None]*X*(t[:,None]**.7)
        P=g+X*(x*k)[:,None]+O*(o*k*flat)[:,None]+wv; N=nrm(O*(.75+.45*o)+X*x*.75)
        S.add(P,N,width*rg.uniform(.7,1.3),(group/8+.001,np.clip(ct+rg.normal(0,.10),0,1),.5+.5*o,rg.random()),weights(P))
def shell(g,G,weights,col,r=.0135,h=.0075,tris=9000,cut=None,n=26):
    """A soft solid mass under the strands, so that nothing shows through. G: guides in head-local units; weights as in clump"""
    P=np.concatenate([resample(p,60) for p in G]); T=cKDTree(P)
    def fn(q):
        d,_=T.query(q,k=6,distance_upper_bound=.07); d=np.where(np.isfinite(d),d,.07); d=-np.log(np.exp(-d/.004).sum(1)/6)*.004-r
        return d if cut is None else np.maximum(d,cut(q))
    lo=P.min(0)-.03; hi=P.max(0)+.03; v,f,n_=fmesh(fn,lo,hi,h,relax=8,tris=tris,proj=1); n_=lap(f,len(v),vnormals(v,f),6); return v,f,nrm(n_)
def brows(S,hd,c,H,rg,n=170):
    hs=c['hs']; bx,by,bz=c['brow']; L=c.get('browl',.036); th=c.get('browt',.0042)
    for sd,nm in((1,'browL'),(-1,'browR')):
        bi=bidx(S.B,nm)
        for i in range(n):
            t=rg.random(); a=(t-.5)*L; y=by+c.get('browa',.006)*(1-(2*t-1.05)**2)-.004*t+rg.uniform(-1,1)*th*(1-.72*t)*(.5+.5*min(1,t*6)); x=bx+a
            def sp(x,y): 
                z=hd.surfz(x,y); return np.array([x,y,z+.0012])
            l=.0105*(1-.3*t); d=np.array([1,.40*(1-1.55*t)]); d/=np.linalg.norm(d); p0,p1,p2=sp(x,y),sp(x+d[0]*l*.5,y+d[1]*l*.5),sp(x+d[0]*l,y+d[1]*l-.0006)
            P=resample([p0,p1+[0,0,.0010],p2],S.K); N=np.tile(nrm(np.array([x*3,.12,.6])),(S.K,1)); m=np.array([sd,1,1]); S.add((P*m)*hs+H,N*m,.0019*hs*rg.uniform(.7,1.2),(1/8+.001,rg.uniform(.2,.7),.5,rg.random()),np.tile([bi,bi,0],(S.K,1)))
def finish(c,g,B,hd,name,strands,extra=None):
    J=c['_j']; hs=c['hs']; m=dict(eye=dict(c=(J['H']+hd.E*hs).tolist(),r=hd.er*hs,col=c['iris']),axes=c['_axes'],height=float(J['H'][1]+.167*hs),head=J['H'].tolist(),hs=hs,hand=c['hand'],mouth=hd.yc,hair=c['hairc'],joints={k:np.asarray(v).tolist() for k,v in J.items()},**(extra or {}))
    json.dump(m,open(f'{OUT}/{name}.json','w')); g.save(f'{OUT}/{name}.glb'); strands.save(f'{OUT}/{name}.hair.bin'); print(name,'glb',len(g.b)//1024,'->',os.path.getsize(f'{OUT}/{name}.glb')//1024,'KB')
