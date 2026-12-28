"""The dog's kennel in a night garden: plank house with an arch, shingles, sign, lit window, flowers, bowl."""
from setkit import *
rg=np.random.default_rng(21)
KY=-31;KP=np.array([.50,.0,-.35]);RK=rot(0,KY,0);k_=lambda *p:KP+RK@np.array(p,float)
W,D,HW,HR=2.9,2.5,1.95,3.30          # width, depth, wall height, ridge
AR,AS=.76,1.02                       # arch radius and spring height
def kb(a,b,w,h,**k): beam(k_(*a),k_(*b),w,h,up=RK@np.array(k.pop('u',(0,1,0)),float),**k)
WC=np.array([1.,.86,.66]);wc=lambda a=1.12,b=1.42:WC*float(rg.uniform(a,b))
SL=(HR-HW)/(W/2)
# ---- ground
def gy(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P_=np.c_[x,x*0,z];flat=np.exp(-(((x-.3)/2.6)**2+((z+.6)/2.6)**2)**2);far=np.clip((-z-3.5)/9,0,1)
    return (.13*fbm(P_*.45,3,3)+.03*fbm(P_*1.7,2,4))*(1-flat)-.01+1.3*far**1.4*(1+.6*fbm(P_*.16,2,8))
def ground(x0,x1,z0,z1,N_):
    X,Z=np.meshgrid(np.linspace(x0,x1,N_+1),np.linspace(z0,z1,N_+1),indexing='ij');v=np.c_[X.ravel(),gy(X.ravel(),Z.ravel()),Z.ravel()];l=(v-KP)@RK
    ins=(np.abs(l[:,0])<W/2)&(l[:,2]<.02)&(l[:,2]>-D);nz=fbm(v*2.1,3,51);worn=np.exp(-(((l[:,0])/.95)**2+((l[:,2]-.55)/.62)**2)**1.5)
    path=np.exp(-((v[:,0]-(-.35-.28*np.sin(v[:,2]*.9)))/.34)**4)*np.clip((v[:,2]-1.1)*2,0,1)
    fur=np.clip(.80+.45*nz,.25,1)*(1-np.clip(worn*1.25,0,1)*.93)*(1-.8*path);fur=np.where(ins,0,fur)
    put('soil',v,gridf(N_,N_,flip=True),np.c_[v[:,0]/2.6,v[:,2]/2.6],lin('#6f8a4a')*(1-worn[:,None]*.9)+lin('#c39a72')*worn[:,None]*.9,fur=fur)
ground(-5.2,5.6,-4.2,3.6,140);  # near lawn
X,Z=np.meshgrid(np.linspace(-16,18,81),np.linspace(-24,-4.05,61),indexing='ij');v=np.c_[X.ravel(),gy(X.ravel(),Z.ravel())-.02,Z.ravel()];put('hill',v,gridf(80,60,flip=True),np.c_[v[:,0]/2.6,v[:,2]/2.6],lin('#3c6a4c')*(.8+.3*fbm(v*.6,3,5))[:,None])
# ---- kennel: floor, frame
for i in range(9): kb((-W/2+(i+.5)*W/9,.035,-.02),(-W/2+(i+.5)*W/9,.035,-D),W/9-.014,.07,c=wc(.75,.95),seed=i,nx=22)
RH=.196;rows=int(HR/RH)+1
def seg(x0,x1,y,z,s,n=None): 
    if x1-x0>.03: kb((x0,y,z),(x1,y,z),.042,RH-.006,c=wc(),seed=s,nx=int(max(5,(x1-x0)*12)),wear=.005)
for r in range(rows):
    yb=.07+r*RH;y=yb+RH/2;yt=yb+RH
    hw=W/2-.02 if yt<HW else min(W/2-.02,(HR-y)/SL-.03)
    if hw<.06: continue
    op=AR if yb<AS else (math.sqrt(max(0,AR**2-(yb-AS)**2)))
    if yb<AS+AR and op>.02: seg(-hw,-op-.01,y,-.03,20+r);seg(op+.01,hw,y,-.03,60+r)
    else: seg(-hw,hw,y,-.03,20+r)
    seg(-hw,hw,y,-D+.03,100+r)
    if yt<HW+.08:
        for s in(-1,1):
            x_=s*(W/2-.03)
            wz0,wz1,wy0,wy1=-1.72,-.92,.78,1.58
            parts=[(-.0,-D)] if s<0 or yt<wy0+.02 or yb>wy1-.02 else [(0,wz1),(wz0,-D)]
            for a,bb in parts: kb((x_,y,a),(x_,y,bb),.042,RH-.006,c=wc(1.0,1.28),seed=140+r+s*30,nx=int(max(5,abs(a-bb)*12)),wear=.005)
# corner posts, arch trim, sill
for sx in(-1,1):
    kb((sx*(W/2-.01),0,.015),(sx*(W/2-.01),HW+.10,.015),.15,.13,c=wc(.9,1.0),seed=5,nx=22,u=(0,0,1));kb((sx*(W/2-.01),0,-D),(sx*(W/2-.01),HW+.1,-D),.15,.13,c=wc(.9,1.0),seed=6,nx=22,u=(0,0,1))
q=np.linspace(0,math.pi,49);arc=np.r_[np.c_[np.full(16,AR),np.linspace(.05,AS,16)][:-1],np.c_[np.cos(q)*AR,AS+np.sin(q)*AR],np.c_[np.full(16,-AR),np.linspace(AS,.05,16)][1:]]
prof_=[(-.015,-.09),(-.015,.045),(.0,.062),(.18,.062),(.196,.045),(.196,-.02)]   # (outwards, z)
V=[];T_=np.gradient(arc,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);Nr=np.c_[T_[:,1],-T_[:,0]];S_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(arc,axis=0),axis=1))]
fp=[]
for a_,b_ in zip(prof_[:-1],prof_[1:]): fp+= [tuple(np.array(a_)*(1-t)+np.array(b_)*t) for t in (0,.12,.5,.88)]
fp.append(prof_[-1])
for i in range(len(arc)):
    for (o,z) in fp: p=arc[i]+Nr[i]*o;V.append(k_(p[0],p[1],z))
V=np.array(V);f=orient(V,gridf(len(arc)-1,len(fp)-1),k_(0,.9,-.6));fn=vn(V,f)
if (fn[len(fp)//2::len(fp)]@(RK@[0,0,1.])).mean()<0:f=f[:,::-1]
kk=(np.sin(S_*2*math.pi/.34)>.985)|(np.sin(S_*2*math.pi/.34+.0)<-2);put('wood',V,f,np.c_[np.repeat(S_,len(fp))*.9,np.tile(np.linspace(0,.24,len(fp)),len(arc))],np.repeat(np.where(np.abs(((S_/.36)%1)-.5)>.47,.55,1.05)[:,None]*WC,len(fp),0))
kb((-AR-.1,.045,.10),(AR+.1,.045,.10),.24,.075,c=wc(.95,1.0),seed=9,nx=12)
# window on the right side
xw=W/2;wz0,wz1,wy0,wy1=-1.72,-.92,.78,1.58
for a,bb in(((xw+.02,wy0-.03,wz1+.06),(xw+.02,wy0-.03,wz0-.06)),((xw+.02,wy1+.03,wz1+.06),(xw+.02,wy1+.03,wz0-.06))): kb(a,bb,.10,.11,c=wc(.95,1.05),seed=11,nx=10)
for z in(wz0-.01,wz1+.01): kb((xw+.02,wy0,z),(xw+.02,wy1,z),.10,.10,c=wc(.95,1.05),seed=12,nx=10,u=(0,0,1))
kb((xw+.01,(wy0+wy1)/2,wz1),(xw+.01,(wy0+wy1)/2,wz0),.045,.04,c=wc(.95,1.05),seed=13,nx=8);kb((xw+.01,wy0,(wz0+wz1)/2),(xw+.01,wy1,(wz0+wz1)/2),.045,.04,c=wc(.95,1.05),seed=14,nx=8,u=(0,0,1))
kb((xw+.075,wy0-.10,wz1+.12),(xw+.075,wy0-.10,wz0-.12),.20,.05,c=wc(.95,1.05),seed=15,nx=10)
a=np.linspace(wz0,wz1,17);bb=np.linspace(wy0,wy1,17);A_,B_=np.meshgrid(a,bb,indexing='ij');v=np.array([k_(xw-.02,y_,z_) for z_,y_ in zip(A_.ravel(),B_.ravel())]);put('glow',v,orient(v,gridf(16,16),KP),np.c_[(A_.ravel()-wz0)/(wz1-wz0)*2-1,(B_.ravel()-wy0)/(wy1-wy0)*2-1])
# ---- roof: boards below, shakes above
OV=.34;sl=math.atan(SL);LR=(W/2+OV)/math.cos(sl)
for s in(-1,1):
    ed=lambda t,z,h=0.:np.array([s*(t*math.cos(sl)+h*math.sin(sl)),HR+.02-t*math.sin(sl)+h*math.cos(sl),z])
    for i in range(12):
        t=(i+.5)/12*LR;a_=ed(t,.36);b_=ed(t,-D-.30);kb(tuple(a_),tuple(b_),LR/12-.004,.035,c=wc(.7,.85),seed=200+i,nx=16,u=(s*math.sin(sl),math.cos(sl),0))
    nr=6;exp_=LR/nr
    for r in range(nr):
        z=.40;i=0
        while z>-D-.34:
            w_=rg.uniform(.22,.36);top=max(-.02,r*exp_-.12);bot=(r+1)*exp_+rg.uniform(.02,.07);p=ed(top,z-w_/2,.050);q_=ed(bot,z-w_/2,.105+rg.uniform(-.008,.012));cc=np.array([.86,.62,.46])*float(rg.uniform(.62,1.08))
            kb(tuple(p),tuple(q_),w_-.014,.036,c=cc,seed=300+r*20+i,nx=8,r=.012,wear=.008,u=(s*math.sin(sl),math.cos(sl),0));z-=w_;i+=1
    # bargeboards front and back
    for z in(.40,-D-.34): kb(tuple(ed(-.02,z,-.03)),tuple(ed(LR+.05,z,-.03)),.055,.20,c=wc(1.05,1.15),seed=400+s,nx=20,u=(s*math.sin(sl),math.cos(sl),0))
for z0 in np.arange(.42,-D-.3,-.46):
    for s in(-1,1): p=np.array([s*.085,HR+.085,0]);kb((p[0],p[1],z0),(p[0],p[1],z0-.50),.22,.040,c=np.array([.86,.62,.46])*float(rg.uniform(.7,1.05)),seed=420+int(z0*9)+s,nx=8,u=(s*math.sin(sl),math.cos(sl),0))
# ---- sign
R_=RK@rot(0,0,-2);sc=k_(0,2.26,.075)
board(sc,1.30,.36,.07,R=R_@rot(90,0,0),c=np.array([1.,.86,.62])*2.1,seed=31,nx=24,r=.03,wear=.010)
for s in(-1,1): board(sc+R_@np.array([s*.60,0,-.035]),.30,.26,.05,R=R_@rot(90,0,0)@rot(0,s*4,0),c=np.array([1.,.86,.62])*1.6,seed=33+s,nx=8,r=.03,wear=.008);v,f,nn,uv=sphere(sc+R_@np.array([s*.52,.09,.035]),(.022,.022,.012),14,10);put('brass',v,f,uv,lin('#6d5a4a'),n=nn)
G_=[[(-.10,-.12),(-.10,.12),(.09,.12),(.09,.075)]];A_g=[[(-.12,-.12),(0,.125),(.12,-.12)],[(-.065,-.035),(.065,-.035)]]
Bv=[[(-.09,-.12),(-.09,.12)],[(-.09,.12),(.02,.118),(.065,.065),(.02,.012),(-.085,.008)],[(-.085,.008),(.04,.004),(.095,-.055),(.04,-.118),(-.09,-.12)]]
for L_,ox in((G_,-.33),(A_g,.0),(Bv,.33)):
    for st in L_:
        st=np.array(st);
        if L_ is Bv and len(st)>2: pts=spline(np.c_[st,st[:,0]*0],24)[:,:2]
        else: pts=np.concatenate([np.linspace(st[i],st[i+1],10) for i in range(len(st)-1)])
        tube(np.array([sc+R_@np.array([ox+p[0],p[1],.036]) for p in pts]),.0215,10,False,'#7a3d1a','wood',.4)
        for e in(pts[0],pts[-1]): v,f,nn,uv=sphere(sc+R_@np.array([ox+e[0],e[1],.036]),.0215,12,8);put('wood',v,f,uv*.1,lin('#7a3d1a'),n=nn)
# ---- lantern on a bracket by the door
LP=np.array([-1.14,1.20,.34]);p=np.array([k_(*q) for q in spline([(-1.14,1.52,.03),(-1.14,1.86,.12),(-1.14,1.98,.30),(-1.14,1.90,.38),(-1.14,1.86,.34)],30)]);tube(p,.013,10,False,'#3a322c','brass');lantern(k_(*LP),1.0)
# ---- inside: a folded plaid and a cushion
pillow(k_(0,.16,-1.42),(1.10,.13,.80),RK,'#ffffff',4,mat='plaid',k=60,uvs=.8,pipe='#c8553f')
# ---- bowl with food
BP=np.array([-1.62,float(gy(-1.62,.95)[0])+.015,.95])
v,f,uv,n=lathe(smoothprof([(.001,.02),(.20,.02),(.275,.0),(.292,.012),(.275,.07),(.235,.168),(.226,.186),(.208,.186),(.200,.165),(.19,.10),(.001,.09)],80),72,BP);put('china',v,f,uv,lin('#e0654a'),n=n)
v,f,nn,uv=sphere(BP+[0,.135,0],(.198,.075,.198),40,18);put('food',v,f,uv,lin('#6a3c1c'),n=nn)
for i in range(150):
    r_=.185*math.sqrt(rg.random());a_=rg.uniform(0,6.28);h=.135+.075*math.sqrt(max(0,1-(r_/.198)**2));v,f,nn,uv=sphere(BP+[math.cos(a_)*r_,h+.004,math.sin(a_)*r_],np.array([.026,.017,.022])*rg.uniform(.8,1.2),10,7,rx=rg.uniform(-40,40),rz=rg.uniform(-40,40),ry=rg.uniform(0,180));put('food',v,f,uv,lin(['#8a5226','#a0642e','#74421e'][i%3]),n=nn)
d=np.array([math.sin(.12),0,math.cos(.12)]);x_=np.array([d[2],0,-d[0]]);c0=BP+d*.262+[0,.092,0]   # little bone relief on the front
tube(np.linspace(c0-x_*.05,c0+x_*.05,10),.016,10,False,'#f6ead2','china')
for s in(-1,1):
    for t in(-1,1): v,f,nn,uv=sphere(c0+x_*s*.058+[0,t*.017,0],.020,14,10);put('china',v,f,uv,lin('#f6ead2'),n=nn)
# ---- stepping stones
for i,(x,z,s) in enumerate(((-.55,1.72,.30),(-.18,2.32,.27),(-.62,2.92,.32),(.35,1.95,.18))):
    v,f,nn,uv=sphere((0,0,0),1,48,20);v=np.sign(v)*np.abs(v)**[.9,.6,.9];w=1+.12*fbm(v*1.2+i*7,2,i);v=v*[s*1.2,.05,s]*w[:,None];v[:,1]+=.008*fbm(v*9,3,i+3);v+=[x,float(gy(x,z)[0])+.012,z];put('stone',v,f,uv,lin('#a7a0a8')*(.85+.2*fbm(v*5,2,3))[:,None])
# ---- flowers
def stem(p,h,lean,r=.010,leaves=3,ls=.16):
    p=np.array([p[0],float(gy(p[0],p[1])[0])-.02,p[1]]);a=rg.uniform(0,6.28);d=np.array([math.cos(a),0,math.sin(a)])*lean;P_=spline([p,p+[d[0]*.2*h,h*.5,d[2]*.2*h],p+[d[0]*h,h,d[2]*h]],14);tube(P_,np.linspace(r,r*.7,14),6,False,'#4c7a38','leaf')
    for i in range(leaves): j=int(1+i*9/max(1,leaves)+rg.uniform(0,2));b_=rg.uniform(0,6.28);leaf(P_[j],[math.cos(b_),.75,math.sin(b_)],(0,1,.2),ls*rg.uniform(.7,1.3),GR[rg.integers(5)],w=.17,k=6,m_=2,bend=.55)
    t=P_[-1]-P_[-2];return P_[-1],t/np.linalg.norm(t)
def head(c,d,s,n,col,col2,mid,w=.30,open_=1.32,lay=1):
    R=basis(d,roll=rg.uniform(0,360))
    for l in range(lay):
        for i in range(n): petal(R@rot(0,360*(i+.5*l)/n+rg.uniform(-4,4),0),c,.10*s,open_-.28*l+rg.uniform(-.08,.08),s*(1-.14*l),s*w,col,col2,nu=4,nv=5,curl=.10)
    v,f,nn,uv=sphere((0,0,0),(.21*s,.13*s,.21*s),16,10);q=v@R.T+c+R[:,1]*.02*s;put('petal',q,f,uv,lin(mid)*(.75+.35*fbm(v*60/s*.2,2,3))[:,None],x=np.c_[v[:,0]*0+.8,v*0])
def daisy(x,z,h,s): c,d=stem((x,z),h,rg.uniform(.05,.25));head(c,d+[0,.1,.75],s,13,'#d9dcec','#ffffff','#f0b428',w=.20)
def cosmos(x,z,h,s,c1='#8a4fb0',c2='#cba0ea'): c,d=stem((x,z),h,rg.uniform(.05,.25),leaves=4);head(c,d+[0,.0,.85],s,8,c1,c2,'#f4c43a',w=.42)
def butter(x,z,h,s): c,d=stem((x,z),h,rg.uniform(.05,.3));head(c,d+[0,.2,.6],s,7,'#f0a51e','#ffe05a','#b8691c',w=.40)
def bell(x,z,h):
    c,d=stem((x,z),h,.12,leaves=4,ls=.24);p0=c-d*h*.55
    for i in range(9):
        t=i/8;a_=i*2.4;o=np.array([math.cos(a_),0,abs(math.sin(a_))*.9+.1]);p=p0+d*h*.55*t+o*.055*(1-.4*t);s=.062*(1-.45*t);v,f,uv,nn=lathe(smoothprof([(.001,.9),(.35,.8),(.52,.3),(.62,-.2),(.95,-.55)],14),12,p,basis(-o*.35+[0,1,0]));v=p+(v-p)*s;put('petal',v,f,uv,lin('#5a6ae0')*(.8+.4*t),n=nn,x=[.7,0,0,0])
def puff(x,z,h,s):   # dandelion clock: every seed is a real filament
    c,d=stem((x,z),h,.08,.009,2);v,f,nn,uv=sphere(c,.022,12,8);put('leaf',v,f,uv,lin('#8a7a4a'),n=nn);N_=72;g_=np.arange(N_)+.5;ph=np.arccos(1-2*g_/N_);th=math.pi*(1+5**.5)*g_
    for a_,b_ in zip(ph,th):
        q=np.array([math.sin(a_)*math.cos(b_),math.cos(a_),math.sin(a_)*math.sin(b_)]);tube(np.array([c+q*s*t for t in(.15,.6,1.)]),np.array([.0014,.0012,.0012]),4,False,'#dfe6f4','down');u=np.cross(q,[.3,1,.2]);u/=np.linalg.norm(u);w=np.cross(q,u)
        for k in range(4): e=u*math.cos(k*1.571)+w*math.sin(k*1.571);tube(np.array([c+q*s,c+q*s*1.06+e*s*.12,c+q*s*1.09+e*s*.22]),np.array([.0012,.0011,.0009]),3,False,'#f4f8ff','down')
F_=[daisy,cosmos,butter]
for (x0,x1,z0,z1,n) in((-3.7,-2.25,-.7,.45,14),(2.75,4.2,-.4,1.0,14),(-3.3,-2.2,1.2,1.9,6),(2.1,3.0,1.55,2.1,5)):
    for i in range(n): x,z=rg.uniform(x0,x1),rg.uniform(z0,z1);front=z>1.1;F_[i%3](x,z,rg.uniform(.22,.40) if front else rg.uniform(.45,.95),rg.uniform(.10,.15))
for x,z in((-3.0,-.75),(-2.2,-.9),(-2.65,-.5),(3.3,-.8),(3.85,-.2),(3.0,-1.1),(-1.75,-1.05)): bell(x,z,rg.uniform(.85,1.2))
for x,z,h in((-2.42,.45,.62),(-2.75,.55,.52),(2.75,.75,.60),(3.35,.6,.72)): puff(x,z,h,.135)
# ---- bushes, trees, fence
for c,r,n in(((-3.6,.25,-1.9),(1.25,.95,.8),700),((-2.0,.1,-2.6),(1.1,.85,.7),560),((3.7,.25,-1.9),(1.2,.95,.8),700),((4.9,.2,-.6),(.9,.9,.8),380),((-4.6,.2,-.4),(.9,.8,.8),380)): bush(c,r,rg,n,.17)
for x,z,s in((-6.5,-7,1.7),(-3.6,-7.5,1.6),(-1.0,-8.5,1.5),(2.6,-8.2,1.6),(5.4,-7.2,1.7),(8.2,-8,2.0),(-9.5,-9,2.2)): bush((x,float(gy(x,z)[0])+s*.35,z),(s*1.05,s*.95,s*.7),rg,560,.19*s**.5,cols=['#2c5a48','#35684c','#264d4a','#3e7350'])
for i in range(46):
    x=-7.2+i*.32;z=-3.75;y=float(gy(x,z)[0])
    if rg.random()<.04: continue
    h=rg.uniform(.86,.94);kb0=np.array([x,y-.05,z]);beam(kb0,kb0+[rg.uniform(-.02,.02),h,0],.035,.135,mat='paint',c='#c9c6d4',seed=i,nx=8,up=(1,0,0));t=kb0+[0,h,0];v=np.array([t+[-.066,0,.017],t+[.066,0,.017],t+[0,.11,.017],t+[-.066,0,-.017],t+[.066,0,-.017],t+[0,.11,-.017]]);put('paint',v,np.array([(0,1,2),(4,3,5),(1,4,5),(1,5,2),(3,0,2),(3,2,5)]),None,lin('#c9c6d4'))
for h in(.28,.66): P_=np.array([(x,float(gy(x,-3.75)[0])+h,-3.79) for x in np.linspace(-7.3,7.5,40)]);[beam(P_[i],P_[i+1],.03,.08,mat='paint',c='#b9b6c4',seed=i,nx=3) for i in range(39)]
# ---- the bone: one smooth clay form, lit live (it moves)
bc=Clay();bc.cone((-.15,0,0),(.15,0,0),.034,.034,k=.03,bone='b')
for s in(-1,1):
    for t in(-1,1): bc.ell((s*.165,t*.036,0),(.046,.044,.040),k=.035,bone='b')
A2,v,f,n=mesh(bc,(-.26,-.12,-.08),(.26,.12,.08),h=.006,tris=3000);put('bone',v,f,None,lin('#efe2c4')*(.86+.14*fbm(v*14,3,2))[:,None],n=n)
LL=(k_(*LP)+[0,.255,0]);IN=k_(0,1.72,-1.25)
save('../out/kennel.pkl',world=((.16,.28,.95),.55),
 cool=[('SUN',(5,6,-3),.75,(.45,.62,1.),.15,(0,0,0)),('AREA',(-1.5,3.5,7),55,(.50,.55,1.),4.,(0,1,0))],
 warm=[('POINT',tuple(LL),62,(1,.56,.21),.07),('POINT',tuple(IN),95,(1,.60,.24),.08)],
 hide=['glass','glow','bone'],alb=dict(wood=.38,plaid=.6,paint=.8,soil=.4,hill=.4),extra=['petal'],ao=.7,nobake=dict(leaf=(.10,.15,.36),petal=(.12,.15,.34),down=(.3,.4,.8),bone=(0,0,0)))
json.dump(dict(lamp=LL.tolist(),inside=IN.tolist(),bowl=BP.tolist(),kennel=KP.tolist(),yaw=math.radians(KY),win=k_(W/2,1.18,-1.32).tolist()),open('../out/kennel.json','w'));print(open('../out/kennel.json').read())
