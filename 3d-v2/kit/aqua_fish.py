"""Shared fish sculptor: clay body with a real mouth, lips and gill covers + ribbed fin sheets, all on one skeleton.
fish.py and carp.py call build(spec)."""
from sculpt import *
import time
def vn(v,f):
    n=np.zeros_like(v);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for i in range(3): np.add.at(n,f[:,i],fn)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def gridf(nu,nv):
    i,j=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij');a=(i*(nv+1)+j).ravel();b=a+nv+1
    return np.stack([np.c_[a,b,a+1],np.c_[b,b+1,a+1]],1).reshape(-1,3)
sm=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def ramp(cols,t):
    c=np.array([srgb(x) for x in cols]);t=np.clip(t,0,1)*(len(c)-1);i=np.minimum(t.astype(int),len(c)-2);w=sm(t-i)[:,None];return c[i]*(1-w)+c[i+1]*w
def build(S):
    t0=time.time();E=np.array(S['eye']);ER=S['er'];zt=S['tail_z'];mo=np.array(S['mouth']);ty=S.get('tail_y',.03);pf=np.array(S['pec'])
    ch=S['chain']  # spine bone positions along z, front to back
    bones=[dict(name='root',head=(0,0,0)),dict(name='mid',head=(0,0,ch[0]),parent='root'),dict(name='head',head=(0,0,ch[1]),parent='mid'),dict(name='jaw',head=mo+[0,-.012,-.13],parent='head'),
      dict(name='t1',head=(0,.01,ch[2]),parent='mid'),dict(name='t2',head=(0,ty*.7,ch[3]),parent='t1'),dict(name='tail',head=(0,ty,zt),parent='t2')]
    TL=S['tail_len']
    for n,s in(('U',1),('D',-1)):
        bones+=[dict(name='tail'+n,head=(0,ty+s*TL*.16,zt-TL*.22),parent='tail'),dict(name='tail'+n+'2',head=(0,ty+s*TL*.42,zt-TL*.56),parent='tail'+n)]
    PL=S['pec_len']
    for s,n in((1,'L'),(-1,'R')):
        bones+=[dict(name='fin'+n,head=pf*[s,1,1],parent='mid'),dict(name='fin'+n+'2',head=(pf+np.array([.55,-.28,-.62])*PL*.5)*[s,1,1],parent='fin'+n),
          dict(name='brow'+n,head=(E+[.0,ER*1.15,.02])*[s,1,1],parent='head')]
    names=[b['name'] for b in bones];ix=names.index
    b=Clay();S['clay'](b)
    A,v,f,n=mesh(b,S['lo'],S['hi'],h=S.get('h',.0085),tris=S.get('tris',30000))
    a=attributes(b,A,v,f,n,bones,sig=.02,base='#000000',ao=.30)
    # profile -> scale coordinates (conformal: scales shrink with the body toward the tail)
    zz=np.linspace(v[:,2].min(),v[:,2].max(),90);r=[];cy=[]
    for z in zz:
        m=np.abs(v[:,2]-z)<.014;q=v[m];r.append((np.ptp(q[:,1])*.3+np.ptp(q[:,0])*.2) if len(q) else .01);cy.append((q[:,1].max()+q[:,1].min())/2 if len(q) else 0)
    from scipy.ndimage import gaussian_filter1d as G
    r=np.maximum(G(np.array(r),2),.03);cy=G(np.array(cy),2);U=np.cumsum(1/r)*(zz[1]-zz[0]);uv=np.c_[np.interp(v[:,2],zz,U),v[:,1]-np.interp(v[:,2],zz,cy)]
    def chain(z):
        W=np.zeros((len(z),len(bones)));order=['head','mid','t1','t2','tail'];pos=[ch[1]+.02,(ch[0]+ch[1])/2-.02,(ch[2]+ch[0])/2-.03,(ch[3]+ch[2])/2-.03,zt+.0]
        for i in range(4):
            t=sm((pos[i]-z)/(pos[i]-pos[i+1]));m=(z<=pos[i])&(z>pos[i+1]);W[m,ix(order[i])]+=1-t[m];W[m,ix(order[i+1])]+=t[m]
        W[z>pos[0],ix('head')]=1;W[z<=pos[-1],ix('tail')]=1;return W
    y0=mo[1]-.004;wj=(sm((y0+.003-v[:,1])/.010)*sm((v[:,2]-(mo[2]-.15))/.09)*(1-sm((y0-.055-v[:,1])/.075)))[:,None];wj=wj*(1-sm((np.abs(v[:,:1])-.010)/S.get('mw',9)));W=chain(v[:,2])*(1-wj);W[:,ix('jaw')]+=wj[:,0]
    aw=attributes(b,A,v,f,n,bones,sig=.02,base='#ffffff',smooth=0,flowsm=0)['C'];al=np.clip(1-(aw-a['C']).mean(1),0,1)[:,None];C=S['paint'](v,n,uv)*(1-al)+a['C']
    g=Glb();g.skeleton(bones);ex=np.c_[a['F'],np.clip(1.6-np.linalg.norm((v-(mo+[0,-.004,-.050]))/[.050,.020,.066],axis=1),0,1),a['F']*0,a['F']*0]  # x: 0 smooth skin .. 1 full scales
    g.add('body',v,f,n,W=W,C=C,AO=a['AO'],FL=np.tile([0,-1,0.],(len(v),1)),F=np.zeros(len(v)),uv=uv,extra=ex)
    top=lambda z:np.array([v[(np.abs(v[:,2]-q)<.016)&(np.abs(v[:,0])<.03)][:,1].max() for q in np.atleast_1d(z)])
    bot=lambda z:np.array([v[(np.abs(v[:,2]-q)<.016)&(np.abs(v[:,0])<.03)][:,1].min() for q in np.atleast_1d(z)])
    P=dict(v=[],f=[],n=[],C=[],W=[],x=[],AO=[]);o=[0]
    def sheet(root,tip,nr,wf,cols,fid,bow=(0,0,0),notch=.055,nv=16,flex=1,rib=.0035,normal=(1,0,0),ruffle=.0,curl=(0,0,0)):
        """root(s), tip(s): curves over s=0..1; nr rays; bow bends each ray sideways; curl bends the tips"""
        nu=nr*8;s=np.linspace(0,1,nu+1);t=np.linspace(0,1,nv+1);R=root(s);Tp=tip(s);ph=(s*nr)%1;rayd=np.abs(ph-.5)*2  # 1 on a ray, 0 between
        L=1-notch*(.5+.5*np.cos(rayd*math.pi))
        Sx,Tt=np.meshgrid(np.arange(nu+1),t,indexing='ij');Sx=Sx.ravel();Tt=Tt.ravel();T1=Tt*L[Sx]
        p=R[Sx]+(Tp-R)[Sx]*T1[:,None]+np.array(bow)*(np.sin(T1*math.pi)[:,None])+np.array(curl)*(T1**2.2)[:,None]
        nm=np.array(normal,float);nm=np.tile(nm/np.linalg.norm(nm),(nu+1,1)) if nm.ndim==1 else nm
        fade=np.sin(np.clip(Tt*1.3,0,1)*math.pi/2)
        p=p+nm[Sx]*((rayd[Sx]**4*rib*2.0*(1-.6*Tt)*fade)+ruffle*Tt**1.5*np.sin(s[Sx]*nr*.9+1))[:,None]
        ff=gridf(nu,nv);nn=vn(p,ff);c=ramp(cols,Tt)*(.72+.42*rayd[Sx]**2)[:,None];edge=sm((Tt-.86)/.14)[:,None];c=c*(1+.35*edge)
        P['v'].append(p);P['f'].append(ff+o[0]);P['n'].append(nn);P['C'].append(c);P['W'].append(wf(p,s[Sx],Tt));P['x'].append(np.c_[Tt*flex,s[Sx],rayd[Sx],np.full(len(p),fid)]);P['AO'].append(np.clip(.55+Tt*1.6,0,1));o[0]+=len(p)
    def one(*bw):
        def w(p,s,t):
            W=np.zeros((len(p),len(bones)))
            for nme,fn in bw: W[:,ix(nme)]+=np.broadcast_to(fn(s,t),len(p))
            return W/np.maximum(W.sum(1,keepdims=True),1e-6)
        return w
    # tail: rays fan out of the peduncle; both lobes have their own two-bone chains
    fan=math.radians(S['fan']);hh=S['ped']*.86
    def troot(s): q=(1-2*s);return np.c_[q*0,ty+q*hh,np.full(len(s),zt+.012)+.03*(1-np.abs(q))]
    def ttip(s):
        q=(1-2*s);an=q*fan;L=TL*(S['fork']+(1-S['fork'])*np.abs(q)**S.get('forkp',1.2))*(1-.22*np.clip(np.abs(q)-.86,0,1)/.14);return np.c_[q*0,ty+np.sin(an)*L,zt-np.cos(an)*L]
    def tw(p,s,t):
        q=(1-2*s);W=np.zeros((len(p),len(bones)));u=sm((q+.35)/.7);a1=sm((t-.10)/.35);a2=sm((t-.45)/.4)
        W[:,ix('tail')]=1-a1
        for nme,w in(('tailU',u),('tailD',1-u)): W[:,ix(nme)]=w*a1*(1-a2);W[:,ix(nme+'2')]=w*a1*a2
        return W
    sheet(troot,ttip,S.get('tail_rays',22),tw,S['cT'],0,nv=24,ruffle=S.get('ruffle',.02),flex=1.0,curl=(0,0,0))
    # dorsal, anal
    def ridge(z0,z1,edge,h,lean,shape):
        def rt(s): z=z0+(z1-z0)*s;return np.c_[s*0,edge(z)-np.sign(h)*.014,z]
        def tp(s): q=rt(s);k=shape(s);q[:,1]+=h*k;q[:,2]-=lean*k**.8;return q
        return rt,tp
    cw=lambda p,s,t:chain(p[:,2]+t*.0)
    d=S['dorsal'];rt,tp=ridge(d['z0'],d['z1'],top,d['h'],d['lean'],d['shape']);sheet(rt,tp,d['rays'],cw,S['cD'],1,nv=14,flex=.6,ruffle=.010,notch=.075)
    d=S['anal'];rt,tp=ridge(d['z0'],d['z1'],bot,-d['h'],d['lean'],d['shape']);sheet(rt,tp,d['rays'],cw,S['cD'],2,nv=12,flex=.6,ruffle=.006)
    for s_,nme in((1,'L'),(-1,'R')):
        # pectoral
        def rt(s,s_=s_): return (pf+np.c_[-.006+s*0,(.5-s)*S['pec_w'],(.5-s)*-.01])*[s_,1,1]
        def tp(s,s_=s_):
            an=math.radians(18)-s*math.radians(92);L=PL*(1-.30*s)*(1-.25*(1-np.sin(np.clip(s*6+.5,0,1.571))));dz=-np.cos(an);dy=np.sin(an);return (pf+np.c_[.62*L*(1-.15*s),dy*L*.82-.02,dz*L*.80])*[s_,1,1]
        sheet(rt,tp,11,one(('mid',lambda s,t:np.clip(.25-t*3,0,1)),('fin'+nme,lambda s,t:1-sm((t-.30)/.4)),('fin'+nme+'2',lambda s,t:sm((t-.30)/.4))),S['cP'],3 if s_>0 else 4,bow=(s_*PL*.13,0,.0),flex=.55,normal=(s_*.8,0,.6),rib=.003,nv=14)
        # pelvic
        q=S['pelv'];z0=q['z'];y0=float(bot(z0)[0])
        def rt(s,s_=s_): return np.c_[s_*(q['x']+s*0),y0+.028+s*0,z0-(s-.5)*.05]
        def tp(s,s_=s_): L=q['L']*(1-.35*s);an=math.radians(-62)+s*math.radians(34);return rt(s)+np.c_[s_*.36*L,np.sin(an)*L,-np.cos(an)*L]
        sheet(rt,tp,7,cw,S['cP'],5,flex=.5,normal=(s_*.8,-.4,0),rib=.0025,nv=10)
    M={k:np.concatenate(x) for k,x in P.items()};g.add('fins',M['v'],M['f'],M['n'],W=M['W'],C=M['C'],AO=M['AO'],extra=M['x'])
    if 'extra' in S:S['extra'](g,bones,v,f,W)
    meta=dict(eye=dict(c=E.tolist(),r=ER),tail_len=TL,z=[float(v[:,2].min()),float(v[:,2].max())],y=[float(v[:,1].min()),float(v[:,1].max())])
    json.dump(meta,open(f"../out/{S['name']}.json",'w'));g.save(f"../out/{S['name']}.glb");print(S['name'],len(v),len(f),'fins',len(M['v']),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
