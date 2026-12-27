"""The beaver's lodge: a dome of mud and sticks on an islet, cut open so that we look into the lamplit room."""
from geo import *
import time
t0=time.time();rng=np.random.default_rng(11)
DC=np.array([.15,-.25,-.55]);DR=np.array([3.05,2.95,2.15])          # the dome
OP=((.80,.35,1.55),(1.62,1.62,1.75));WIN=np.array([-1.62,1.22]);WR=.40
WATER=-.16
def fl(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z]
    d=np.sqrt(((x-.25)/3.35)**2+((z+.15)/2.35)**2)+.05*fbm(P*1.3,2,44)
    e=np.clip((d-.80)/.42,0,1);return .035*fbm(P*1.3,3,41)+.014*fbm(P*5,3,42)-.95*e*e*(3-2*e)
FLOOR[0]=fl
nx,nz=200,170;X,Z=np.meshgrid(np.linspace(-4.6,4.9,nx+1),np.linspace(-3.4,3.2,nz+1),indexing='ij');v=np.c_[X.ravel(),fl(X.ravel(),Z.ravel()),Z.ravel()]
out=((v-DC)/DR);ex=np.hypot(out[:,0],out[:,2]);ms=np.clip((ex-.98+.25*fbm(v*2.2,3,51))*5,0,1)*np.clip((v[:,1]+.12)*12,0,1)*(np.abs(v[:,0]-.8)>1.15+.3*fbm(v*2,2,8))
wet=np.clip((v[:,1]-WATER)/.10,0,1)[:,None]
put('soil',v,gridf(nx,nz,flip=True),np.c_[v[:,0]/2.2,v[:,2]/2.2],lin('#b98d60')*(.42+.58*wet)*(.85+.25*fbm(v*1.7,3,61)[:,None])*(1-.35*ms[:,None]),fur=ms*.9)
# ---- mud dome with an arched opening and a round window
cl=Clay();cl.ell(DC,DR,k=.05,bone='x');cl.ell(DC+[0,-.05,0],DR-.26,k=.06,op=1);cl.ell(OP[0],OP[1],k=.14,op=1);cl.cone((WIN[0],WIN[1],-.6),(WIN[0]-.25,WIN[1]+.02,2.4),WR,WR,k=.10,op=1)
A,v,f,n=mesh(cl,(-3.1,-.5,-2.9),(3.4,2.95,1.8),h=.045,tris=110000)
o=(v-DC)/DR;inner=np.linalg.norm(o,axis=1)<.955;nzz=fbm(v*2.1,4,3);n2=fbm(v*7,3,9,ridge=True);v=v+n*(.055*nzz+.030*n2*(~inner)+.012*n2*inner)[:,None];n=vn(v,f)
if (n*grad(A,v)[0]).sum()<0:f=f[:,::-1];n=-n
c=np.where(inner[:,None],lin('#e0b070'),lin('#8a6a4c'))*(.80+.30*nzz+.22*n2)[:,None]
ms=np.clip((n[:,1]-.72+.5*fbm(v*2.6,3,71))*2.4,0,1)*(~inner)*(v[:,1]>.9)
put('soil',v,f,np.c_[np.arctan2(v[:,0]-DC[0],v[:,2]-DC[2])*1.1,v[:,1]/1.5+v[:,2]*.2],c,fur=ms*.8,n=n)
# ---- sticks
BK=['#9a7a58','#84674a','#a58a6a','#74604e','#b0885c','#8d7a68']
def stick(P,r,seed,twig=0,mat='bark',col=None,cut=True,n_=16,seg=9):
    Q=spline(P,n_);K=len(Q);t=np.linspace(0,1,K);rg=np.random.default_rng(seed);wb=min(1,.045/r);rr=r*(1-.35*t*wb)*(1+.10*wb*np.sin(t*23+seed)+.06*wb*np.sin(t*51+seed*2))
    col=lin(col or BK[seed%6]);i0=len(M.get(mat,[]));tube(Q,rr,seg,False,np.ones(3),mat);p=M[mat][-1];d=fbm(np.c_[p['uv'][:,1]*9,p['uv'][:,0]*3,p['uv'][:,0]*0+seed],3,seed%97,ridge=True);p['v']+=p['n']*(d*r*.16)[:,None];p['c']=col*(.72+.42*d)[:,None];u=p['uv'].copy();p['uv']=np.c_[u[:,1]*2*math.pi*r*1.5+seed*.13,u[:,0]+seed*.37]
    if cut:            # gnawed pale ends
        for e,a in ((0,-1),(-1,1)):
            T_=(Q[0]-Q[1]) if e==0 else (Q[-1]-Q[-2]);T_/=np.linalg.norm(T_);U_=np.cross(T_,[.2,1,.1]);U_/=np.linalg.norm(U_);W_=np.cross(T_,U_);g=np.linspace(0,1,5);aa=np.linspace(0,2*math.pi,seg+1);R0=rr[e]*1.0
            vv=np.concatenate([Q[e]+(U_*math.cos(x)+W_*math.sin(x))*(R0*g)[:,None]+T_*(R0*.75*(1-g**1.6))[:,None] for x in aa]);ff=gridf(seg,4);nn=vn(vv,ff)
            if (nn@T_).sum()<0:ff=ff[:,::-1]
            put('wood',vv,ff,np.c_[np.tile(g,seg+1)*.1,np.repeat(aa,5)*.05],lin('#e6c08a')*(.72+.28*np.sin(np.tile(g,seg+1)*19))[:,None],n=weld_normals(vv,ff))
    for k in range(twig):
        j=int(rg.uniform(.3,.85)*K);T_=Q[min(j+1,K-1)]-Q[j-1];T_/=np.linalg.norm(T_);d_=T_*.7+rg.normal(0,.55,3)+np.array([0,.25,.25]);d_/=np.linalg.norm(d_);L=rg.uniform(.16,.38);q0=Q[j];stick([q0,q0+d_*L*.5+[0,.02,0],q0+d_*L+[0,.07,0]],rr[j]*.45,seed*7+k,0,mat,None,False,8,6)
def on(a,h,off):   # a: azimuth from +z, h: 0 base .. 1 top
    e=h*math.pi/2;q=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]);nn=q/DR;nn/=np.linalg.norm(nn);return DC+q*DR+nn*off
def blocked(p,m=0.):   # is this point in front of the opening or the window
    q=(p-np.array(OP[0]))/(np.array(OP[1])+m);w=np.hypot(p[0]-(WIN[0]-.12),p[1]-WIN[1])<WR+.10+m*.6 and p[2]>-.4
    return (q@q<1.0) or w
cnt=0
for i in range(1500):
    if cnt>=300:break
    a=rng.uniform(-2.0,1.95);h=rng.uniform(.03,.96)**1.35;L=rng.uniform(.7,1.9);ang=rng.normal(.0,.55)+(math.pi/2 if rng.random()<.33 else 0);off=rng.uniform(.03,.17)
    da=math.cos(ang)*L/2/(2.7*max(.25,math.cos(h*1.5)));dh=math.sin(ang)*L/2/3.9
    P=[on(a+da*t,min(.99,max(-.02,h+dh*t)),off+(.05 if abs(t)==1 else 0)*rng.uniform(-.4,1.6)) for t in(-1,-.5,0,.5,1)]
    if any(blocked(p,.03) for p in P):continue
    stick(P,rng.uniform(.026,.062),i,int(rng.random()<.45)+int(rng.random()<.2),n_=14);cnt+=1
# frame of the opening: thick bent poles, then thinner ones laced over them
def rim(t,g,out):  # t 0..1 along the arch, left foot to right foot
    a=math.pi*(1-t);x=OP[0][0]+math.cos(a)*(OP[1][0]+g);y=OP[0][1]+math.sin(a)*(OP[1][1]+g);
    if t<.04 or t>.96:y=.0
    q=1-((x-DC[0])/DR[0])**2-((y-DC[1])/DR[1])**2;return np.array([x,y,DC[2]+DR[2]*math.sqrt(max(.02,q))+out])
for i,(a,b_,g,o_,r) in enumerate([(-.02,.40,.06,.05,.085),(.30,.74,.10,.09,.078),(.62,1.02,.06,.05,.085),(.05,.33,.17,.12,.055),(.24,.60,.20,.15,.055),(.50,.86,.19,.13,.055),(.70,.99,.18,.11,.052),(.12,.50,.02,.13,.042),(.45,.92,.01,.15,.040)]):
    stick([rim(t,g,o_) for t in np.linspace(a,b_,6)],r,900+i,2,n_=22,seg=12,col=['#a8845a','#927250','#b89468'][i%3])
for i in range(30):
    t=rng.uniform(.03,.97);p=rim(t,rng.uniform(.04,.22),rng.uniform(.08,.18));a=math.pi*(1-t)+math.pi/2+rng.normal(0,.42);L=rng.uniform(.35,.75);d=np.array([math.cos(a),math.sin(a),rng.normal(0,.12)])*L/2;stick([p-d,p+[0,0,.03],p+d],rng.uniform(.020,.036),950+i,int(rng.random()<.5),n_=10)
# leaning poles by the feet of the arch
for i,(x0,z0,x1,y1,z1,r) in enumerate([(-1.05,1.72,-.55,1.35,1.22,.05),(-1.35,1.62,-.95,1.55,1.10,.045),(-.78,1.80,-1.05,1.15,1.36,.04),(2.75,1.42,2.35,1.45,.98,.052),(3.05,1.15,2.55,1.65,.72,.045),(2.50,1.55,2.70,1.05,1.12,.038),(-2.1,1.35,-2.3,1.0,1.0,.04)]):
    y0=fl(x0,z0)[0]-.04;stick([(x0,y0,z0),((x0+x1)/2+.03,(y0+y1)/2,(z0+z1)/2+.04),(x1,y1,z1)],r,1000+i,2,n_=16)
# window: ring of bent withies, cross bars, amber pane
wc=np.array([WIN[0]-.13,WIN[1]+.01,0.]);q_=1-((wc[0]-DC[0])/DR[0])**2-((wc[1]-DC[1])/DR[1])**2;wc[2]=DC[2]+DR[2]*math.sqrt(q_)-.02
wn=(wc-DC)/DR**2;wn/=np.linalg.norm(wn);wu=np.cross([0,1,0],wn);wu/=np.linalg.norm(wu);wv=np.cross(wn,wu)
for k,(R_,r,o_) in enumerate([(WR+.02,.050,.05),(WR+.085,.040,.03),(WR+.05,.028,.105)]):
    a=np.linspace(0,2*math.pi,60);p=wc+wu*(np.cos(a)*R_*(1+.02*np.sin(a*5+k)))[:,None]+wv*(np.sin(a)*R_*(1+.02*np.sin(a*4+k)))[:,None]+wn*o_;tube(p,r*(1+.12*np.sin(a*9+k)),10,True,['#b08858','#8f6c48','#c49a64'][k],'bark')
for d in (wu*.96+wv*.12,wv*.98-wu*.10): stick([wc-d*WR+wn*.045,wc+wn*.05,wc+d*WR+wn*.045],.026,1100+int(d[1]*10),0,col='#a07a50')
g=np.linspace(0,1,8);aa=np.linspace(0,2*math.pi,37);vv=np.concatenate([wc+(wu*math.cos(x)+wv*math.sin(x))*(g*WR)[:,None]+wn*(.012*(1-g**2))[:,None]-wn*.03 for x in aa]);ff=gridf(36,7);nn=vn(vv,ff)
if (nn@wn).sum()<0:ff=ff[:,::-1]
put('pane',vv,ff,np.c_[np.tile(g,37),np.repeat(aa,8)],[1,.72,.32],n=np.tile(wn,(len(vv),1)))
# ---- inside: posts along the back wall
for i,a in enumerate(np.linspace(-1.25,1.45,17)):
    x=DC[0]+math.sin(a)*(DR[0]-.52);z=DC[2]-math.cos(a)*(DR[2]-.50)*.95;top=1.9*math.sqrt(max(.1,1-((x-DC[0])/DR[0])**2))+.15;r=rng.uniform(.095,.135);stick([(x,-.1,z),(x+.03*math.sin(i),top*.5,z+.03),(x*.93+.01,top,z*.90)],r,1200+i,0,n_=14,seg=14,col=['#d8ac72','#c89c64','#e0b880'][i%3])
for i in range(4):
    a=np.linspace(-1.1,1.3,14);y=.55+i*.42;stick(np.c_[DC[0]+np.sin(a)*(DR[0]-.70-.10*i),y+.03*np.sin(a*5+i),DC[2]-np.cos(a)*(DR[2]-.66-.09*i)],.034,1230+i,0,n_=30,col='#8f6c48')
# ---- stump bookcase
SC_=np.array([2.02,0,-.12]);SRm=rot(0,-26,0)
cl=Clay(SC_);cl.cone((0,-.05,0),(0,1.62,0),.60,.52,k=.05,bone='x')
for i in range(6):
    a=i*1.05+.2;cl.cone((math.sin(a)*.40,.35,math.cos(a)*.40),(math.sin(a)*.82,-.06,math.cos(a)*.82),.20,.07,k=.22,bone='x')
ni=np.array([0,.84,.60])@SRm.T;cl.p.append(dict(t=0,c=SC_+ni,r=np.array([.37,.64,.50]),R=SRm,k=.03,bone=None,col=None,fur=None,op=1,flow=None))
cl.ell((0,1.98,0),(.9,.34,.9),k=.03,op=1);kn=np.array([.52,1.02,.30])@SRm.T;cl.ell(kn,(.09,.11,.09),k=.05,op=1)
A,v,f,n=mesh(cl,SC_+[-1,-.12,-1],SC_+[1,1.9,1],h=.019,tris=42000);w=(v-SC_)@SRm;ang=np.arctan2(w[:,0],w[:,2]);rad=np.hypot(w[:,0],w[:,2]);top=n[:,1]>.75;core=np.abs(evalp(A,v+n*-.03))*0
ins=(((w-[0,.84,.60])/[.37,.64,.50])**2).sum(1)<1.12
ri=fbm(np.c_[np.sin(ang+.12*np.sin(v[:,1]*3))*7,np.cos(ang)*7,v[:,1]*1.2],3,5,ridge=True);bark=(~ins)&(~(top&(v[:,1]>1.2)))
v=v+n*(np.where(bark,.045*ri,.004*ri))[:,None];n=vn(v,f)
if (n*grad(A,v)[0]).sum()<0:f=f[:,::-1];n=-n
rg_=.80+.20*np.sin(rad*70+2*np.sin(ang*2));c=np.where(bark[:,None],lin('#8a6440')*(.62+.75*ri)[:,None].clip(.1),np.where((top&(v[:,1]>1.2))[:,None],lin('#dcae72')*rg_[:,None],lin('#d8a868')*(.85+.2*ri)[:,None]))
lip=np.exp(-((((w-[0,.84,.60])/[.37,.64,.50])**2).sum(1)-1.10)**2/.012)*(w[:,2]>.1);c=c*(1-lip[:,None]*.8)+lin('#e8bd80')*lip[:,None]*.8
put('bark',v,f,np.c_[ang*.55,v[:,1]],c,n=n)
sh=lambda p:np.array(p,float)@SRm.T+SC_
for y,h_ in ((.50,.30),(.90,.36)): plank((0,y,.33),.70*math.sqrt(max(.05,1-((y-.84)/.64)**2))+.03,.34,.035,int(y*10),c=np.array([1.1,.9,.7]),SR=SRm,SC=SC_,nx=16,ny_=16)
BC=['#8d2f2a','#2f5d73','#c08a2c','#3f6b3a','#5b3a6b','#b5563a','#2f7a74','#a8433f','#d0a94c']
def book(p,w_,h_,d_,col,lean,seed):
    Rm=SRm@rot(0,0,lean);o=np.array(p,float);co=lin(col);K=9
    prof=[(-w_/2,d_),( -w_/2,.012)]+[(-w_/2*math.cos(t),-.012*math.sin(t)*1.6+.004) for t in np.linspace(0,math.pi,K)]+[(w_/2,.012),(w_/2,d_)]
    pr=np.array(prof);pr[:,1]=-pr[:,1];ys=np.array([0,.004,.03,.05,.07,h_-.07,h_-.05,h_-.03,h_-.004,h_]);vv=np.array([(x,y,z) for x,z in pr for y in ys]);ff=gridf(len(pr)-1,len(ys)-1);nn=vn(vv,ff);sp=np.array([[0,h_/2,-d_/2]])
    if ((vv-sp)*nn).sum()<0:ff=ff[:,::-1];nn=-nn
    ty=np.tile(ys,len(pr));gold=((np.abs(ty-.05)<.012)|(np.abs(ty-h_+.05)<.012))&(np.repeat(np.arange(len(pr)),len(ys))>1)&(np.repeat(np.arange(len(pr)),len(ys))<len(pr)-2);cc=np.tile(co,(len(vv),1));cc[gold]=lin('#e6bf62');base=sh(p);put('book',vv@Rm.T+base,ff,None,cc,n=nn@Rm.T)
    q=w_/2-.004;z0,z1,y0,y1=-.008,-d_+.006,.006,h_-.006;V_=[];F_=[]
    for a_,b__,c_,d__,nn_ in [((-q,y1,z0),(q,y1,z0),(q,y1,z1),(-q,y1,z1),(0,1,0)),((-q,y0,z1),(q,y0,z1),(q,y1,z1),(-q,y1,z1),(0,0,-1))]:
        vq=np.array([a_,b__,c_,d__]);fq=np.array([(0,1,2),(0,2,3)]);
        if np.cross(vq[1]-vq[0],vq[2]-vq[0])@np.array(nn_)<0:fq=fq[:,::-1]
        put('book',vq@Rm.T+base,fq,None,lin('#eadcb8')*.9,n=np.tile(np.array(nn_,float)@Rm.T,(4,1)))
def row(y,x0,x1,hm,seed):
    rg=np.random.default_rng(seed);x=x0
    while x<x1:
        w_=rg.uniform(.042,.075);h_=hm*rg.uniform(.72,1);le=0
        if x+w_>x1-.03: le=16
        book((x+w_/2+(.03 if le else 0),y,.475),w_,h_,.22,BC[rg.integers(9)],le,seed);x+=w_+.004
row(.922,-.27,.20,.36,1);row(.522,-.28,.25,.33,2);row(.285,-.17,.02,.20,3)
for k in range(3):
    M_=len(M['book']);book((0,0,0),.05,.26,.20,BC[(k*2+1)%9],0,9)
    for p in M['book'][M_:]:
        l=(p['v']-SC_)@SRm;nl=p['n']@SRm;Rz=rot(0,8*k-6,90);p['v']=sh(l@Rz.T+[.22,.30+k*.052,.47]);p['n']=nl@Rz.T@SRm.T
# ---- heap of firewood by the arch
for i,(y,cn) in enumerate(((.07,6),(.18,5),(.29,4),(.39,2))):
    for j in range(cn):
        z=1.10+(j-(cn-1)/2)*.115;a=rng.normal(0,.05);x0=-1.02+rng.uniform(-.09,.09);stick([(x0,y+fl(x0,z)[0],z-a),(x0+.55,y+.01+fl(x0,z)[0],z+.01),(x0+1.05,y+fl(x0,z)[0],z+a)],rng.uniform(.044,.056),1300+i*10+j,int(rng.random()<.2),n_=12,seg=11)
# ---- shavings: real curled ribbons
def curl(p,R_,seed,s):
    rg=np.random.default_rng(seed);K=26;turns=rg.uniform(1.1,2.3);t=np.linspace(0,1,K);a=t*turns*2*math.pi;r=s*(.28+.72*t);w=s*rg.uniform(.45,.75);dr=rg.uniform(-.6,.6)*s
    pth=np.c_[r*np.cos(a),r*np.sin(a),dr*t];V_=[];
    for e in(-1,0,1):V_.append(pth*(1+0*e)+np.array([0,0,1])*(e*w/2)*(1-.35*(2*t-1)[:,None]**4)+np.c_[np.cos(a),np.sin(a),a*0]*(.05*s*(1-e*e)))
    v=np.stack(V_,1).reshape(-1,3);f=gridf(K-1,2);n=vn(v,f);tone=lin(['#f0cf94','#e6bb78','#f6dcae','#d9a862'][seed%4])*(.75+.35*np.repeat(t,3))[:,None]
    v=v@R_.T;v[:,1]-=v[:,1].min();put('shave',v+np.array(p),f,np.c_[np.tile([0,.5,1],K),np.repeat(t,3)],tone,n=n@R_.T)
heap=lambda x,z:.17*np.exp(-(((x-.70)/1.25)**2+((z-.10)/.85)**2)**2)
nb=60;X,Z=np.meshgrid(np.linspace(-.95,2.35,nb+1),np.linspace(-1.05,1.25,nb+1),indexing='ij');vb=np.c_[X.ravel(),X.ravel()*0,Z.ravel()];hb=heap(vb[:,0],vb[:,2]);vb[:,1]=fl(vb[:,0],vb[:,2])+hb-.02+.025*fbm(vb*7,2,5)*(hb>.03);put('soil',vb,gridf(nb,nb,flip=True),vb[:,[0,2]]/1.5,lin('#d8ab68')*(.85+.3*fbm(vb*9,2,8))[:,None])
for i in range(620):
    a=rng.uniform(0,2*math.pi);r=math.sqrt(rng.uniform(0,1));x,z=.72+math.cos(a)*r*1.62,.22+math.sin(a)*r*1.22
    if i>540:x,z=rng.uniform(-.7,2.4),rng.uniform(1.2,1.95)
    if (x-SC_[0])**2+(z-SC_[2])**2<.5:continue
    curl((x,fl(x,z)[0]+heap(x,z)-.015+rng.uniform(0,.03),z),rot(rng.uniform(-60,60),rng.uniform(0,360),rng.uniform(-90,90)),i,rng.uniform(.040,.085))
# ---- shore: stones, reeds, moss boulders, far bank and forest
for i in range(34):
    a=rng.uniform(-2.2,2.3);k=rng.uniform(.93,1.06);x,z=.25+math.sin(a)*3.35*k,-.15+math.cos(a)*2.35*k;s=rng.uniform(.10,.30);rockblob((x,max(-.22,fl(x,z)[0])+s*.05,z),(s*1.35,s*.72,s),500+i,sub=18,amp=.16,ry=rng.uniform(0,180),mossy=.55*(rng.random()<.6),mat='stone',tint=['#8c8a94','#9a8f88','#7d828e'][i%3])
for x,z,s in [(-3.05,2.35,.22),(-2.35,2.9,.14),(3.3,2.6,.18),(-3.9,1.3,.26)]: rockblob((x,-.16,z),(s*1.4,s*.7,s),600+int(s*100),sub=20,mossy=.3,mat='stone',tint='#8088a0')
def reed(x,z,seed):
    rg=np.random.default_rng(seed);y0=-.35
    for k in range(9):
        a=rg.uniform(0,6.28);L=rg.uniform(.75,1.35);d=np.array([math.cos(a),0,math.sin(a)])*rg.uniform(.10,.42);t=np.linspace(0,1,12);p=np.c_[x+rg.normal(0,.05)+d[0]*t**2,y0+L*(t-.18*t**3),z+rg.normal(0,.05)+d[2]*t**2];w=.022*(1-t**3)+.001;sd=np.array([-math.sin(a),0,math.cos(a)]);v=np.stack([p-sd*w[:,None],p+np.array([math.cos(a),0,math.sin(a)])*-.006,p+sd*w[:,None]],1).reshape(-1,3);put('leaf',v,gridf(11,2),None,lin('#6f8a3c')*(.45+.6*np.repeat(t,3))[:,None])
    for k in range(2):
        L=rg.uniform(1.05,1.35);lx=rg.uniform(-.10,.10);t=np.linspace(0,1,10);p=np.c_[x+lx*t**2+rg.normal(0,.06),y0+L*t,z+0*t];tube(p,.008,7,False,'#7a8a48','leaf');c_=np.linspace(0,1,14);tube(np.c_[p[-1,0]+lx*.3*c_*.2,p[-1,1]-.02+c_*.20,p[-1,2]+0*c_],.026*np.sqrt(np.clip(1-(2*c_-1)**6,0.001,1)),10,False,'#6a4022','leaf')
for i,(x,z) in enumerate([(-3.25,1.15),(-3.45,.8),(3.75,1.05),(3.95,.7),(-2.85,1.62),(3.45,1.45)]): reed(x,z,i)
X,Z=np.meshgrid(np.linspace(-16,16,81),np.linspace(-18,-5.2,37),indexing='ij');vb=np.c_[X.ravel(),X.ravel()*0,Z.ravel()];vb[:,1]=np.clip((-5.9+.6*np.sin(vb[:,0]*.7)-vb[:,2])*.35,-.5,1.1)+.12*fbm(vb*.9,3,4);put('far',vb,gridf(80,36,flip=True),None,lin('#4a5a4a')*np.ones((len(vb),3)))
def conifer(x,z,H_,seed):
    rg=np.random.default_rng(seed);y0=.35;tube(np.c_[np.full(6,x),np.linspace(y0-.6,y0+H_*.95,6),np.full(6,z)],np.linspace(.13,.02,6)*H_/4,8,False,'#4a4040','far')
    for k in range(11):
        t=k/10;r=H_*.24*(1-t)**.85+.05;y=y0+H_*(.14+.86*t)
        pr=smoothprof([(.02,H_*.10),(r*.45,H_*.02),(r,-H_*.055),(r*.7,-H_*.045),(.03,-.01)],9)
        def fn(v,A_,J): q=1+.20*np.sin(A_*(7+k%3)+seed+k)+.10*np.sin(A_*13+k);v[:,0]*=q;v[:,2]*=q;v[:,1]-=.05*H_*.3*np.sin(A_*(7+k%3)+seed+k)*(np.hypot(v[:,0],v[:,2])/r);return v
        v,f,uv,n=lathe(pr,26,(x,y,z),fn=fn);put('far',v,f,uv,lin('#3f5648')*(.7+.5*np.clip(np.hypot(v[:,0]-x,v[:,2]-z)/r,0,1))[:,None],n=n)
for i,(x,z,H_) in enumerate([(-5.0,-7.2,1.9),(-6.7,-8.0,2.2),(-3.7,-8.4,3.4),(-8.2,-7.4,5.0),(-2.4,-9.4,5.2),(5.4,-7.0,5.0),(6.8,-7.8,5.8),(4.2,-8.6,4.4),(8.4,-7.2,5.2),(-9.8,-9.2,6),(9.9,-9,6),(2.4,-9.6,5.4),(-7.9,-10.4,2.6),(7.4,-10.6,6.6),(-3.6,-10.8,5.4),(4.8,-11,6.2)]): conifer(x,z,H_,i)
lp=(-.22,1.36,1.10);lantern(lp,.98);tube(spline([(lp[0],lp[1]+.51,lp[2]),(lp[0]+.01,lp[1]+.70,lp[2]+.01),(lp[0]-.06,lp[1]+.86,lp[2]+.02)],10),.009,7,False,'#a58a5a','bark')
save('../out/lodge.pkl',lamp=dict(p=(lp[0],lp[1]+.19,lp[2]),e=600,col=(1,.70,.38),size=.05),cool=[dict(t='AREA',p=(-6.5,7,-3.5),e=900,col=(.42,.56,1.),size=2.2,to=(0,1,0)),dict(t='AREA',p=(-5,5,6),e=230,col=(.36,.48,1.),size=3.,to=(0,1,0))],sky=((.10,.17,.42),.6),emit={},skip=['glass','pane'],alb=dict(soil=.55,bark=.55,leaf=.6,stone=.6,shave=.75,far=.4,book=.7),lantern=list(lp))
json.dump(dict(lantern=[float(x) for x in lp],water=WATER,window=wc.tolist()),open('../out/lodge.json','w'));print(cnt,'sticks',round(time.time()-t0,1),'s')
