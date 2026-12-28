import forms
from forms import *
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
forms.LOD=.45;lin=srgb; Y0=np.eye(3)
# ---------------- river line: x, z, half width -------------------------------
K=np.array([(3,-62,1.3),(4,-44,1.3),(1.0,-31,1.4),(-1.3,-21.5,1.45),(1.0,-13.5,1.5),(2.3,-7,1.7),(.3,-1.2,2.0),(-1.6,4,2.7),(-2.2,9,4.1),(-2.5,15,6.2),(-2.5,24,8.5)],float)
rs=CubicSpline(K[:,1],K[:,[0,2]]);rz=np.linspace(-62,24,900);rp=np.c_[rs(rz)[:,0],rz];rw=rs(rz)[:,1];tr=cKDTree(rp)
def river(x,z):   # signed distance to the bank (negative in the water), index along the line
    d,i=tr.query(np.c_[x,z]);nz=.28*fbm(np.c_[x*.45,x*0,z*.45],3,7)+.07*fbm(np.c_[x*1.7,x*0,z*1.7],2,8);return d-rw[i]+nz*np.clip(rw[i]/2,0.5,1.4),i
sx0,sz0=-5.2,-7.2;DEN=(-8.6,-1.6);HED=(6.7,5.9)
def height(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));s,_=river(x,z);P=np.c_[x,x*0,z]
    bank=.34*(1-np.exp(-np.clip(s,0,None)*2.6))+.10*np.clip(s,0,6)**.8
    h=np.where(s>0,bank,-1.15*(1-np.exp(np.clip(s,None,0)*.95)))
    away=np.clip((s-2)/7,0,1)
    h+=away*(.55*fbm(P*.16,3,21)+.16*fbm(P*.5,3,22))
    far=np.clip((-z-14)/34,0,1);side=np.clip((np.abs(x-1)-9)/16,0,1);h+=away*(far**1.4*5.5*(.55+.6*fbm(P*.075+3,2,23))*np.clip((s-3)/10,0,1)+side**1.6*4.2*(1+.4*fbm(P*.12,2,24)))
    r=np.hypot((x-DEN[0]),(z-DEN[1])*1.05);h+=2.9*np.exp(-(r/2.75)**4)*(1+.12*fbm(P*.9,2,25))
    r=np.hypot(x-HED[0],z-HED[1]);h+=.85*np.exp(-(r/1.9)**2)
    return h
H1=lambda x,z:float(height(x,z)[0])
def ground(nx,nz,X,Z):
    xx,zz=np.meshgrid(X,Z,indexing='ij');x=xx.ravel();z=zz.ravel();return x,z
# denser near the camera
gx=np.r_[np.linspace(-46,-13,30,endpoint=False),np.linspace(-13,13,170,endpoint=False),np.linspace(13,46,30)];gz=np.r_[np.linspace(-62,-20,50,endpoint=False),np.linspace(-20,14,200,endpoint=False),np.linspace(14,20,8)]
x,z=ground(0,0,gx,gz);s,_=river(x,z);h=height(x,z)
# hollow for the den mouth: push the front of the mound in
dm=np.array([DEN[0]+1.35,DEN[1]+2.0]);dd=np.array([.50,.866])
v=np.c_[x,h,z];P=np.c_[x,x*0,z]
nz1=fbm(P*.35,3,31);nz2=fbm(P*2.2,2,32)
g1,g2,g3=lin('#5f8f35'),lin('#86ad3e'),lin('#3f7034');m=np.clip(.5+.6*nz1,0,1)[:,None];m2=np.clip(.5+.7*nz2,0,1)[:,None]
c=(g1*(1-m)+g2*m)*(1-.35*m2)+g3*.35*m2
soil=lin('#6f5a44');sand=lin('#a98a5c');bk=np.clip(1-(s-.02)/.30,0,1)[:,None]*(s>-.4)[:,None];c=c*(1-bk)+soil*bk*(1+.25*nz2[:,None])
bed=np.clip(-s/.35,0,1)[:,None];c=c*(1-bed)+(sand*(1-np.clip(-h/1.1,0,1))[:,None]+lin('#3c6f66')*np.clip(-h/1.1,0,1)[:,None])*bed
grass=np.clip((s-.10)*4,0,1)*np.clip(1.1+.5*nz1,.35,1)
# paths between homes
def path(pts,w):
    global c,grass
    pts=np.array(pts,float);t=np.linspace(0,1,200);cs=CubicSpline(np.linspace(0,1,len(pts)),pts)(t);d,_=cKDTree(cs).query(np.c_[x,z]);a=np.clip((w+.10*nz2+.10*nz1-d)/.22,0,1);c=c*(1-a[:,None]*.85)+lin('#a08a66')*(1+.15*nz2[:,None])*a[:,None]*.85;grass=grass*(1-a)
path([(-6.6,1.6),(-5.2,2.4),(-4.5,-.6),(-4.9,-5),(-4.6,-9),(-3.2,-12)],.30);path([(5.4,.9),(4.6,-1.4),(5.2,-4.4),(5.6,-6.2),(4.6,-9.0),(4.2,-11.2)],.32);path([(5.4,.9),(4.9,3.0),(4.6,5.6),(5.0,7.6)],.26);path([(4.9,-1.0),(4.0,-1.6),(3.0,-1.6)],.28);path([(-7.3,.5),(-6.9,1.3),(-6.4,1.7)],.8);path([(-2.6,-1.4),(-3.6,-1.2),(-4.5,-.6)],.28)
for hx,hz,hr in((dm[0]-.2,dm[1]-.3,1.15),(-4.55,1.35,.85),(4.9,-13.0,1.9),(6.4,-7.6,1.3),(7.7,-1.0,2.3),(HED[0]-.6,HED[1]+1.2,.8),(sx0,sz0,.3)):
    fr_=np.clip((hz-.25-z)*3,0,1)*1.2 if hr==1.15 else 0;kk=np.clip((np.hypot(x-hx,z-hz)+fr_-hr+.12*nz2)*4,0,1);grass=grass*kk;ek=(1-np.clip((np.hypot(x-hx,z-hz)+fr_-hr-.10+.25*nz2)*2.5,0,1))[:,None]*.88;c=c*(1-ek)+lin('#75603f')*(.85+.35*nz2[:,None])*ek
put('ground',v,gridf(len(gx)-1,len(gz)-1,flip=True),np.c_[x/3,z/3],np.clip(c,0,1),fur=grass)
# ---------------- water surface: u across, v along, depth ---------------------
nu=36;zz=np.linspace(-60,21,520);cx=rs(zz);cen=np.c_[cx[:,0],zz];T_=np.gradient(cen,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);N_=np.c_[-T_[:,1],T_[:,0]];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]
U_=np.linspace(-1,1,nu+1);w=cx[:,1]+.75;pt=cen[:,None,:]+N_[:,None,:]*(U_[None,:,None]*w[:,None,None]);px=pt[...,0].ravel();pz=pt[...,1].ravel();dep=-height(px,pz);sd,_=river(px,pz)
xt=np.c_[np.clip(dep,0,2),np.clip(-sd,0,4),np.repeat(cx[:,1],nu+1)/3,np.repeat(np.arctan2(T_[:,0],T_[:,1]),nu+1)*0+2]
put('water',np.c_[px,px*0,pz],gridf(len(zz)-1,nu),np.c_[np.tile(U_,len(zz))*np.repeat(w,nu+1),np.repeat(L,nu+1)],[.2,.5,.6],x=xt,n=np.tile([0,1.,0],(len(px),1)))
# flow direction goes into colour
M['water'][0]['c']=np.c_[np.repeat(T_[:,0],nu+1)*.5+.5,np.repeat(T_[:,1],nu+1)*.5+.5,px*0]
# ---------------- helpers for buildings ---------------------------------------
def fr(x,z,yaw,dy=0): return (rot(0,yaw,0),np.array([x,H1(x,z)+dy,z]))
def W_(p,F): return np.asarray(p,float)@F[0].T+F[1]
def box(p,s,F,mat='plaster',col='#f0e2c4',R=np.eye(3),bev=.03,n=8,wob=.0,seed=0):
    # rounded box from a cube-sphere; soft edges catch the light
    q=np.linspace(-1,1,n+1);s=np.array(s,float)/2
    for ax in range(3):
        for sg in(-1,1):
            a,b=np.meshgrid(q,q,indexing='ij');P=np.zeros((a.size,3));P[:,ax]=sg;P[:,(ax+1)%3]=a.ravel();P[:,(ax+2)%3]=b.ravel()
            e=np.abs(P)*s;inn=np.sign(P)*np.minimum(e,s-bev);d=P*s-inn;ln=np.linalg.norm(d,axis=1,keepdims=True);nn=np.where(ln>1e-9,d/np.maximum(ln,1e-9),0);Q=inn+nn*bev
            fa=P*0;fa[:,ax]=sg;nn=np.where((np.abs(P)*s>s-bev+1e-6).sum(1,keepdims=True)>1,nn,fa)
            if wob:Q+=nn*(wob*fbm(Q*3+seed,2,seed))[:,None]
            f=gridf(n,n);cr=np.cross(Q[f[0,1]]-Q[f[0,0]],Q[f[0,2]]-Q[f[0,0]])
            mid=f[len(f)//2+n];cr=np.cross(Q[mid[1]]-Q[mid[0]],Q[mid[2]]-Q[mid[0]])
            if cr[ax]*sg<0:f=f[:,::-1]
            uv=np.c_[Q[:,(ax+1)%3],Q[:,(ax+2)%3]] if ax!=0 else np.c_[Q[:,2],Q[:,1]]
            Qw=W_(Q@R.T+np.array(p,float),F);put(mat,Qw,f,uv,lin(col) if isinstance(col,str) else col,n=nn@R.T@F[0].T)
def window(p,w,h,F,yaw=0,lit=1.,seed=0):
    R=rot(0,yaw,0);box(p,(w,h,.05),F,'window','#ffcf7a',R=R,bev=.01,n=2);M['window'][-1]
    for q in M['window'][-6:]:q['x'][:,0]=seed
    p=np.array(p,float);t=.055
    for d,s in(((0,h/2+t/2,.02),(w+.16,t,.10)),((0,-h/2-t/2,.03),(w+.20,t,.16)),((w/2+t/2,0,.02),(t,h,.10)),((-w/2-t/2,0,.02),(t,h,.10)),((0,0,.025),(.03,h,.05)),((0,0,.025),(w,.03,.05))): box(p+R@np.array(d),s,F,'wood',np.array([1,.85,.7])*.9,R=R,bev=.012,n=3)
def thatch(p,L,W,H,F,seed,col='#c79a4e',mat='thatch',over=.28,bul=.10):
    # thick rounded roof: straw is added at run time as real blades (fur channel)
    na,nb=60,46;a,b=np.meshgrid(np.linspace(-1,1,na+1),np.linspace(-1,1,nb+1),indexing='ij');a=a.ravel();b=b.ravel()
    X_=a*(L/2+over);t=np.abs(b);y=H*(1-t**1.12)-over*.35*t+bul*np.sin(np.pi*t)+.05*fbm(np.c_[a*3,b*3,a*0+seed],3,seed)-.14*np.clip(np.abs(a)-.86,0,1)*4*(1-t)*.6;Z_=b*(W/2+over)
    v=np.c_[X_,y+.17,Z_];f=gridf(na,nb,flip=True);cc=lin(col)*(.8+.35*fbm(v*2,3,seed+1))[:,None];put(mat,W_(v+np.array(p),F),f,np.c_[X_,b*1.4],cc,fur=np.ones(len(v)))
    v2=np.c_[X_*.985,y-.05,Z_*.97];put(mat,W_(v2+np.array(p),F),f[:,::-1],None,lin(col)*.35)
    # rim closing the two skins
    ring=np.r_[np.arange(nb+1),(np.arange(1,na+1))*(nb+1)+nb,na*(nb+1)+np.arange(nb-1,-1,-1),np.arange(na-1,-1,-1)*(nb+1)];rv=np.r_[v[ring],v2[ring]];k=len(ring);ff=np.array([(i,i+1,k+i) for i in range(k-1)]+[(i+1,k+i+1,k+i) for i in range(k-1)]);cr=vn(rv,ff)
    if (cr*(rv-[0,rv[:,1].mean(),0])).sum()<0:ff=ff[:,::-1]
    put(mat,W_(rv+np.array(p),F),ff,None,lin(col)*.75,fur=np.full(len(rv),.7))
def shingles(p,L,W,H,F,seed,cols=('#a5532f','#b8643a','#8f452a'),over=.22,row=.17,wd=.20):
    sl=math.hypot(W/2+over,H*(1+2*over/W));ang=math.atan2(H,W/2);rg=np.random.default_rng(seed);nr=int(sl/row)
    for sd in(-1,1):
        for i in range(nr+1):
            d=i*row;zc=sd*(d*math.cos(ang));y=H-d*math.sin(ang);k=int((L+2*over)/wd)
            for j in range(k+1):
                xx=-(L/2+over)+(j+.5*(i%2))*wd; 
                if xx>L/2+over: continue
                box((p[0]+xx,p[1]+y+.045+rg.uniform(0,.012),p[2]+zc+sd*row*.35*math.cos(ang)),(wd*.95,.035,row*1.55),F,'shingle',lin(cols[rg.integers(len(cols))])*rg.uniform(.85,1.12),R=rot(sd*math.degrees(ang)+rg.uniform(-2,2)+sd*5,rg.uniform(-3,3),0),bev=.014,n=2)
    box((p[0],p[1]+H+.07,p[2]),(L+2*over,.09,.16),F,'wood','#8a6a50',bev=.03,n=4)
def gable(p,L,W,h,H,F,col,mat):
    for s in(-1,1):
        t=np.linspace(-1,1,25);v=[];
        for b in t: v+= [(s*L/2,0,b*W/2),(s*L/2,max(.001,H*(1-abs(b))),b*W/2)]
        v=np.array(v)+np.array(p);f=np.array([q for i in range(24) for q in((2*i,2*i+1,2*i+2),(2*i+2,2*i+1,2*i+3))]);cr=np.cross(v[f[0,1]]-v[f[0,0]],v[f[0,2]]-v[f[0,0]])
        if cr[0]*s<0:f=f[:,::-1]
        put(mat,W_(v,F),f,np.c_[v[:,2],v[:,1]],lin(col) if isinstance(col,str) else col,n=np.tile(np.array([s,0,0.])@F[0].T,(len(v),1)))
seedc=[1000]
def pl(p,L,W,H,F,R=np.eye(3),c=1.):
    seedc[0]+=1;plank(p,L,W,H,seedc[0]%97,R=R,c=c,F=F)
def fence(pts,h=.75):
    pts=np.array(pts,float)
    for a,b in zip(pts[:-1],pts[1:]):
        L=np.linalg.norm(b-a);n=max(1,int(round(L/1.0)));yaw=-math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n+1):
            q=a+(b-a)*i/n;pl((0,h/2-.1,0),h+.2,.11,.11,(rot(0,yaw+7*math.sin(i*5),0),np.array([q[0],H1(*q),q[1]])),R=rot(0,0,90),c=.75)
        for i in range(n):
            q0=a+(b-a)*i/n;q1=a+(b-a)*(i+1)/n;y0=H1(*q0);y1=H1(*q1);l=np.linalg.norm(q1-q0);tl=math.degrees(math.atan2(y1-y0,l))
            for hh in(.34,.62): pl((0,hh+(y0+y1)/2,.07),l+.12,.09,.05,(rot(0,yaw,0),np.array([(q0[0]+q1[0])/2,0,(q0[1]+q1[1])/2])),R=rot(0,0,tl+2*math.sin(i*3+hh*9)),c=.9)
# ---------------- bear den: stone mouth in the hill -----------------------------
yaw=math.degrees(math.atan2(dd[0],dd[1]));F=(rot(0,yaw,0),np.array([dm[0],H1(*dm)-.05,dm[1]]))
for i in range(13):
    a=math.pi*(i/12);r=1.0+.05*math.sin(i*3);p=W_((-r*math.cos(a)*1.08,r*math.sin(a)*1.12+.02,.05-.12*math.sin(a)),F);rockblob(p,(.36,.33,.42),700+i,sub=16,amp=.2,rx=i*20,ry=i*40,tint='#9c948c',mossy=.5,mat='stone')
v,f,n,uv=sphere((0,.35,-.35),(1.04,1.08,1.1),40,26);put('dark',W_(v,F),f[:,::-1],None,[.05,.03,.02],n=-n@F[0].T)
for i,(a,b,s) in enumerate(((-1.5,.5,.28),(1.45,.55,.22),(1.75,.2,.16),(-1.9,.2,.15))): rockblob(W_((a,.05,b),F),(s*1.2,s*.8,s),730+i,sub=12,tint='#a39a90',mossy=.4,mat='stone')
# ---------------- dog kennel ------------------------------------------------------
F=fr(-4.55,1.35,24)
for i in range(6):
    for s in(-1,1): pl((s*.62,.13+i*.165,0),1.35,.155,.05,F,R=rot(90,90,0)@rot(0,0,0),c=1.05)
for i in range(6): pl((0,.13+i*.165,-.66),1.25,.155,.05,F,R=rot(90,0,0),c=1.)
for s in(-1,1):
    for i in range(6): pl((s*.475,.13+i*.165,.66),.30,.155,.05,F,R=rot(90,0,0),c=1.1)
box((0,.58,.60),(1.2,1.02,.02),F,'dark',[.03,.018,.012],n=2)
Fk=(F[0]@rot(0,90,0),F[1]);gable((0,1.08,0),1.36,1.30,0,.62,Fk,np.array([1,.86,.66])*.95,'wood')
for a in np.linspace(math.pi,0,13): box((math.cos(a)*.35,.72+math.sin(a)*.34,.69),(.05,.10,.05),F,'wood',[.9,.7,.5],R=rot(0,0,math.degrees(a)),bev=.012,n=2)
for s in(-1,1): pl((s*.36,.38,.69),.70,.06,.05,F,R=rot(0,0,90),c=.8)
shingles((0,1.10,0),1.36,1.30,.64,Fk,3,cols=('#9b5a33','#b06d40','#84492a'),over=.16,row=.20,wd=.24)
# bone sign
b_=[(.0,1.40,.74)];tube(np.linspace(W_((-.13,1.37,.73),F),W_((.13,1.37,.73),F),5),.026,10,False,'#f5e8cf','plaster')
for s in(-1,1):
    for t in(-1,1): v,f,n,uv=sphere((s*.15,1.37+t*.028,.73),.037,16,10);put('plaster',W_(v,F),f,None,lin('#f5e8cf'),n=n@F[0].T)
v,f,uv,n=lathe(smoothprof([(.001,.03),(.12,.03),(.15,.10),(.19,.10),(.20,.0),(.21,-.0)],20),32,(0,0,0));put('clay',W_(v+[.95,.04,.75],F),f,None,lin('#4d86a8'),n=n@F[0].T)
# ---------------- stork nest on a pole ----------------------------------------------
sx,sz=-5.2,-7.2;y=H1(sx,sz);log((sx,y-.2,sz),(sx+.06,y+4.9,sz),.15,900)
for a in(0,90,180,270):
    q=math.radians(a+20);log((sx+.03,y+4.1,sz),(sx+.03+.62*math.cos(q),y+4.85,sz+.62*math.sin(q)),.05,910+a)
def sticks(c,R,h,n,seed,rr=.017,bowl=True,mat='wood',L=(.7,1.3)):
    rg=np.random.default_rng(seed)
    for i in range(n):
        a=rg.uniform(0,6.283);t=rg.uniform(0,1);rad=R*(.72+.36*t)*(1+rg.uniform(-.08,.08));p=np.array(c)+[math.cos(a)*rad,h*t,math.sin(a)*rad];d=np.array([-math.sin(a),rg.uniform(-.22,.22),math.cos(a)])+rg.normal(0,.20,3);d/=np.linalg.norm(d);l=rg.uniform(*L)*R;tt=np.linspace(-.5,.5,5);pp=p+d*l*tt[:,None]-np.array([math.cos(a),0,math.sin(a)])*(tt**2*l*l*.55/R)[:,None]
        tube(pp,rr*rg.uniform(.6,1.4)*np.array([.5,.9,1,.9,.5]),5,False,lin('#a48d6c')*rg.uniform(.55,1.25),mat,1.)
sticks((sx+.03,y+4.80,sz),.82,.42,330,5)
v,f,uv,n=lathe(smoothprof([(.001,.10),(.5,.12),(.75,.38),(.88,.42),(.86,.2),(.6,.0),(.001,-.02)],30),40,(sx+.03,y+4.80,sz));put('thatch',v,f,uv,lin('#7a5c38'),n=n,fur=np.full(len(v),.6))
# ---------------- beaver lodge --------------------------------------------------------
bx,bz=-1.55,-12.6;y=max(-.05,H1(bx,bz)-.1);v,f,n,uv=sphere((bx,y-.1,bz),(1.55,1.35,1.4),44,26,phi=(0,math.pi/2));put('soil2',v,f,None,lin('#5a4028'),n=n)
rg=np.random.default_rng(8)
for i in range(430):
    a=rg.uniform(0,6.283);t=rg.uniform(.02,.98)**.8;ph=t*math.pi/2;R_=1.6;p=np.array([bx+math.cos(a)*math.cos(ph)*R_,y-.05+math.sin(ph)*1.38,bz+math.sin(a)*math.cos(ph)*R_*.92])
    up=np.array([-math.cos(a)*math.sin(ph),math.cos(ph)*.9,-math.sin(a)*math.sin(ph)]);sd_=np.array([-math.sin(a),0,math.cos(a)]);d=up*rg.uniform(.2,1)+sd_*rg.uniform(-1,1);d/=np.linalg.norm(d);l=rg.uniform(.5,1.25);tt=np.linspace(-.5,.5,5);out=np.array([math.cos(a)*math.cos(ph),math.sin(ph),math.sin(a)*math.cos(ph)])
    if abs(((a-1.0+math.pi)%(2*math.pi))-math.pi)<.33 and t<.36: continue
    tube(p+d*l*tt[:,None]-out*(tt**2*l*l*.30)[:,None]+out*.05,rg.uniform(.018,.05)*np.array([.7,1,1,1,.7]),6,False,lin('#b39a78')*rg.uniform(.55,1.35),'wood',1.)
Fb=(rot(0,33,0),np.array([bx+math.cos(1.0)*1.38,y,bz+math.sin(1.0)*1.27]));v,f,n,uv=sphere((0,.18,-.1),(.42,.42,.35),28,18);put('dark',W_(v,Fb),f,None,[.10,.045,.015],n=n@Fb[0].T)
for a in np.linspace(math.pi,0,9): rockblob(W_((math.cos(a)*.47,.15+math.sin(a)*.47,.18),Fb),(.10,.09,.10),760+int(a*9),sub=8,tint='#a39a90',mat='stone')
tube([(bx-.25,y+1.2,bz-.1),(bx-.26,y+1.5,bz-.1),(bx-.24,y+1.85,bz-.1)],.10,14,False,'#5c5550','stone')
# ---------------- cowshed ---------------------------------------------------------------
F=fr(4.9,-13.0,-12);box((0,.85,0),(3.6,1.9,2.4),F,'plaster','#efe3cc',bev=.06,n=14,wob=.02,seed=3);gable((0,1.78,0),3.5,2.36,0,1.25,F,'#e9d9b8','plaster')
thatch((0,1.72,0),3.6,2.5,1.45,F,11)
box((-.55,.72,1.2),(1.0,1.45,.06),F,'dark',[.06,.03,.015],n=2)
for s in(-1,1): pl((-.55+s*.56,.74,1.25),1.55,.12,.09,F,R=rot(0,0,90),c=.7)
pl((-.55,1.50,1.25),1.35,.14,.10,F,c=.7)
for i in range(4): pl((-1.42,.22+i*.19,1.30),.72,.17,.04,F,R=rot(90,0,0),c=1.)
window((.75,1.0,1.22),.55,.45,F,seed=1);window((1.45,1.0,1.22),.42,.45,F,seed=1);window((1.82,1.95,.0),.42,.42,F,yaw=90,seed=1);window((1.82,.95,.45),.45,.42,F,yaw=90,seed=1);window((-1.82,1.0,.2),.45,.42,F,yaw=-90,seed=1)
for s in(-1,1):
    for q in(-1,1): pl((s*1.80,.9,q*1.21),1.95,.13,.13,F,R=rot(0,0,90),c=.62)
box((2.35,.22,1.15),(.95,.36,.42),F,'wood',[.85,.65,.48],bev=.04,n=4);fence([(7.0,-11.6),(7.9,-12.2),(8.3,-14.2)])
# ---------------- pigpen -------------------------------------------------------------------
F=fr(6.4,-7.6,-20)
for i in range(6): 
    for s in(-1,1): pl((s*.95,.14+i*.19,-.1),1.5,.18,.05,F,R=rot(90,90,0),c=1.)
    pl((0,.14+i*.19,-.85),1.9,.18,.05,F,R=rot(90,0,0),c=.95)
    for s in(-1,1): pl((s*.70,.14+i*.19,.65),.52,.18,.05,F,R=rot(90,0,0),c=1.08)
box((0,.6,.58),(1.8,1.1,.02),F,'dark',[.05,.028,.015],n=2);gable((0,1.22,-.1),1.9,1.5,0,.7,F,np.array([1,.86,.66]),'wood');shingles((0,1.22,-.1),1.9,1.55,.72,F,9,cols=('#8b6b4c','#a07c58','#73563c'),row=.21,wd=.26)
c0=np.array([6.4,-7.6]);R2=lambda a,b:tuple((np.array([a,0,b])@rot(0,-20,0).T)[[0,2]]+c0)
fence([R2(-1.05,.8),R2(-1.35,2.5),R2(1.35,2.6),R2(1.05,.8)],.62)
v,f,n,uv=sphere((0,0,0),(.75,.05,.45),40,12);q=R2(.1,1.7);v+= [q[0],H1(*q)+.02,q[1]];put('mud',v,f,None,lin('#5b3a22'),n=n)
# ---------------- cat house with a porch ------------------------------------------------------
F=fr(7.7,-1.0,-38);box((0,1.15,-.6),(3.4,2.5,2.6),F,'plaster','#f6ead4',bev=.06,n=14,wob=.02,seed=5);gable((0,2.36,-.6),3.36,2.56,0,1.55,F,'#f2e2c4','plaster');shingles((0,2.34,-.6),3.4,2.6,1.6,F,12)
box((.95,3.75,-.9),(.42,1.1,.42),F,'stone','#a8877a',bev=.05,n=5)
for i in range(7): pl((0,.24,.86+i*.215),3.3,.205,.06,F,c=1.05)
for i in range(2): pl((.55,.12-i*.12,2.45+i*.24),1.3,.26,.10,F,c=.95)
for s in(-1.5,-.25,1.5): pl((s,1.18,2.2),1.95,.11,.11,F,R=rot(0,0,90),c=.85)
for i in range(9): pl((0,2.44-i*.052,.72+i*.21),3.8,.22,.045,F,R=rot(14,0,0),c=.75)
for s in((-1.5,-.25),): 
    for hh in(.62,.95): pl(((s[0]+s[1])/2,hh,2.2),1.3,.07,.05,F,c=.9)
    for k in range(6): pl((s[0]+.12+k*.2,.6,2.2),.7,.05,.03,F,R=rot(0,0,90),c=.95)
box((.75,1.12,.73),(.86,1.72,.06),F,'wood','#4f8a86',bev=.03,n=4);v,f,n,uv=sphere((1.05,1.1,.80),.04,14,10);put('honey0',W_(v,F),f,None,lin('#d9a441'),n=n@F[0].T)
window((-.75,1.35,.73),.85,.75,F,seed=2);window((-1.72,1.35,-.6),.7,.7,F,yaw=-90,seed=2);window((1.72,1.35,-.6),.7,.7,F,yaw=90,seed=2);window((-1.70,2.95,-.6),.42,.45,F,yaw=-90,seed=2)
for s in(-1,1): 
    for k in range(4): pl((-.75+s*.62,1.05+k*.20,.77),.24,.19,.03,F,R=rot(90,0,0),c=np.array([.45,.75,.72])*1.2)
box((-.75,.86,.88),(.95,.16,.2),F,'clay','#b5623c',bev=.03,n=4)
# ---------------- footbridge ---------------------------------------------------------------------
ax,az,ex,ez=-2.35,-1.45,3.05,-1.55;n=24
for i in range(n+1):
    t=i/n;xx=ax+(ex-ax)*t;zz_=az+(ez-az)*t;yy=.42+.62*math.sin(math.pi*t);sl=math.degrees(math.atan2(.62*math.pi*math.cos(math.pi*t),ex-ax));pl((0,0,0),1.15,.20,.055,(Y0,np.array([xx,yy,zz_])),R=rot(0,0,sl)@rot(0,90+2*math.sin(i*4),0),c=.95+.1*math.sin(i*7))
for s in(-.52,.52):
    P_=np.array([(ax+(ex-ax)*t,.38+.62*math.sin(math.pi*t),az+(ez-az)*t+s) for t in np.linspace(0,1,20)]);tube(P_,.055,10,False,np.array([.8,.62,.45]),'wood');P2_=P_+[0,.62,0];tube(P2_,.035,10,False,np.array([1,.82,.62]),'wood')
    for t in np.linspace(.03,.97,6): xx=ax+(ex-ax)*t;yy=.38+.62*math.sin(math.pi*t);log((xx,yy-.12,az+(ez-az)*t+s),(xx,yy+.70,az+(ez-az)*t+s),.045,int(950+t*20))
for t in(.27,.73):
    for s in(-.45,.45): xx=ax+(ex-ax)*t;log((xx,-1.0,az+s),(xx,.80,az+s),.07,970)
# ---------------- river stones, banks, sunken jug ----------------------------------------------------
rg=np.random.default_rng(12)
for i in range(120):
    zc=rg.uniform(-24,13)**1.0;j=np.argmin(abs(rz-zc));sd_=rg.choice([-1,1]);off=rw[j]*sd_*rg.uniform(.86,1.16);xx=rp[j,0]+off;s_=rg.uniform(.06,.26)*(1.5 if rg.random()<.15 else 1);rockblob((xx,H1(xx,zc)+s_*.12,zc),(s_*1.3,s_*.75,s_),2000+i,sub=9 if s_<.2 else 14,ry=rg.uniform(0,180),amp=.16,tint='#9d9a9c' if i%3 else '#b39c86',mossy=.5,mat='stone')
for p,s in(((-.9,.02,2.2),.55),((-3.6,-.1,7.6),.7),((-.2,-.15,10.6),.6),((.9,.0,-6.0),.35)): rockblob(p,(s*1.2,s*.62,s),int(2300+s*100+abs(p[0])*10),sub=26,amp=.18,tint='#a3a0a4',mossy=.8,mat='stone')
v,f,uv,n=lathe(smoothprof([(.001,0),(.25,.02),(.42,.3),(.40,.62),(.22,.85),(.24,.98),(.27,1.0),(.20,.95),(.18,.8),(.3,.6)],60),44,(0,0,0));R=rot(0,0,72);put('clay',v@R.T+np.array([-.3,-.46,7.3]),f,uv,lin('#b5704a'),n=n@R.T)

# ---------------- water homes: mooring posts with lanterns, the duck's nest ----------------------------
def lantern(x,z,seed,side=1,h=1.25,base=None):
    y=H1(x,z) if base is None else base;log((x,y-.5,z),(x+.03,y+h,z+.02),.055,seed);log((x-.03*side,y+h-.10,z),(x+.34*side,y+h-.02,z+.02),.032,seed+1)
    F=(rot(0,20*side,0),np.array([x+.28*side,y+h-.44,z+.02]));box((0,.0,0),(.15,.22,.15),F,'window',[.5,.3,.12],n=2)
    for a in(-1,1):
        for b in(-1,1): box((a*.085,.0,b*.085),(.022,.26,.022),F,'wood',[.42,.30,.20],n=2)
    box((0,-.135,0),(.22,.03,.22),F,'wood',[.40,.28,.18],n=2);v,f,uv,n=lathe(smoothprof([(.17,.13),(.12,.20),(.03,.25),(.012,.33),(.001,.335)],16),20,(0,0,0));put('wood',W_(v,F),f,uv,[.36,.22,.14],n=n@F[0].T)
LN=dict(frog=(-4.95,5.1,1),fish=(.55,1.75,-1),carp=(.75,7.7,-1),duck=(2.05,2.7,-1))
lantern(-4.95,5.1,610,1);lantern(.55,1.75,620,-1,1.0,-.1);lantern(.75,7.7,630,-1,1.0,-.1);lantern(2.05,2.7,640,-1)
v,f,uv,n=lathe(smoothprof([(.001,.06),(.34,.08),(.50,.26),(.60,.30),(.66,.20),(.56,-.06),(.001,-.12)],34),44,(1.25,.12,3.35));put('thatch',v,f,uv,lin('#a8874e'),n=n,fur=np.full(len(v),.9))
flush('../out/valley.pkl',_fire=None,_places=dict(den=dm.tolist(),nest=[sx+.03,H1(sx,sz)+5.0,sz]))
pickle.dump(dict(rp=rp,rw=rw),open('../out/river.pkl','wb'))
hy=lambda x,z,h:[x,H1(x,z)+h,z]
json.dump([dict(n='bear',c=[-7.6,.6],lights=[hy(-7.7,-.35,1.0)+[45],hy(-6.9,1.2,.9)+[14]]),dict(n='dog',c=[-4.5,1.5],lights=[hy(-4.2,2.25,.75)+[9]]),dict(n='stork',c=[sx,sz],lights=[[sx,H1(sx,sz)+5.9,sz,10]]),dict(n='beaver',c=[bx,bz],lights=[[bx+.95,y+.3 if False else H1(bx,bz)+.5,bz+1.75,14]]),dict(n='cow',c=[4.9,-12.6],lights=[hy(4.2,-11.2,1.4)+[26],hy(5.7,-11.3,1.2)+[18]]),dict(n='pig',c=[6.3,-7.0],lights=[hy(6.1,-6.5,1.0)+[14]]),dict(n='cat',c=[7.3,-.6],lights=[hy(6.6,.6,2.1)+[40],hy(5.5,-1.6,1.6)+[10]]),dict(n='hedgehog',c=[6.6,6.2],lights=[hy(5.6,7.0,.5)+[7]]),dict(n='frog',c=[-4.7,5.2],lights=[hy(-4.67,5.12,.80)+[7]]),dict(n='fish',c=[.3,1.8],lights=[[.27,.46,1.77,5]]),dict(n='carp',c=[.4,7.6],lights=[[.47,.46,7.72,5]]),dict(n='duck',c=[1.4,3.2],lights=[hy(1.77,2.72,.80)+[7]])],open('../out/homes.json','w'))
