"""The stork's nest on a post above the valley. -> out/nest.pkl"""
from setkit import *
from scipy.interpolate import CubicSpline
rng=np.random.default_rng(11)
PR=np.array([(.70,-.10),(1.0,-.03),(1.28,.14),(1.45,.33),(1.64,.40),(1.86,.29),(1.99,.03),(1.88,-.32),(1.55,-.62),(1.05,-.82),(.45,-.92)]);_t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(PR,axis=0),axis=1))];_t/=_t[-1];PS=CubicSpline(_t,PR);PD=PS.derivative()
def surf(s,th,o=0.):
    s=np.clip(s,0,1);p=PS(s);d=PD(s);d=d/np.linalg.norm(d,axis=-1,keepdims=True);n=np.stack([-d[...,1],d[...,0]],-1)  # outwards
    q=np.c_[np.cos(th),np.sin(th),s*0];k=fbm(q*1.6,2,4);r=p[...,0]*(1+.045*k)+n[...,0]*o;y=p[...,1]+.07*fbm(q*2.3+5,2,9)*np.clip(1-np.abs(s-.4)*2,0,1)+n[...,1]*o
    return np.c_[r*np.cos(th),y,r*np.sin(th)]
# clay heart that closes the gaps
S_,T_=np.meshgrid(np.linspace(0,1,41),np.linspace(0,2*math.pi,121),indexing='ij');v=surf(S_.ravel(),T_.ravel(),-.055);f=gridf(40,120);n=vn(v,f);c0=np.c_[1.5*np.cos(T_.ravel()),0*S_.ravel(),1.5*np.sin(T_.ravel())]
if (n*(v-c0)).sum()<0:f=f[:,::-1]
put('soil',v,f,np.c_[T_.ravel()*2,S_.ravel()*2],lin('#4a3322')*(.7+.5*fbm(v*5,3,3))[:,None].clip(.3,1.4))
# bowl floor
R_,T_=np.meshgrid(np.linspace(0,1,22),np.linspace(0,2*math.pi,73),indexing='ij');r=R_.ravel()*.92;th=T_.ravel();v=np.c_[r*np.cos(th),-.13+.05*r**2+.02*fbm(np.c_[r*np.cos(th)*3,r*0,r*np.sin(th)*3],3,5),r*np.sin(th)];f=gridf(21,72);n=vn(v,f)
if n[:,1].sum()<0:f=f[:,::-1]
put('soil',v,f,v[:,[0,2]],lin('#6b4c2c'))
TW=['#7d5c3c','#684a30','#8f6d49','#5a4030','#a07d56','#76604a','#8a7a66','#4e382a']
def twig(p,r,col,seg=6,knot=0):
    K=len(p);t=np.linspace(0,1,K);rr=r*(1-.55*np.abs(t-.35)**1.5)*(1+.16*np.sin(t*23+knot));v=tube(p,rr,seg,False,lin(col)*(.75+.5*rng.random()),'twig',3);q=M['twig'][-1];q['c']=q['c']*(1+.22*np.sin(q['uv'][:,1]*12.566+knot)*.6+.15*rng.standard_normal(len(q['c']))*.5)[:,None].clip(.5,1.6)
for i in range(1500):
    s0=rng.beta(1.6,1.5)*.97+.02;L=rng.uniform(.5,1.5)/(.6+PS(s0)[0]*.6);K=9;t=np.linspace(-.5,.5,K);th=rng.uniform(0,2*math.pi)+t*L*(1 if i%2 else -1);sl=rng.normal(0,.085);s=s0+sl*t*2*L+.012*np.sin(t*9+i);mid=abs((math.degrees(th[4])%360)-120)<24;o=rng.uniform(-.03,.055*(.2 if mid else 1))+(.0 if mid else 1)*.10*np.abs(t)**2.5*rng.uniform(-.2,2.0)+.012*np.sin(t*13+i)
    twig(surf(s,th,o),rng.choice([.009,.012,.016,.021],p=[.3,.35,.25,.1])*1.15,TW[rng.integers(8)],5 if i%3 else 6,i)
for i in range(150):   # loose ends that stick out
    s0=rng.uniform(.38,.93);th0=rng.uniform(0,2*math.pi);
    if abs(math.degrees(th0)-120)<34 and s0<.8:continue
    K=7;t=np.linspace(0,1,K);L=rng.uniform(.25,.7);sd=rng.choice([-1,1]);p=surf(s0+t*rng.uniform(-.05,.10)*L,th0+sd*t*L*.55,-.05+t*rng.uniform(.10,.34)+.05*t**2);p[:,1]+=t**2*rng.uniform(-.06,.12);twig(p,rng.uniform(.007,.013),TW[rng.integers(8)],5,i)
    if i%5==0:
        e=p[-1];
        for j in range(rng.integers(2,5)): leafblade(p[-1-j%3]+rng.normal(0,.006,3),rng.uniform(0,360),rng.uniform(.07,.11),rng.uniform(.035,.05),rng.uniform(.3,1.2),['#7d9440','#93a34b','#64803a'][j%3],tilt=rng.uniform(.4,1.2),k=5)
# straw bed
for i in range(1500):
    r=1.12*math.sqrt(rng.random());a=rng.uniform(0,6.283);yaw=rng.uniform(0,6.283);L=rng.uniform(.18,.42);t=np.linspace(-.5,.5,5);x=r*math.cos(a)+t*L*math.cos(yaw);z=r*math.sin(a)+t*L*math.sin(yaw);rr=np.hypot(x,z);y=-.10+.10*np.clip(rr,0,1.3)**2.6+rng.uniform(-.01,.055)+.05*t*rng.normal()+.05*np.abs(t)*rng.random()
    tube(np.c_[x,y,z],rng.uniform(.0035,.006),3,False,lin(['#d9b25f','#c99a48','#e6c67c','#b98a3e'][i%4])*rng.uniform(.75,1.1),'straw')
# post, cart wheel, ladder
def wood(v0,amp,seed,c):
    q=M['wood'][-1];d=fbm(np.c_[q['uv'][:,1]*16,q['uv'][:,0]*1.1,q['uv'][:,0]*0+seed],4,seed,ridge=True);q['v']=q['v']+q['n']*(d*amp)[:,None];q['c']=lin(c)*(.62+.5*d+.12*fbm(q['v']*2,2,seed))[:,None].clip(.2,1.5);q['n']=vn(q['v'],q['f'])
K=190;t=np.linspace(0,1,K);p=np.c_[.03*np.sin(t*5),-.80-t*12.6,.02*np.cos(t*4)];tube(p,.36+.05*t+.02*np.sin(t*9),64,False,'#ffffff','wood',1.);wood(0,.028,3,'#7a5638')
a=np.linspace(0,2*math.pi,120,endpoint=False);w=np.c_[1.34*np.cos(a),-.93+a*0,1.34*np.sin(a)];tube(np.r_[w,w[:1]],.075,14,True,'#ffffff','wood',1.);wood(0,.008,5,'#6d4a30')
for i in range(10):
    q=i*math.pi/5+.2;d=np.array([math.cos(q),0,math.sin(q)]);tube(np.array([0,-.95,0])+d*np.linspace(.2,1.34,26)[:,None],.045,12,False,'#ffffff','wood',1.);wood(0,.006,20+i,'#7d5839')
for i in range(4):   # struts from the post to the wheel
    q=i*math.pi/2+.6;d=np.array([math.cos(q),0,math.sin(q)]);u=np.linspace(0,1,30)[:,None];tube(d*(.36+.85*u)+np.array([0,-1.95,0])+u*np.array([0,.97,0]),.055,12,False,'#ffffff','wood',1.);wood(0,.008,40+i,'#6d4a30')
top=np.array([-1.62,.60,1.16]);bot=np.array([-2.5,-13.4,3.0])
for s in (-1,1):
    u=np.linspace(0,1,120)[:,None];tube(top+[s*.23,0,0]+(bot-top)*u,.042,12,False,'#ffffff','wood',1.);wood(0,.006,60+s,'#94693f')
for i in range(24):
    c=top+(bot-top)*(.035+i*.041);tube(c+np.linspace(-.29,.29,14)[:,None]*[1,0,0],.030,10,False,'#ffffff','wood',1.);wood(0,.004,70+i,'#a47848')
# crooked bough that holds the lantern
B=CubicSpline([0,.25,.5,.75,1],[(1.38,-.25,-.75),(1.66,.55,-.72),(1.72,1.30,-.52),(1.66,1.92,-.18),(1.36,2.12,.16)]);u=np.linspace(0,1,70);tube(B(u),.052*(1-.62*u)*(1+.10*np.sin(u*31)),14,False,'#ffffff','wood',1.);wood(0,.007,90,'#6b4b33')
for u0,d,L in ((.42,(.5,.6,.25),.55),(.62,(-.5,.75,-.3),.5),(.80,(.6,.5,.35),.42),(.93,(.1,.8,.5),.3)):
    q=np.linspace(0,1,14);d=np.array(d);path=B(u0)+d*L*q[:,None]+np.c_[.05*np.sin(q*4),.05*q**2,.04*np.sin(q*3)];tube(path,.020*(1-.7*q),8,False,'#ffffff','wood',1.);wood(0,.003,95,'#6b4b33')
    for j in range(9): leafblade(path[4+j],rng.uniform(0,360),rng.uniform(.10,.16),rng.uniform(.05,.075),rng.uniform(.3,1.2),['#7f9a3f','#9aa845','#c08a3a','#5f7d38'][j%4],tilt=rng.uniform(.3,1.3),k=6)
# flowers brought from the meadow and stuck into the rim
def stem(p,h,lean,yaw):
    d=rot(lean,yaw,0)@[0,1,0];q=np.linspace(0,1,9);pp=np.array(p)+d*h*q[:,None]+rot(0,yaw,0)@np.array([0,0,1.])*(q**2*h*.12)[:,None];tube(pp,.0085,6,False,'#6d8a44','leaf');return pp[-1]
RIM=lambda a,o=0:surf(np.array([.42]),np.array([math.radians(a)]),o)[0]
for a,kind,h,ln in ((28,'p',.42,24),(38,'d',.36,30),(20,'d',.30,18),(46,'l',.46,12),(33,'l',.52,8),(14,'l',.44,16),(41,'p',.28,34),(24,'d',.46,10),(150,'d',.34,20),(158,'l',.5,10),(166,'p',.40,18),(172,'d',.30,26),(180,'l',.42,14)):
    p=RIM(a,-.06);yaw=90-a+rng.uniform(-30,30)
    if kind=='l': lavender(p,h,ln*.7,yaw,a);continue
    e=stem(p,h,ln*.6,yaw)
    (poppy if kind=='p' else daisy)(e,1.25 if kind=='p' else 1.15,ln+28,yaw*.4+rng.uniform(-12,12),a)
    for j in range(3): leafblade(p+[0,.04*j,0],yaw+j*120,.20,.03,.9,'#6d8a44',tilt=.3)
# bedding: the pillow keeps its own uv (face -1..1) for the embroidery
i0=len(M.get('cloth',[]));pillow((-.05,.17,.09),(.52,.19,.42),rot(40,-30,3),'#f3ead9',3)
for q in M.pop('cloth'): M.setdefault('pillow',[]).append(q)
for q in M['pillow'][:2]: q['uv']=np.stack(np.meshgrid(np.linspace(-1,1,55),np.linspace(-1,1,55),indexing='ij'),-1).reshape(-1,2)*[1,1]
M['pillow'][1]['uv']=M['pillow'][1]['uv']*0+3; M['pillow'][2]['uv']=M['pillow'][2]['uv']*0+3; M['pillow'][2]['c']=M['pillow'][2]['c']*0+lin('#c23a34')
# ---------------- the valley far below ---------------------------------------
G0=-13.5
def riv(z): z=np.asarray(z,float);return -5+8*np.sin((z+22)*.052)+3.5*np.sin(z*.13+1)-(z+20)*.10
def ground(x,z):
    P=np.c_[x,x*0,z];d=np.abs(x-riv(z));far=np.clip((-z-24)/90,0,1);h=G0+.9*fbm(P*.07,3,2)+far**1.4*(5.5+6*fbm(P*.030+3,3,8))+np.clip((np.abs(x)-10-(-z)*.42)/26,0,1)**1.3*4.5
    w=2.0+np.clip(-z*.012,0,1.6);k=np.clip((d-w)/6,0,1);k=k*k*(3-2*k);return (G0-.75)*(1-k)+h*k
nz,nx=150,190;u,w_=np.meshgrid(np.linspace(0,1,nz+1)**1.9,np.linspace(-1,1,nx+1),indexing='ij');z=(9-(150)*u).ravel();x=(w_*(17+np.abs(9-(150)*u)*1.05)).ravel();y=ground(x,z);v=np.c_[x,y,z];f=gridf(nz,nx);n=vn(v,f)
if n[:,1].sum()<0:f=f[:,::-1]
d=np.abs(x-riv(z));patch=fbm(np.c_[x*.09,x*0,z*.09],2,21);c=lin('#5f9440')*(1-np.clip(patch*2,0,1))[:,None]+lin('#d8a63e')*np.clip(patch*2,0,1)[:,None];c=c*(.8+.35*fbm(np.c_[x*.9,x*0,z*.9],3,7))[:,None];bk=np.clip(1-(d-2.3)/1.4,0,1)[:,None];c=c*(1-bk*.55)+lin('#8a7a4a')*bk*.4
put('land',v,f,v[:,[0,2]],c.clip(0,1))
zz=np.linspace(9,-128,140);a_,b_=np.meshgrid(zz,np.linspace(-1,1,9),indexing='ij');v=np.c_[(riv(a_.ravel())+b_.ravel()*(3.4+np.clip(-a_.ravel()*.012,0,1.6))),a_.ravel()*0+G0-.22,a_.ravel()];f=gridf(139,8);n=vn(v,f)
if n[:,1].sum()<0:f=f[:,::-1]
put('river',v,f,np.c_[b_.ravel(),a_.ravel()],lin('#6f8fb0'))
def cottage(x,z,s,yaw,seed):
    R=rot(0,yaw,0);y=ground(np.array([x]),np.array([z]))[0]-.05;o=np.array([x,y,z]);w,h,dp=1.0*s,.62*s,.75*s
    def quad(ps,mat,col,x_=None):
        ps=np.array(ps,float);put(mat,ps@R.T+o,np.array([[0,1,2],[0,2,3],[2,1,0],[3,2,0]])[:2],np.zeros((4,2)),lin(col),x=x_)
    X,Z=w,dp;c=[(-X,0,Z),(X,0,Z),(X,0,-Z),(-X,0,-Z)]
    for i in range(4):
        p,q=c[i],c[(i+1)%4];quad([p,q,(q[0],h*1.35,q[2]),(p[0],h*1.35,p[2])],'house','#efe2c8')
    for sg in(1,-1): quad([(sg*X,h*1.35,Z)[:3],(sg*X,h*1.35,-Z),(sg*X,h*2.5,0),(sg*X,h*2.5,0)][::sg],'house','#d9c4a0')
    k=18;A_,U_=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');A_=A_.ravel();U_=U_.ravel();vy=h*2.62-np.abs(A_)**1.15*h*1.55+.05*s*np.cos(U_*3)*0;vv=np.c_[U_*(X*1.18),vy+.05*s*fbm(np.c_[A_*3,U_*3,A_*0+seed],2,seed),A_*Z*1.35];ff=gridf(k,k);nn=vn(vv,ff)
    if nn[:,1].sum()<0:ff=ff[:,::-1]
    put('house',vv@R.T+o,ff,np.c_[A_,U_],lin(['#a8874f','#8f7347','#b8955a'][seed%3])*(.75+.3*np.abs(np.sin(U_*20)))[:,None])
    for sx in(-.5,.42): quad([(sx*X-.17*s,h*.45,Z*1.02),(sx*X+.17*s,h*.45,Z*1.02),(sx*X+.17*s,h*1.0,Z*1.02),(sx*X-.17*s,h*1.0,Z*1.02)],'window','#ffb04a')
    quad([(X*1.02,h*.45,.16*s),(X*1.02,h*.45,-.16*s),(X*1.02,h*1.0,-.16*s),(X*1.02,h*1.0,.16*s)],'window','#ffb04a')
    ch=np.linspace(0,1,4)[:,None];tube(np.array([[.45*X,h*1.9,-.1*Z]])+ch*[0,h*1.1,0],.10*s,8,False,'#a88a72','house');q=M['house'][-1];q['v']=q['v']@R.T+o;q['n']=q['n']@R.T
CT=[(-11,-24,1.05,28,1),(-16.5,-29,1.15,50,2),(-8.5,-35,1.1,-8,3),(-18,-41,1.2,20,4),(15,-29,1.15,-35,5),(21,-36,1.2,-20,6),(-22,-26,1.2,60,7),(14.5,-44,1.2,-10,8)]
for q in CT: cottage(*q)
# tree places for the instanced trees
TR=[]
for i in range(9000):
    zt=6-130*rng.random()**1.3;xt=rng.uniform(-1,1)*(15+abs(zt)*.95)
    if abs(xt-riv(zt))<4.6+max(0,-zt)*.02 or any((xt-q[0])**2+(zt-q[1])**2<4.5 for q in CT) or (abs(xt)<3.4 and zt>-6):continue
    if fbm(np.array([[xt*.06,0,zt*.06]]),2,33)[0]<.02+(.12 if zt>-30 else -.12):continue
    TR.append([xt,float(ground(np.array([xt]),np.array([zt]))[0])-.1,zt,rng.uniform(.75,1.35)*(.82+.008*-zt),rng.uniform(0,6.28),rng.random()])
    if len(TR)>=620:break
json.dump(dict(trees=[[round(float(a),3) for a in t] for t in TR]),open('../out/nest.json','w'));print(len(TR),'trees')
export('../out/nest.pkl',_lantern=np.array([1.34,1.62,.18]),_kind='nest')
