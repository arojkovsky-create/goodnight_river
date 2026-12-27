"""The hedgehog's home: a hollow under the roots of an old oak, seen from outside at night."""
from geo import *
import time
t0=time.time();rng=np.random.default_rng(7)
def fl(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z]
    side=np.clip((np.abs(x-.05)-1.75)/1.6,0,1);side=side*side*(3-2*side)
    hill=(1.05+.30*np.sin(x*1.3+1))*side*np.clip(1-(z-.2)/3.2,0,1)
    front=-.35*np.clip((z-2.3)/2.2,0,1)**1.5
    return .05*fbm(P*1.1,3,41)+.016*fbm(P*4.5,3,42)+hill+front+.16*side*fbm(P*1.8,2,43)
FLOOR[0]=fl
# ---- ground: one piece from the hollow to the mossy banks
nx,nz=230,190;X,Z=np.meshgrid(np.linspace(-5.4,5.4,nx+1),np.linspace(-2.4,4.6,nz+1),indexing='ij');v=np.c_[X.ravel(),fl(X.ravel(),Z.ravel()),Z.ravel()]
q=np.abs(v[:,0]-.05);nzv=fbm(v*2.1,3,51);path=np.clip((q-1.45-.25*np.clip(v[:,2]-1,0,2)+nzv*.45)*2.6,0,1);moss=path*np.clip(.9+.5*fbm(v*3.3,2,52),.25,1)
c=lin('#b98a5c')*(1-.45*moss[:,None])*(.85+.25*fbm(v*1.7,3,61)[:,None]);put('soil',v,gridf(nx,nz,flip=True),np.c_[v[:,0]/2.2,v[:,2]/2.2],c,fur=moss)
# ---- earthen wall of the hollow
NU,NV=170,80;U,V_=np.meshgrid(np.linspace(0,1,NU+1),np.linspace(0,1,NV+1),indexing='ij');an=math.radians(-28)+math.radians(236)*U;h=V_.ravel();d=np.c_[np.cos(an).ravel(),h*0,-np.sin(an).ravel()]
pr=np.cos(h**1.8*math.pi/2)**.6;n1=fbm(np.c_[d[:,0]*2.2,h*2.4,d[:,2]*2.2],4,3);n2=fbm(np.c_[d[:,0]*7,h*7,d[:,2]*7],3,9,ridge=True)
v=np.c_[d[:,0]*2.02,h*0,d[:,2]*1.50]*((1+.10*n1+.02*n2)*pr)[:,None];v[:,1]=2.42*np.sin(h*math.pi/2)**.95-.12;v+=[.05,0,.05]
f=gridf(NU,NV);n=vn(v,f)
if (n*(np.array([0,1,.3])-v)).sum()<0:f=f[:,::-1]
put('soil',v,f,np.c_[U.ravel()*3.4,h*1.5],lin('#c4a474')*(.85+.35*n1+.18*n2)[:,None])
# ---- the oak
R=Roots()
R.chain([(.10,8.4,-1.2,1.05),(.10,6.2,-1.15,1.2),(.10,4.2,-1.10,1.35),(.10,3.1,-1.0,1.62),(.10,2.5,-.95,1.85)],12,k=.5)
def root(*P,n=16,k=.20): R.chain(P,n,k)
root((-.55,3.9,-.2,.42),(-.95,2.85,.25,.36),(-1.62,2.05,.72,.29),(-2.02,1.15,.98,.235),(-2.12,.40,1.12,.20),(-2.42,-.12,1.42,.15),n=22)
root((.75,3.9,-.2,.42),(1.15,2.80,.22,.36),(1.85,1.98,.62,.28),(2.32,1.15,.86,.23),(2.42,.45,1.02,.20),(2.75,-.05,1.35,.15),n=22)
root((-1.2,3.6,-.7,.50),(-2.0,2.55,-.25,.38),(-2.95,1.85,.10,.29),(-3.75,1.32,.45,.22),(-4.6,.95,.95,.15),n=20)
root((1.4,3.6,-.7,.50),(2.25,2.55,-.3,.37),(3.20,1.90,.05,.28),(4.05,1.42,.42,.21),(4.9,1.05,.9,.14),n=20)
root((-.2,3.6,.05,.34),(-.55,2.78,.48,.27),(-1.10,2.38,.80,.20),(-1.72,2.05,1.0,.15),(-2.35,1.62,1.15,.115),(-2.85,1.25,1.45,.08),n=20)
root((.35,3.6,.05,.32),(.62,2.75,.50,.25),(1.15,2.35,.78,.18),(1.85,2.12,.98,.14),(2.65,1.72,1.12,.11),(3.3,1.30,1.5,.075),n=20)
root((.10,3.3,.15,.26),(.05,2.62,.52,.19),(.35,2.28,.62,.13),(.95,2.10,.60,.105),(1.35,1.65,.45,.10),(1.50,.95,.22,.095),(1.42,.30,.10,.09),(1.50,-.15,.05,.07),n=26,k=.12)
root((-1.75,1.82,.98,.09),(-1.05,2.16,1.02,.125),(-.25,2.36,1.02,.135),(.65,2.30,.98,.13),(1.45,1.98,.88,.11),(2.05,1.55,.92,.08),n=22,k=.10)
root((-1.25,2.62,.72,.10),(-.45,2.50,1.0,.105),(.25,2.62,.98,.10),(.95,2.52,.86,.10),(1.55,2.30,.78,.08),n=18,k=.10)
root((-.15,3.3,.45,.12),(-.05,2.75,.86,.10),(.22,2.42,1.02,.075),(.55,2.2,1.04,.05),(.74,1.98,.98,.022),n=14,k=.09)
root((1.40,1.52,.40,.075),(1.78,1.38,.52,.07),(2.28,1.42,.80,.065),n=8,k=.10)
root((1.72,1.95,.35,.09),(1.85,1.30,.02,.08),(1.95,.60,-.12,.075),(2.0,-.1,-.15,.06),n=14,k=.10)
root((-1.55,2.05,.35,.10),(-1.75,1.40,.05,.085),(-1.82,.65,-.10,.075),(-1.9,-.1,-.12,.06),n=14,k=.10)
root((-1.95,1.05,1.0,.10),(-2.45,.62,1.45,.085),(-2.95,.55,2.0,.06),(-3.4,.42,2.6,.035),n=14,k=.12)
root((2.32,1.0,.92,.10),(2.80,.62,1.40,.085),(3.25,.60,1.95,.06),(3.8,.42,2.6,.035),n=14,k=.12)
R.carve((.05,.55,.0),(1.98,1.86,1.62),k=.10)
v,f,n,uv,rd=R.mesh((-5.0,-.35,-1.7),(5.0,7.8,2.8),.038,215000,amp=.072,smooth=lambda v,n:np.clip(1.35-np.sqrt((((v-[.05,.55,0])/[1.98,1.86,1.62])**2).sum(1)),0,.35)*8*np.clip(-(n*(v-[.05,.55,0])).sum(1)*3,0,1),keep=lambda v:(v[:,1]<7.6)&(v[:,2]>-1.25)&(v[:,1]>-.3))
gy=fl(v[:,0],v[:,2]);ms=np.clip((n[:,1]-.30+.55*fbm(v*2.4,3,71))*2.2,0,1)*np.clip(1-np.abs(v[:,1]-1.7)/1.9,0,1)*(np.abs(v[:,0])>.55)*(v[:,2]>-.4)
tn=(np.clip(.58+.95*rd,.08,1.35)*np.clip(.72+.10*v[:,1]+.2*fbm(v*.9,2,72),.5,1.15))[:,None]
put('bark',v,f,uv,(lin('#a5804e')*tn)*(1-ms[:,None]*.6)+lin('#3c4a1c')*ms[:,None]*.6,fur=np.clip(ms*1.25,0,1),n=n)
for i in range(22):   # rootlets hanging from the ceiling
    a=rng.uniform(-1.45,1.6);z=rng.uniform(-.7,.45);L=rng.uniform(.18,.62);y=2.30*math.sqrt(max(.1,1-(a/2.05)**2-(z/1.6)**2));Q=spline([(a,y+.12,z,.030),(a+.05,y-L*.4,z+.04,.020),(a+rng.uniform(-.12,.12),y-L,z+.03,.004)],14);tube(Q[:,:3],np.maximum(Q[:,3]*(1+.25*np.sin(np.arange(14)*1.7+i)),.003),9,False,'#8a6242','bark')
# ---- rocks, boulders under the moss
for c,r,s,m in [((-3.3,.25,2.75),(.62,.42,.5),1,.95),((3.45,.22,2.65),(.72,.44,.55),2,.95),((-2.55,.0,2.85),(.32,.2,.26),3,.25),((2.55,-.06,2.75),(.26,.17,.22),4,.2),((-4.3,.9,1.6),(.8,.7,.8),5,1),((4.4,.95,1.5),(.85,.75,.8),6,1),((1.95,-.12,3.15),(.18,.12,.15),8,0)]:
    rockblob(c,r,s,sub=30,mossy=m,tint='#8f8790',mat='stone')
for i in range(34):
    x,z=rng.uniform(-1.9,2.0),rng.uniform(.9,3.3);s=rng.uniform(.012,.034);rockblob((x,fl(x,z)[0]+s*.3,z),(s*1.3,s*.75,s),100+i,sub=7,amp=.15,ry=rng.uniform(0,180),mat='stone',tint='#a08a74')
# ---- bed of oak leaves
LC=['#c9762c','#b05a22','#d99a3c','#96502a','#c08a34','#a86a2c','#e0a850','#8a4a28'];BC=np.array([-.50,.35])
bed=lambda x,z:.20*np.exp(-(((x-BC[0])/.98)**2+((z-BC[1])/.70)**2)**2)
FLOOR[0]=lambda x,z:fl(x,z)+bed(np.asarray(x,float),np.asarray(z,float))
nb=60;X,Z=np.meshgrid(np.linspace(-1.25,1.25,nb+1),np.linspace(-1,1,nb+1),indexing='ij');vb=np.c_[X.ravel()+BC[0],X.ravel()*0,Z.ravel()+BC[1]];vb[:,1]=FLOOR[0](vb[:,0],vb[:,2])-.018+.03*fbm(vb*6,2,5)*(bed(vb[:,0],vb[:,2])>.03);put('soil',vb,gridf(nb,nb,flip=True),vb[:,[0,2]]/1.5,lin('#8a5228')*(.8+.3*fbm(vb*9,2,8))[:,None])
for i in range(230):
    a=rng.uniform(0,2*math.pi);r=math.sqrt(rng.uniform(0,1))*1.28;x,z=BC[0]+math.cos(a)*r*1.02,BC[1]+math.sin(a)*r*.78
    leaf((x,z,rng.uniform(0,.05)),rng.uniform(.17,.29),rng.uniform(0,360),rng.uniform(-24,14),rng.uniform(-32,32),LC[rng.integers(8)],i,int(rng.random()<.3),k=15,m_=6)
FLOOR[0]=fl
for i in range(26):
    x,z=rng.uniform(-1.7,2.1),rng.uniform(1.3,3.2);leaf((x,z),rng.uniform(.13,.24),rng.uniform(0,360),rng.uniform(-14,6),rng.uniform(-22,22),LC[rng.integers(8)],300+i,int(rng.random()<.3),k=20,m_=8)
# ---- acorns
def acorn(p,s,Rm,seed):
    t=np.linspace(0,1,22);nut=np.c_[np.sin(t**.85*math.pi*.5)*.5+1e-3,0*t];nut=smoothprof([(.001,-.78),(.035,-.74),(.12,-.68),(.34,-.46),(.44,-.12),(.42,.12),(.36,.2)],26)
    v,f,uv,n=lathe(nut*s,22,p,Rm);y=np.tile(nut[:,1],23)[:,None];put('acorn',v,f,uv,lin('#b8651f')*(.85+.45*np.clip(-y,0,1))+lin('#e8b060')*np.clip(.25-np.abs(y+.05),0,1)*.6,n=n)
    cp=smoothprof([(.47,.02),(.53,.06),(.52,.20),(.38,.38),(.16,.47),(.05,.49),(.045,.66),(.001,.68)],34)
    def fn(v,A_,J):
        r=np.hypot(v[:,0],v[:,2]);k=1+.05*np.abs(np.sin(A_*9+J*1.45))*(J<24);v[:,0]*=k;v[:,2]*=k;v[:,1]+=s*.03*np.sin(J*2.1)*(J<24);return v
    v,f,uv,n=lathe(cp*s,36,p,Rm,fn=fn);put('acorn',v,f,uv,lin('#6d4a28')*(.75+.45*np.abs(np.sin(uv[:,0]*2*math.pi*9+np.tile(np.arange(34),37)*1.45)))[:,None],n=n,x=[1,0,0,0])
AC=[(1.02,.12,.42),(1.32,.12,.55),(1.62,.13,.62),(1.18,.12,.80),(1.50,.12,.92),(1.88,.13,.75),(1.20,.31,.55),(1.48,.32,.68),(1.74,.31,.55),(1.36,.32,.30),(1.62,.33,.36),(1.44,.50,.52),(1.62,.50,.48),(1.90,.30,.42),(1.12,.12,.15)]
for i,(x,y,z) in enumerate(AC): acorn((x,y+fl(x,z)[0]+.02,z),rng.uniform(.165,.20),rot(rng.uniform(50,120),rng.uniform(0,360),rng.uniform(-25,25)),i)
for i,(x,z) in enumerate([(1.55,1.75),(1.92,1.62)]): acorn((x,fl(x,z)[0]+.115,z),.20,rot([112,68][i],[-35,205][i],0),40+i)
# ---- glowing mushrooms
WA='#ffb04a';W2='#ff8a3c'
def shroom(x,z,h,r,col,seed,lean,ry,y=None): mushroom((x,(fl(x,z)[0] if y is None else y)-.03,z),h,r,col,seed,lean,ry,'#ffe2a8')
for m in [(.78,-.42,.62,.19,WA,1,8,20),(.56,-.32,.36,.12,W2,2,-14,60),(.98,-.30,.40,.13,WA,3,16,120),(-1.86,1.62,.60,.24,WA,4,-8,10),(-2.10,1.86,.36,.15,W2,5,-16,-40),(-1.62,1.90,.30,.14,WA,6,14,30),(-1.78,2.12,.17,.08,W2,7,10,80),(2.25,2.05,.30,.12,WA,8,10,0),(2.42,2.20,.18,.075,W2,9,-10,0)]: shroom(*m)
for x,y,z,h,r,s in [(-2.62,1.62,1.32,.17,.085,11),(-2.45,1.70,1.28,.11,.055,12),(2.92,1.62,1.25,.16,.08,13)]: shroom(x,z,h,r,W2,s,6,0,y=y)
# ---- ferns
def fern(c,L,yaw,arch,seed,n=19):
    rg=np.random.default_rng(seed);t=np.linspace(0,1,24);p=np.c_[np.zeros(24),L*(t*1.0-.42*arch*t**2.2),L*.62*arch*t**1.4];Rm=rot(0,yaw,0);w=p@Rm.T+np.array(c);tube(w,.013*(1.05-t)*L,7,False,'#5f7a2c','leaf')
    for i in range(1,n+1):
        s=i/(n+1);q=np.array([np.interp(s,t,p[:,k]) for k in range(3)]);T=np.array([np.interp(min(1,s+.03),t,p[:,k]) for k in range(3)])-q;T/=np.linalg.norm(T);le=L*.36*math.sin(min(1,s*1.25+.16)*math.pi)**.7*(1-.45*s)+.02
        up=np.cross(T,[1,0,0]);up/=np.linalg.norm(up)
        for sd in (1,-1):
            k,m_=9,4;a,b_=np.meshgrid(np.linspace(0,1,k+1),np.linspace(-1,1,m_+1),indexing='ij');a=a.ravel();b_=b_.ravel();wd=le*.092*np.sin(np.clip(a*.94+.06,0,1)*math.pi)**.6*(1-.35*a)*(1+.16*np.sin(a*26))
            dr=np.array([sd,0,0])*.88+T*.47;dr/=np.linalg.norm(dr);sdv=np.cross(up,dr);vv=q+dr*(a*le)[:,None]+sdv*(b_*wd)[:,None]+up*(np.abs(b_)*wd*.35-.22*le*a**2*sd*0-.20*le*a**2)[:,None]
            put('leaf',vv@Rm.T+np.array(c),gridf(k,m_),np.c_[b_,a],lin('#6f9a34')*(.55+.5*s+.25*(1-np.abs(b_)))[:,None]*[1,1,.8])
for i,(x,z,L,yw,ar) in enumerate([(-2.42,1.22,1.05,-30,.8),(-2.30,1.40,.85,20,.9),(-2.60,1.35,.85,-75,.95),(-2.2,1.2,.75,65,1.0),(2.34,1.40,1.30,-14,.62),(2.45,1.55,1.0,30,.85),(2.25,1.55,.95,-62,.9),(2.62,1.45,1.0,80,.9),(2.40,1.62,.75,5,1.05),(-3.4,1.2,1.1,-10,.8),(3.5,1.2,1.2,14,.8)]): fern((x,fl(x,z)[0]-.03,z),L,yw,ar,i)
# ---- distant trees
for i,(x,z,r) in enumerate([(-6.4,-4.2,.42),(-4.6,-5.6,.36),(-8.2,-6.5,.55),(-3.4,-7.5,.34),(5.2,-4.6,.44),(6.9,-5.8,.48),(3.7,-7.0,.36),(8.8,-7.5,.6),(-5.6,-8.5,.4),(4.6,-9,.4),(7.6,-9.5,.45),(-7.4,-10,.5),(-5.2,-2.9,.30),(5.9,-3.0,.34),(-7.2,-3.6,.45),(7.8,-3.4,.42)]):
    t=np.linspace(0,1,14);v=tube(np.c_[x+.25*np.sin(t*3+i),-1+t*9,z+0*t],r*(1.5*np.exp(-t*9)+1-.45*t),14,False,'#6a6a88','far')
    for j in range(4):
        y=2.0+j*1.1+.3*math.sin(i+j);a=i*2.1+j*2.4;s=np.linspace(0,1,8)[:,None];tube(np.array([x,y,z])+np.array([math.cos(a),.75,math.sin(a)*.4])*s*1.9+np.array([0,.35,0])*s**2,r*.32*(1.02-s[:,0]),7,False,'#6a6a88','far')
lp=(.74,float(fl(.74,1.66)[0]),1.66);lantern(lp,1.12)
save('../out/burrow.pkl',lamp=dict(p=(lp[0],lp[1]+.20,lp[2]),e=600,col=(1,.78,.50),size=.05),cool=[dict(t='AREA',p=(-5.5,6.5,4.5),e=430,col=(.34,.46,1.),size=2.6,to=(0,1,0)),dict(t='AREA',p=(4.5,5.2,-1.5),e=170,col=(.30,.42,1.),size=2.,to=(2.5,1.3,0.8))],sky=((.10,.16,.42),.55),emit=dict(mush=2.6),skip=['glass'],nobake=[],alb=dict(soil=.55,bark=.5,leaf=.7,stone=.6,acorn=.6,mush=.9),lantern=list(lp))
json.dump(dict(lantern=[float(x) for x in lp]),open('../out/burrow.json','w'))
print(round(time.time()-t0,1),'s')
