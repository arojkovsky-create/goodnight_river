"""The duck's floating nest, lily pads, banks and flowers. -> out/reeds.pkl. Water level is y=0."""
from setkit import *
from scipy.interpolate import CubicSpline
rng=np.random.default_rng(21);N0=np.array([-.95,0,.0])
PR=np.array([(.60,.17),(.80,.20),(.96,.32),(1.10,.40),(1.27,.33),(1.38,.15),(1.36,-.05),(1.15,-.20)]);_t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PR,axis=0),axis=1))];_t/=_t[-1];PS=CubicSpline(_t,PR);PD=PS.derivative()
def surf(s,th,o=0.):
    s=np.clip(s,0,1);p=PS(s);d=PD(s);d=d/np.linalg.norm(d,axis=-1,keepdims=True);n=np.stack([-d[...,1],d[...,0]],-1);q=np.c_[np.cos(th),np.sin(th),s*0];k=fbm(q*1.6,2,4);r=p[...,0]*(1+.06*k)+n[...,0]*o;y=p[...,1]+.06*fbm(q*2.3+5,2,9)+n[...,1]*o
    return np.c_[r*np.cos(th),y,r*np.sin(th)*.92]+N0
S_,T_=np.meshgrid(np.linspace(0,1,31),np.linspace(0,2*math.pi,121),indexing='ij');v=surf(S_.ravel(),T_.ravel(),-.035);f=gridf(30,120);n=vn(v,f);c0=np.c_[1.1*np.cos(T_.ravel()),0*S_.ravel(),1.1*np.sin(T_.ravel())]+N0
if (n*(v-c0)).sum()<0:f=f[:,::-1]
put('soil',v,f,None,lin('#5a4326')*(.7+.5*fbm(v*6,3,3))[:,None].clip(.3,1.4))
R_,T_=np.meshgrid(np.linspace(0,1,16),np.linspace(0,2*math.pi,61),indexing='ij');r=R_.ravel()*.75;th=T_.ravel();v=np.c_[r*np.cos(th),.165+0*r,r*np.sin(th)*.92]+N0;f=gridf(15,60);n=vn(v,f)
if n[:,1].sum()<0:f=f[:,::-1]
put('soil',v,f,None,lin('#75552c'))
GC=['#c99b4c','#b7873c','#d9b266','#a3773a','#8d7a3a','#e0c078','#94683a']
for i in range(1550):
    s0=rng.beta(1.5,1.6)*.95+.02;L=rng.uniform(.5,1.5)/(.7+PS(s0)[0]*.5);K=8;t=np.linspace(-.5,.5,K);th=rng.uniform(0,6.283)+t*L*(1 if i%2 else -1);s=s0+rng.normal(0,.10)*t*2*L+.015*np.sin(t*8+i);o=rng.uniform(-.02,.045)+.12*np.abs(t)**2.4*rng.uniform(-.2,2.2)
    rr=rng.uniform(.006,.0125)*(1-.6*np.abs(t)**1.5);tube(surf(s,th,o),rr,4,False,lin(GC[rng.integers(7)])*rng.uniform(.7,1.15),'straw')
for i in range(170):
    s0=rng.uniform(.3,.8);th0=rng.uniform(0,6.283);K=6;t=np.linspace(0,1,K);L=rng.uniform(.2,.6);p=surf(s0+t*rng.uniform(-.1,.15)*L,th0+rng.choice([-1,1])*t*L*.7,-.03+t*rng.uniform(.10,.30));p[:,1]-=t**2*rng.uniform(-.05,.12);tube(p,.009*(1-.75*t),4,False,lin(GC[rng.integers(7)]),'straw')
for i in range(900):
    r=.85*math.sqrt(rng.random());a=rng.uniform(0,6.283);yaw=rng.uniform(0,6.283);L=rng.uniform(.14,.32);t=np.linspace(-.5,.5,4);x=r*math.cos(a)+t*L*math.cos(yaw);z=(r*math.sin(a)+t*L*math.sin(yaw))*.92;y=.18+.09*np.clip(np.hypot(x,z)/.8,0,1.2)**3+rng.uniform(0,.045)+.05*t*rng.normal()
    tube(np.c_[x,y,z]+N0,rng.uniform(.004,.007),3,False,lin(GC[i%7])*rng.uniform(.8,1.15),'straw')
# lily pads: thick curled discs with a notch
def pad(x,z,r,yaw,seed,c='#5f9440'):
    k,m_=12,46;T_,A_=np.meshgrid(np.linspace(0,1,k+1),np.linspace(.13,2*math.pi-.13,m_+1),indexing='ij');T_=T_.ravel();A_=A_.ravel();rr=r*T_*(1+.035*np.sin(A_*5+seed)+.02*np.sin(A_*11));y=.014+.030*r/.4*T_**6*(1+.7*np.sin(A_*2+seed))+.006*np.sin(A_*7+seed)*T_**2
    w=np.c_[rr*np.cos(A_),y,rr*np.sin(A_)]@rot(0,yaw,0).T+[x,0,z];ve=np.clip(1-np.abs(np.sin(A_*7.5))*7*T_.clip(.15,1),0,1);col=lin(c)*(.60+.45*T_)[:,None]*(1+.5*ve)[:,None]*(1+.22*fbm(np.c_[w[:,0]*5,w[:,2]*5,T_*0+seed],3,seed))[:,None];col=col*(1-np.clip(T_-.90,0,1)*4)[:,None]+lin('#8e5a3c')*(np.clip(T_-.90,0,1)*4)[:,None]
    f=gridf(k,m_);n=vn(w,f)
    if n[:,1].sum()<0:f=f[:,::-1]
    put('pad',w,f,np.c_[A_,T_],col)
def lily(x,z,s,yaw,seed,y=.03,pink=0):
    c=np.array([x,y,z]);R=rot(0,yaw,0);a0='#e9a0b4' if pink else '#f3d9c0';a1='#fff0ee' if pink else '#fffaf0'
    for nn,ti,L,W,cup,o in((9,-14,.30,.125,.55,0),(9,-34,.275,.115,.55,20),(7,-54,.235,.10,.50,8),(5,-70,.18,.08,.45,30)):
        for i in range(nn): petal(c+[0,.012*s,0],R@rot(0,i*360/nn+o+(seed*13+i*7)%7,0)@rot(ti+(i%3)*3,0,0),L*s,W*s,cup,a0,a1,i+seed,'lily',k=9,m=6,tip=.72)
    for i in range(26):
        a=i*2.4;q=.045*math.sqrt(i/26)*s;d=R@np.array([math.cos(a)*q,.05*s,math.sin(a)*q]);e=d*[1.7,2.0,1.7];tube(np.array([c+d*.3,c+d,c+e]),.0055*s,5,False,'#f6b52c','lily');ball(c+e,.0095*s,'#ffcf4a','lily',seg=6,rings=5)
PADS=[(1.02,1.35,.42,20,1),(.42,1.85,.36,200,2),(1.95,.60,.40,120,3),(-2.15,1.75,.40,300,4),(2.45,1.75,.46,75,5),(1.55,-1.1,.36,10,6),(2.6,-.6,.38,170,7),(.35,-1.9,.34,60,8),(1.7,-2.7,.38,230,9),(-1.0,2.15,.32,140,10),(3.0,.55,.33,20,11),(1.35,2.45,.32,100,12)]
for q in PADS: pad(*q,c=['#5f9440','#6f9c3c','#4f8a48'][q[4]%3])
for q in((1.04,1.33,1.05,20,1,.03,0),(-2.13,1.74,1.1,60,2,.03,1),(2.46,1.72,1.15,10,3,.03,0),(1.56,-1.1,.9,40,4,.03,1),(1.72,-2.72,.9,80,5,.03,0)): lily(*q)
# mud banks under the reeds
def bank(x,z,rx,rz,h,seed):
    k,m_=22,64;T_,A_=np.meshgrid(np.linspace(0,1,k+1),np.linspace(0,2*math.pi,m_+1),indexing='ij');T_=T_.ravel();A_=A_.ravel();w=1+.22*fbm(np.c_[np.cos(A_)*1.3,np.sin(A_)*1.3,A_*0+seed],3,seed);v=np.c_[x+rx*T_*w*np.cos(A_),0*T_,z+rz*T_*w*np.sin(A_)];v[:,1]=(h+.18)*(1-T_**2.2)-.18+.05*fbm(v*[2.4,0,2.4]+seed,3,seed)*(1-T_**3);f=gridf(k,m_);n=vn(v,f)
    if n[:,1].sum()<0:f=f[:,::-1]
    g=np.clip(v[:,1]*9,0,1)[:,None];put('bank',v,f,v[:,[0,2]],(lin('#3b2d20')*(1-g)+lin('#4e6a2c')*g)*(.8+.4*fbm(v*5,2,seed))[:,None],fur=(g[:,0]*.9))
for q in((-2.9,-1.25,2.0,1.0,.16,1),(-3.5,.9,1.05,.9,.16,2),(3.75,-.2,1.0,1.7,.16,3),(3.35,2.4,.8,.55,.10,4),(-3.2,2.75,.75,.45,.09,5)): bank(*q)
def stone(x,z,s,seed,y=0):
    v,f,n,u=sphere((0,0,0),1,30,20);v=v*(1+.20*fbm(v*1.3+seed,3,seed)+.05*fbm(v*5+seed,2,seed+1))[:,None]*np.array([s*1.2,s*.62,s*.9]);v=v@rot(0,seed*47,0).T+[x,y,z];n=vn(v,f)
    if (n*(v-np.array([x,y,z]))).sum()<0:f=f[:,::-1];n=-n
    mo=np.clip(n[:,1]*1.4-.35+.6*fbm(v*6,2,3),0,1)[:,None];wet=np.clip((v[:,1]-.02)*14,.35,1)[:,None];put('stone',v,f,u,(lin('#8b8f98')*(1-mo)+lin('#5d7a34')*mo)*wet)
for i,q in enumerate(((2.55,2.35,.24),(2.95,2.10,.17),(-2.55,2.35,.20),(-2.9,2.1,.27),(2.72,-1.35,.22),(-2.25,2.62,.12),(2.2,2.62,.13))): stone(*q,i+1)
# umbels of pink flowers
def umbel(x,z,h,lean,yaw,seed,y=0):
    d=rot(lean,yaw,0)@[0,1,0];t=np.linspace(0,1,12);side=rot(0,yaw,0)@np.array([0,0,1.]);p=np.array([x,y,z])+d*h*t[:,None]+side*(t**2*h*.10)[:,None];tube(p,.013*(1-.4*t),6,False,'#5c7a3a','leaf')
    for j in range(4): leafblade(p[2+2*j],yaw+j*140,.34-.03*j,.07,1.0,'#6c8f42',tilt=.5,k=8)
    e=p[-1]
    for i in range(13):
        a=i*2.4;q=.17*math.sqrt((i+.5)/13);o=side*0+np.array([math.cos(a)*q,.10-q*.35,math.sin(a)*q]);c=e+o;tube(np.array([e,e+o*.55+[0,.01,0],c]),.0045,4,False,'#6d8a44','leaf')
        for k in range(5): petal(c,rot(0,k*72+i*20,0)@rot(-20,0,0),.050,.046,.5,'#d8628c','#ffd0d8',i+k,k=4,m=2,tip=.6)
        ball(c+[0,.008,0],.010,'#ffd35c',seg=6,rings=5)
for q in((3.05,2.05,1.10,8,200,1),(3.32,2.45,.82,14,120,2),(2.72,2.42,.62,16,250,3),(-2.95,2.62,.85,10,60,4),(-3.32,2.35,1.15,6,150,5),(-2.62,2.75,.55,18,20,6)): umbel(*q)
json.dump(dict(nest=N0.tolist()),open('../out/reeds.json','w'))
export('../out/reeds.pkl',_lantern=np.array([.62,1.22,.30]),_kind='reeds')
