"""The carp's home: a painted porcelain jug asleep on the river bed, with a round window, sand floor and a collector's treasures."""
from aqua_kit import *
import time;t0=time.time()
CX,CY=-1.05,1.24;P=smoothprof([(-2.66,.70),(-2.60,.80),(-2.45,.90),(-2.2,1.10),(-1.75,1.34),(-1.15,1.42),(-.5,1.33),(.10,1.08),(.55,.80),(.85,.665),(1.10,.655),(1.35,.76),(1.52,.90),(1.60,.975)],190)
from scipy.interpolate import interp1d
o_=np.argsort(P[:,0]);Ro=interp1d(P[o_,0],P[o_,1],bounds_error=False,fill_value=(.7,.97));RI=lambda x:Ro(x)-.075
WX,WY,WR=-1.08,1.24,.98;seg=300
def body(prof,mat,inner,col=None):
    k=len(prof)-1;a=np.linspace(0,2*math.pi,seg+1);A_,J=np.meshgrid(a,np.arange(k+1),indexing='ij');A_=A_.ravel();J=J.ravel();x=prof[J,0].copy();r=prof[J,1]*(1+.004*np.sin(A_*3+1));v=np.c_[x,CY-np.cos(A_)*r,np.sin(A_)*r]
    d=np.c_[v[:,0]-WX,v[:,1]-WY];l=np.linalg.norm(d,axis=1);fr=v[:,2]>.35;near=fr&(np.abs(l-WR)<.030);v[near,:2]=np.c_[WX,WY]+d[near]/l[near,None]*WR;rr=(Ro(v[near,0])-(.075 if inner else 0));v[near,2]=np.sqrt(np.maximum(rr**2-(v[near,1]-CY)**2,0))
    l=np.linalg.norm(np.c_[v[:,0]-WX,v[:,1]-WY],axis=1);cut=fr&(l<WR-.004);f=gridf(seg,k);n=vn(v,f);ax=np.c_[v[:,0]*0,v[:,1]-CY,v[:,2]]
    if (n*ax).sum()*(-1 if inner else 1)<0:f=f[:,::-1];n=-n
    f=f[~cut[f].any(1)];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(prof,axis=0),axis=1))];n=seam(v,n,seg,k);put(mat,v,f,np.c_[A_/(2*math.pi),L[J]/L[-1]],np.ones(3) if col is None else lin(col),n=n)
body(P,'porc',False);q=P.copy();q[:,1]-=.075;q=q[(q[:,0]>-2.52)];body(q,'porcin',True,'#a9c2cf')
white='#eef3f8';blue='#2348a8'
# foot disc, lip ring, window ring
for x,r,s in((-2.665,.70,1),(-2.52,.80,0)):
    a=np.linspace(0,2*math.pi,80);R_=np.linspace(0,1,10);v=np.concatenate([np.c_[np.full(10,x),CY-math.cos(t)*R_*r,math.sin(t)*R_*r] for t in a]);f=gridf(79,9);n=vn(v,f)
    if n[:,0].sum()*(-1 if s else 1)<0:f=f[:,::-1]
    put('porcin',v,f,None,lin(white))
a=np.linspace(0,2*math.pi,160);tube(np.c_[np.full(160,1.600),CY-np.cos(a)*.938,np.sin(a)*.938],.050,16,True,white,'porcin');tube(np.c_[np.full(160,1.632),CY-np.cos(a)*.955,np.sin(a)*.955],.030,12,True,blue,'porcin')
a=np.linspace(0,2*math.pi,220);wx=WX+np.cos(a)*WR;wy=WY+np.sin(a)*WR;wz=np.sqrt(np.maximum(RI(wx)**2-(wy-CY)**2,0));tube(np.c_[wx,wy,wz+.040],.062,18,True,white,'porcin',up=(0,0,1));
for d_,rr in((.052,.016),(-.05,.011)):tube(np.c_[WX+np.cos(a)*(WR+d_),WY+np.sin(a)*(WR+d_),wz+.040+(.050 if d_>0 else .054)],rr,8,True,blue,'porcin',up=(0,0,1))
# handle, painted with leaves of cobalt
from scipy.interpolate import CubicSpline
hp=np.array([(-1.35,2.60,0),(-1.05,2.80,0),(-.55,3.06,0),(.05,3.12,0),(.55,2.84,0),(.80,2.38,0),(.72,1.98,0)]);t=np.linspace(0,1,160);path=CubicSpline(np.linspace(0,1,7),hp)(t);w=.115+.05*np.exp(-(t/.07)**2)+.05*np.exp(-((1-t)/.07)**2)
v=tube(path,w,40,False,'#ffffff','porc',up=(0,0,1));q=M['porc'][-1];ang=np.repeat(np.linspace(0,1,41),160);tt=np.tile(t,41);q['uv']=np.c_[tt*.86,.7415+.094*np.abs(((ang*2)%1)*2-1)]
q['v'][:,2]*=1.25
# ---------------- sand in the jug -------------------------------------------
nx,nq=120,80;X,Qz=np.meshgrid(np.linspace(-2.44,.62,nx+1),np.linspace(-1,1,nq+1),indexing='ij');X=X.ravel();Qz=Qz.ravel()
sandy=lambda x,z:.50+.05*fbm(np.c_[x*1.5,x*0,z*1.5],3,12)+.10*np.exp(-((x+1.5)/.5)**2)*np.exp(-((z+.2)/.5)**2)-.10*np.clip((x+.1)/.7,0,1)+.012*np.sin(x*16+z*4)
y=sandy(X,Qz*0+Qz*.9);hw=np.sqrt(np.maximum((RI(X)-.005)**2-(y-CY)**2,.0));Z=Qz*hw;y=sandy(X,Z);v=np.c_[X,y,Z];put('sand',v,gridf(nx,nq,flip=True),v[:,[0,2]],lin('#ffd58a')*(.9+.2*fbm(v*2,3,6))[:,None]);IN=lambda x,z,d=0:np.array([x,float(sandy(np.array([x]),np.array([z]))[0])+d,z])
yk=np.linspace(0,1,14);xs=np.linspace(-2.0,-.10,90);V=[]
for x in xs:
    hw_=.8
    for _ in range(6):y1=float(sandy(np.array([x]),np.array([hw_]))[0]);hw_=math.sqrt(max((float(RI(x))-.005)**2-(y1-CY)**2,.01))
    yy=y1+(.16-y1)*yk;V.append(np.c_[np.full(14,x),yy,np.sqrt(np.maximum((float(RI(x))-.005)**2-(yy-CY)**2,.01))])
V=np.concatenate(V);f=gridf(89,13);n=vn(V,f)
if n[:,2].sum()<0:f=f[:,::-1]
lay=.80+.16*np.sin(V[:,1]*60+3*fbm(V*2,2,3));put('sand',V,f,V[:,[0,1]],lin('#f0c070')*lay[:,None])
# a pane of thin glass in the window
rr=np.linspace(0,1,16);aa=np.linspace(0,2*math.pi,90);V=np.concatenate([np.c_[WX+math.cos(t)*rr*WR,WY+math.sin(t)*rr*WR,rr*0] for t in aa]);V[:,2]=np.sqrt(np.maximum(Ro(V[:,0])**2-(V[:,1]-CY)**2,0))-.02;f=gridf(89,15);n=vn(V,f)
if n[:,2].sum()<0:f=f[:,::-1]
put('glass',V,f)
# ---------------- pocket watch ----------------------------------------------
gd='#ffc94a';m=mark();v,f,uv,n=lathe(smoothprof([(.001,-.05),(.20,-.05),(.255,-.03),(.27,.0),(.258,.030),(.245,.036),(.232,.024),(.225,.012)],60),72);put('gold',v,f,uv,lin(gd),n=n);v,f,uv,n=lathe([(.001,.012),(.10,.012),(.228,.012)],60);put('face',v,f,uv,lin('#fff6de'),n=n)
for i in range(12):
    a=i*math.pi/6;L=.050 if i%3==0 else .030;w_=.0095 if i%3==0 else .006;c=np.array([math.sin(a),0,math.cos(a)])*(.200-L/2)+[0,.016,0];plank(c,L,w_*2,.006,3,R=rot(0,math.degrees(a)+90,0),mat='face',c='#2a2238',q=.5)
tube([(0,.0,.27),(0,.0,.33)],.030,14,False,gd,'gold');ball('gold',(0,0,.345),(.042,.036,.026),gd);a=np.linspace(0,2*math.pi,40);tube(np.c_[np.cos(a)*.055,a*0,.415+np.sin(a)*.055],.012,10,True,gd,'gold')
WT=IN(-1.62,.02,.255);WRm=rot(66,10,0)@rot(0,180,0);place(m,WT,WRm)
# ---------------- treasures --------------------------------------------------
def button(t,R,s,col,holes=4):
    c=Clay();c.ell((0,0,0),(1,.20,1),k=.05);c.ell((0,.26,0),(.70,.16,.70),k=.10,op=1)
    for i in range(holes):
        a=i*2*math.pi/holes+.78;c.cone((math.cos(a)*.24,-.5,math.sin(a)*.24),(math.cos(a)*.24,.5,math.sin(a)*.24),.095,.095,k=.04,op=1)
    m=mark();clay_put('shell',c,(-1.1,-.3,-1.1),(1.1,.3,1.1),.034,5000,base=col);place(m,t,R,s)
g=np.random.default_rng(8)
for (x,z,s,c) in[(-.95,.55,.085,'#8a58c8'),(-.52,.62,.070,'#3a78c0'),(-1.42,.74,.095,'#b07a48'),(-1.02,-.35,.07,'#e05a5a'),(-.35,.10,.06,'#e0b040')]:button(IN(x,z,.022),rot(g.uniform(-10,16),g.uniform(0,90),g.uniform(-10,10)),s,c,4 if s<.09 else 4)
for i,(x,z,s,c) in enumerate([(-1.22,.60,.085,'#7ae0c8'),(-.66,.45,.10,'#58d8a0'),(-.80,.80,.06,'#5ad0e8'),(-1.75,.62,.07,'#58c8e0'),(-.30,.42,.055,'#a0e8c0'),(-1.12,.84,.045,'#40c8b8')]):rockblob(IN(x,z,.02),(s*1.3,s*.42,s*.85),700+i,amp=.10,sub=14,ry=g.uniform(0,180),mat='seaglass',tint=c,freq=1.)
scallop(IN(-.42,-.22,.10),rot(52,-20,0),.16,'#f0a890','#fff0e4');scallop(IN(-1.22,-.12,.10),rot(56,25,0),.11,'#d05a88','#f8c0d0');conch(IN(-.72,.02,.09),rot(84,40,0),.15,'#b0a8a0','#f4ece0');scallop(IN(-1.68,.82,.02),rot(-6,30,0),.07,'#e8b8a0','#ffffff')
for i in range(26):x,z=g.uniform(-2.1,.2),g.uniform(-.7,.86);s=g.uniform(.012,.03);rockblob(IN(x,z,s*.3),(s*1.3,s*.8,s),720+i,sub=8,amp=.1,mat='shell',tint=['#d8c8b0','#c0a898','#f0e0d0'][i%3])
ball('pearl',IN(-1.92,.42,.05),.055,'#d8fff4',24,16)
# amber float: the night lamp, hung on a rope inside
LP=np.array([-.60,1.76,-.10]);tube([(LP[0],2.50,LP[2]),(LP[0]+.01,2.2,LP[2]),(LP[0],LP[1]+.15,LP[2])],.016,8,False,'#d9b078','cloth');ball('lamp',LP,.125,'#ffc060',32,22)
for k in range(4):a=np.linspace(0,2*math.pi,50);q=k*math.pi/4;tube(LP+np.c_[np.cos(a)*math.cos(q),np.sin(a),np.cos(a)*math.sin(q)]*.136,.008,6,True,'#c89a60','cloth')
a=np.linspace(0,2*math.pi,50);tube(LP+np.c_[np.cos(a),a*0,np.sin(a)]*.137,.009,6,True,'#c89a60','cloth')
# ---------------- river bed --------------------------------------------------
def floor_h(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P_=np.c_[x,x*0,z];jug=np.exp(-((z/1.3)**4))*np.exp(-(np.clip(np.abs(x+.6)-1.9,0,None)/.5)**2)
    return .16*fbm(P_*.55,3,41)+.03*fbm(P_*3,3,42)-.02*jug+.42*np.clip((np.hypot(x*.62,z)-3.0)/3,0,1)**1.4*(z<1)+.16*np.exp(-(((z-1.25)/.30)**2))*np.exp(-((x+1.2)/1.2)**4)
G=lambda x,z,dy=0:np.array([x,float(floor_h(x,z)[0])+dy,z]);N=250;X,Z=np.meshgrid(np.linspace(-7,7,N+1),np.linspace(-7,5.6,N+1),indexing='ij');X=X.ravel();Z=Z.ravel();v=np.c_[X,floor_h(X,Z),Z];mu=sm(fbm(v*.8,3,60)+.55)[:,None];put('sand',v,gridf(N,N,flip=True),v[:,[0,2]]/2.6,(lin('#c8a468')*mu+lin('#7c7a4e')*(1-mu))*(.85+.25*fbm(v*2.2,3,61))[:,None])
for c,r,s,t in[((2.9,.0,-1.2),(.9,.6,.7),1,'#5f7a6e'),((-3.5,.0,-.5),(.8,.8,.8),2,'#5a7672'),((3.6,.1,1.2),(.8,.6,.7),3,'#67806a'),((-3.1,-.05,2.0),(.7,.42,.5),4,'#6a7a62'),((1.9,-.05,2.2),(.5,.26,.36),5,'#7c8468'),((-1.9,-.08,2.4),(.42,.22,.3),6,'#7a8066'),((-4.8,.4,-3.2),(1.6,1.6,1.2),7,'#4a6a72'),((4.6,.4,-3.4),(1.7,1.4,1.2),8,'#4a6a72'),((.6,.0,-3.6),(1.3,.8,.9),9,'#4a6a72')]:rockblob(c,r,s,tint=t)
for i in range(80):
    x,z=g.uniform(-3.6,3.6),g.uniform(.9,4.0)
    if z<1.5 and -2.7<x<1.5:continue
    s=g.uniform(.018,.075);rockblob(G(x,z,s*.25),(s*1.3,s*.7,s),800+i,sub=10,amp=.12,ry=g.uniform(0,180),mat='rock',tint=['#a89878','#8a9078','#b8a898','#787a70'][i%4])
# driftwood roots reaching in from the right
c=Clay();R0=np.random.default_rng(5)
def root(p,d,L,r,n):
    p=np.array(p,float);d=np.array(d,float)
    for i in range(6):
        e=d+R0.normal(0,.26,3)*[1,.8,1];e/=np.linalg.norm(e);q=p+e*L/6;c.cone(p,q,r,r*.88,k=r*.8);p=q;d=e*.8+d*.2+np.array([0,-.06,0]);r*=.88
        if n and i in(1,3):b=d+R0.normal(0,.6,3)*[.5,1,1];b[0]=-abs(b[0]);root(p,b/np.linalg.norm(b),L*.62,r*.66,n-1)
root((4.6,2.1,.7),(-.95,-.62,.0),2.7,.24,2);root((4.7,1.2,.9),(-1,-.42,.12),2.5,.18,2)
clay_put('bark',c,(1.2,-.35,-1.6),(4.9,2.6,2.6),.036,34000,base='#8a6444',colf=lambda v,n:(.75+.45*fbm(v*np.array([3,16,16]),3,5,ridge=True))[:,None],post=lambda v:v+vn_noise(v*.7,5,.022),uvs=1.2)
# ---------------- weeds -------------------------------------------------------
KC=['#4a9a3c','#2f8a50','#6fae3c','#2a7a4e','#86b448']
def pondweed(c,H,n_,s,col,seed):   # stem with pairs of leaves
    q=np.random.default_rng(seed);t=np.linspace(0,1,40);p=np.c_[c[0]+.14*np.sin(t*5+seed)*t,c[1]+H*t,c[2]+.10*np.cos(t*4+seed)*t];ph=q.random();tube(p,.016*(1-.6*t),7,False,col,'kelp');M['kelp'][-1]['x']=np.c_[np.tile(t,8),np.full(320,ph),np.zeros(320),np.zeros(320)]
    for i in range(n_):
        k=int(4+35*i/n_);a=i*2.4+q.uniform(-.3,.3);l=s*(1-.45*k/40)*q.uniform(.85,1.15);u=np.linspace(0,1,14);d=np.array([math.cos(a),0,math.sin(a)*.8]);pp=p[k]+d*l*u[:,None]+np.array([0,1,0])*(l*(.75*u-.55*u**2))[:,None];ribbon(pp,l*.17*np.sin(np.clip(u*.96+.04,0,1)*math.pi)**.7,col,'kelp',i,ruf=.12,seg=4,yaw=a+1.57,phase=ph,xs=t[k]+u*.06)
for i,(x,z,H) in enumerate([(-3.05,-.6,2.9),(-2.85,.75,2.1),(-3.35,.2,2.4),(-2.5,-1.5,3.0),(2.75,-1.4,2.2),(-3.0,1.35,1.3)]):pondweed(G(x,z,-.03),H,30,.30,KC[i%5],i)
for i in range(16):x,z=-2.2+g.uniform(-.8,.8),-1.75+g.uniform(-.3,.3);kelp(G(x,z,-.03),g.uniform(1.9,3.2),g.uniform(.05,.09),KC[i%5],i,(g.uniform(-.3,.3),0))
for i in range(14):x,z=2.55+g.uniform(-.55,.8),-.2+g.uniform(-.7,.6);kelp(G(x,z,-.03),g.uniform(1.2,2.7),g.uniform(.045,.08),KC[(i+1)%5],40+i,(g.uniform(-.2,.2),0))
for cx,cz,n_,h0 in((-1.55,2.2,8,.55),(1.35,2.35,8,.62),(2.3,2.5,7,.55),(-2.75,2.55,7,.6),(.5,3.1,5,.35)):
    for i in range(n_):x,z=cx+g.uniform(-.22,.22),cz+g.uniform(-.14,.14);kelp(G(x,z,-.03),g.uniform(.5,1.15)*h0,g.uniform(.020,.034),['#3fae94','#58b848','#2f9a7a'][(i+int(cz*2))%3],90+i+int(cx*9),(g.uniform(-.15,.15),0),.05,24)
for i in range(18):   # inside the jug, behind the window
    s=-1 if i<10 else 1;x=-1.05+s*g.uniform(.62,.92);z=g.uniform(-.55,-.1);y0=IN(x,z)[1];kelp((x,y0-.02,z),min(g.uniform(.9,1.6),(CY+math.sqrt(max(RI(x)**2-z*z,.1)))-y0-.12),g.uniform(.035,.055),KC[i%5],150+i,(-s*g.uniform(-.05,.12),0),.05)
print('WATCH',WT.round(4).tolist(),WRm.T.ravel().round(4).tolist())
save('jug',[dict(group='A',type='AREA',loc=(1.2,5.0,.4),to=(.4,0,.3),energy=420,col=(.50,.95,.86),size=3.2),dict(group='A',type='AREA',loc=(-.5,2.6,6.6),to=(-.4,1.,0),energy=95,col=(.40,.72,.90),size=3.4),
 dict(group='B',type='POINT',loc=tuple(LP+[-.02,-.17,.10]),energy=48,col=(1,.62,.26),size=.10)],{'lamp':('B',5.)},skip=['glass'],world=(.008,.026,.034),albedo=dict(rock=.75,sand=.8,porc=.85,porcin=.85))
print(round(time.time()-t0,1),'s')
