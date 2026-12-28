"""The pig's home: a plank hut with a half-open gate, gingham curtains, an apple crate, a mud puddle and flowers."""
from farmlib import *
rng=np.random.default_rng(23);X0,X1=-2.45,.62;ZB,ZF=-1.55,.55
UPF=np.stack([[0,1,0],[0,0,1],[1,0,0]],1).astype(float);UPS=np.stack([[0,1,0],[1,0,0],[0,0,-1]],1).astype(float)
PC,PR=np.array([.10,2.10]),np.array([1.60,.50])   # puddle
def pud(x,z):
    a=np.arctan2((z-PC[1])/PR[1],(x-PC[0])/PR[0]);d=np.hypot((x-PC[0])/PR[0],(z-PC[1])/PR[1]);return d/(1+.13*np.sin(a*3+.6)+.08*np.sin(a*5+2))
def gh(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z];o=np.clip(np.maximum(np.maximum(-2.9-x,x-3.2),-z-2.2),0,None);d=pud(x,z)
    return .05*fbm(P*.9,3,41)*(1+o*.6)*np.clip((d-.8)*1.5,0,1)+.010*fbm(P*4,3,42)+.10*np.clip(o,0,1.5)+.05*np.clip(-z-3,0,None)-.075*np.clip((1.06-d)*3.2,0,1)+.035*np.exp(-((d-1.17)/.10)**2)
def hayh(x,z):
    ins=np.clip(np.minimum(np.minimum(x-X0,X1-x),z-ZB)*7,0,1);P=np.c_[x,x*0,z];f=np.clip((ZF+.02-z)*8,0,1)
    k=ins*np.maximum(f,.45*np.clip(1-np.hypot((x+1.75)/.75,(z-.75)/.65)+.25*fbm(P*2,2,5),0,1)*(z>ZF-.05)*1.3);return k*(.20+.07*fbm(P*2.1,3,72)+.05*fbm(P*6,2,73)+.10*np.exp(-((x+.2)/.45)**2-((z+.9)/.5)**2)),k
nx,nz=230,210;a,b=grid2(nx,nz);x=(a-.5)*15;z=-8+b**.8*13.2;v=np.c_[x,gh(x,z),z];P=v*1.;nz_=fbm(P*1.7,3,51);d=pud(x,z)
yard=np.clip(1.15-np.hypot((x-.2)/3.0,(z-1.9)/1.55)+.30*nz_,0,1);gr=np.clip(1.1-yard*2.6+nz_*.5,0,1)
gr=np.where((x>X0-.05)&(x<X1+.05)&(z>ZB-.05)&(z<ZF+.35),0,gr);gr*=np.clip((d-1.25)*4,0,1);wet=np.clip(1.45-d,0,1)[:,None]
put('soil',v,gridf(nx,nz,flip=True),np.c_[x/2.6,z/2.6],lin('#b98a5e')*(1-.55*gr[:,None])*(.85+.25*fbm(P*1.7,3,61)[:,None])*(1-.62*np.clip(wet*1.6,0,1))*(1+.35*np.array([-.3,.15,-.2])*gr[:,None]),fur=gr)
a,b=grid2(110,90);x=X0+.02+a*(X1-X0-.04);z=ZB+.02+b*3.0;h,k=hayh(x,z);v=np.c_[x,gh(x,z)+h-.012,z];loose=np.clip(.5-np.hypot((x+1.5)/1.3,(z-1.1)/.8)*.5+.3*fbm(v*1.8,2,6),0,1)*.13*(z>.75)
put('hay',v,gridf(110,90,flip=True),np.c_[x,z],lin('#c98f35')*(.62+.5*np.clip(k*2,0,1)[:,None]*(.8+.5*fbm(v*5,2,9)[:,None])),fur=np.maximum(np.clip(k*2.6,0,1),loose))
# window opening in the back wall
WX0,WX1,WY0,WY1=-1.95,-1.02,1.18,2.02
def board(cx,y0,y1,zc,w,R,seed,c=.95):
    if y1-y0>.04: plank((cx if R is UPF else zc,(y0+y1)/2,zc if R is UPF else cx),R,y1-y0,w,.045,seed,c=c,segs=(max(10,int((y1-y0)*12)),12))
def split(L0,L1,w0): n=round((L1-L0)/w0);ws=rng.uniform(.82,1.18,n);ws*=(L1-L0)/ws.sum();e=np.r_[L0,L0+np.cumsum(ws)];return list(zip(e[:-1],e[1:]))
i=100
for A_,B_ in ((X0,WX0),(WX0,WX1),(WX1,X1)):
    for p,q in split(A_,B_,.21):
        i+=2;c=(p+q)/2
        if A_==WX0: board(c,-.05,WY0,ZB,q-p-.012,UPF,i);board(c,WY1,2.72,ZB,q-p-.012,UPF,i+1)
        else: board(c,-.05,2.72,ZB,q-p-.012,UPF,i)
for s,x in((0,X0),(1,X1)):
    for p,q in split(ZB,ZF,.21): i+=1;board((p+q)/2,-.05,2.62,x,q-p-.012,UPS,i)
fz=ZB+.045
for y in(WY0,WY1): beam((WX0-.09,y,fz),(WX1+.09,y,fz),.09,.06,300+int(y*9),c=1.15)
for x in(WX0,WX1): beam((x,WY0,fz),(x,WY1,fz),.08,.055,310+int(-x*9),c=1.15)
beam((WX0-.10,WY0-.055,fz+.05),(WX1+.10,WY0-.055,fz+.05),.05,.16,318,c=1.2)
for x in(X0,X1):
    s=1 if x<0 else -1;beam((x,-.05,ZF),(x,2.60,ZF),.19,.18,330+s,c=.95);beam((x+s*.03,1.86,ZF),(x+s*.68,2.46,ZF),.12,.11,334+s,c=.95);beam((x,2.58,ZB),(x,2.58,ZF+.30),.15,.14,338+s,c=.85);beam((x+s*.06,-.05,ZB+.06),(x+s*.06,2.7,ZB+.06),.12,.12,340+s,c=.8)
beam((X0-.28,2.53,ZF),(X1+.28,2.53,ZF),.18,.18,345,c=1.,segs=(50,18))
# plank roof with lapped, slightly crooked boards
RY,RZ=3.62,-.45;W=X1-X0+.80;n=13
for i in range(n):
    x=X0-.40+W*(i+.5)/n;lift=.030*(i%2);a=np.array([x,2.50+lift,ZF+.62+rng.uniform(-.05,.05)]);b=np.array([x+rng.uniform(-.015,.015),RY+lift,RZ]);X_=(b-a)/np.linalg.norm(b-a);Z_=np.array([1.,0,0]);Y_=np.cross(Z_,X_);R=np.stack([X_,Y_,Z_],1);plank((a+b)/2,R,np.linalg.norm(b-a),W/n*1.10,.045,400+i,c=.92,segs=(30,14),tone=(.92,.95,1.0))
    b2=np.array([x,2.62,ZB-.25]);X_=(b2-b)/np.linalg.norm(b2-b);Y_=np.cross(Z_,X_);plank((b+b2)/2,np.stack([X_,Y_,Z_],1),np.linalg.norm(b2-b),W/n*1.1,.045,420+i,c=.7,segs=(10,10))
for x in np.linspace(X0+.5,X1-.5,4): beam((x,2.42,ZF+.40),(x,RY-.12,RZ),.11,.10,int(450+x*9),c=.75);beam((x,2.60,ZB-.1),(x,RY-.12,RZ),.11,.10,int(470+x*9),c=.75)
beam((X0-.42,RY+.03,RZ),(X1+.42,RY+.03,RZ),.16,.10,490,c=.95,segs=(50,14))
# low front: gate post, boards, and the gate swung open to the left
FT=.60;GX=-1.38
for k_,(p,q) in enumerate(split(GX+.10,X1-.10,.235)): board((p+q)/2,.0,FT+rng.uniform(-.02,.03),ZF+.03,q-p-.014,UPF,500+k_,1.02)
for y in(.17,.47): beam((GX,y,ZF-.025),(X1,y,ZF-.025),.09,.05,515+int(y*9),c=.85)
beam((GX,-.05,ZF+.02),(GX,.86,ZF+.02),.15,.15,520,c=1.05)
v,f,n_,uv=sphere((GX,.86,ZF+.02),(.080,.045,.080),20,12);put('wood',v,f,np.c_[.3+v[:,0]*.4,.17+v[:,2]*.4],np.array([1,.9,.78])*1.15,n=n_)
ga=math.radians(118);gd=np.array([math.cos(ga),0,math.sin(ga)]);gn=np.array([-gd[2],0,gd[0]]);G0=np.array([X0+.14,0,ZF+.08]);GR=np.stack([[0,1,0],gn,np.cross([0,1,0],gn)],1)
for k_ in range(4): c=G0+gd*(.12+.235*k_);plank(c+[0,.335,0],GR,.56+rng.uniform(-.02,.03),.222,.042,530+k_,c=1.05,segs=(14,12))
for y in(.18,.48): beam(G0+gd*.0+gn*(-.04)+[0,y,0],G0+gd*.92+gn*(-.04)+[0,y,0],.085,.045,540+int(y*9),c=.9)
beam(G0+gn*(-.04)+[0,.18,0],G0+gd*.92+gn*(-.04)+[0,.48,0],.075,.04,546,c=.85)
# curtains: r = how firmly held (1 at the rod), g = fold shading
rodY=WY1+.13;tube(np.linspace((WX0-.22,rodY,fz+.13),(WX1+.22,rodY,fz+.13),20),.016,12,False,np.array([1,.8,.6]),'wood',.4)
for s in(-1,1): v,f,n_,uv=sphere(((WX0 if s<0 else WX1)+s*.23,rodY,fz+.13),.030,16,10);put('wood',v,f,np.c_[.3+v[:,0]*.4,.17+v[:,2]*.4],np.array([1,.8,.6]),n=n_)
def curtain(xa,xb,pull,seed):
    nu,nv=70,30;a,b=grid2(nu,nv);w=xb-xa;x=xa+a*w+pull*b**1.6*(1-np.abs(a-.5)*.3)+ (a-.5)*w*-.18*np.sin(b*math.pi*.9);fold=np.sin(a*math.pi*2*4.5+seed+.5*b);y=rodY+.03-b*(1.02+.02*np.sin(a*9));z=fz+.13+.034*fold*(.5+.6*b)
    v=np.c_[x,y,z];put('cloth',v,gridf(nu,nv,flip=True),np.c_[a*w*1.45*9,b*9.2],np.c_[1-b,.72+.28*fold,a*0])
curtain(WX0-.16,WX0+.30,-.02,0);curtain(WX1-.34,WX1+.16,.10,2)
# apple crate
CC=np.array([-.02,float(gh(-.02,1.0)[0]),1.0]);CR=rot(0,-5,0);cp=lambda p:np.array(p,float)@CR.T+CC
for sz in(-1,1):
    for j in range(2): x_=CR@np.array([1,0,0.]);n1=CR@np.array([0,-.22,sz*.97]);n1/=np.linalg.norm(n1);plank(cp((0,.095+j*.135,sz*(.215+j*.030))),np.stack([x_,n1,np.cross(x_,n1)],1),1.16,.13,.028,600+j+sz*4,c=1.0,segs=(30,12))
for sx in(-1,1):
    for j in range(2): n1=CR@np.array([sx*.98,-.2,0]);n1/=np.linalg.norm(n1);x_=CR@np.array([0,0,1.]);plank(cp((sx*(.545+j*.028),.095+j*.135,0)),np.stack([x_,n1,np.cross(x_,n1)],1),.44+j*.06,.13,.028,610+j+sx*4,c=.95,segs=(12,12))
plank(cp((0,.035,0)),CR,1.08,.40,.03,620,c=.7)
def rail(p,q,r,seed):
    p=np.array(p,float);q=np.array(q,float);t=np.linspace(0,1,34);path=p+(q-p)*t[:,None];path[:,1]+=.035*np.sin(t*4+seed)+.02*np.sin(t*9+seed*2);path[:,2]+=.03*np.sin(t*5+seed)
    tube(path,r*(1+.12*np.sin(t*13+seed)-.25*np.abs(t-.5)),14,False,np.array([.95,.82,.70])*rng.uniform(.8,1.),'wood',.5);U_=M['wood'][-1];d=fbm(np.c_[U_['uv'][:,1]*12,U_['uv'][:,0]*4,U_['uv'][:,0]*0+seed],3,seed,ridge=True);U_['v']=U_['v']+U_['n']*(d*r*.16)[:,None];U_['c']*=(.75+.35*d)[:,None];U_['uv']=np.c_[.05+(U_['uv'][:,0]*.55)%.9,.05+U_['uv'][:,1]*.25]
def post(x,z,h,seed,r=.085):
    y=float(gh(x,z)[0]);rail((x,y-.1,z),(x+rng.uniform(-.05,.05),y+h,z+rng.uniform(-.04,.04)),r,seed);U_=M['wood'][-1];top=np.array([x,y+h,z]);v,f,n,uv=sphere(U_['v'][33::34].mean(0)-[0,.012,0],(r*.9,.035,r*.9),18,10);put('wood',v,f,np.c_[.2+v[:,0]*.4,.17+v[:,2]*.4],np.array([1,.86,.72])*1.1,n=n)
def bush(c,r,seed,dens=1.,tint='#4b6b34'): rockblob(c,r,seed,amp=.35,sub=26,freq=1.9,mat='bush',tint=tint);M['bush'][-1]['fur'][:]=dens

# picket fence
def picket(x,z,yaw,h,seed):
    y=float(gh(x,z)[0]);k=10;w=.155;pts=[(-w/2,-.08),(-w/2,h-.10),(-w*.30,h-.03),(0,h+.02),(w*.30,h-.03),(w/2,h-.10),(w/2,-.08)]
    u,vv=grid2(8,14);yy=-.08+vv*(h+.10);hw=np.where(yy<h-.10,w/2,w/2*np.clip((h+.02-yy)/.12,0,1)**.75);xx=(u-.5)*2*hw;e=1-np.abs((u-.5)*2)**6*.6
    R=rot(0,yaw,0);ub=rng.integers(0,3)/3;c=np.ones(3)*rng.uniform(.95,1.2)*np.array([1,.96,.9])
    for s in(-1,1):
        P=np.c_[xx,yy,s*.018*e]@R.T+[x,y,z];put('wood',P,gridf(8,14,flip=s>0),np.c_[.05+vv*.6,ub+.05+u*.23],c*(.75+.3*e)[:,None])
def pfence(p,q,seed):
    p=np.array(p,float);q=np.array(q,float);L=np.linalg.norm(q-p);n=max(2,round(L/.235));yaw=-math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    for i in range(n+1): c=p+(q-p)*i/n;picket(c[0],c[1],yaw+rng.uniform(-3,3),.80+rng.uniform(-.05,.05),seed+i)
    dn=np.array([math.sin(math.radians(yaw)),0,math.cos(math.radians(yaw))])*-.045
    for y in(.24,.58): beam(np.array([p[0],float(gh(*p)[0])+y,p[1]])+dn,np.array([q[0],float(gh(*q)[0])+y,q[1]])+dn,.075,.045,seed+int(y*50),c=.9)
pfence((X1+.22,.42),(2.05,.30),700);pfence((3.15,.42),(5.6,1.0),730);pfence((-5.4,1.3),(X0-.28,.62),760)
# flowers: tall ones by the hut, a bright bed at the right
GC=['#4f7d35','#3f6b34','#6d9440','#35603a']
FC=[('#d9603f','#f7a98a'),('#e08a3c','#ffd9a0'),('#c56fa8','#f3c6e2'),('#8a74c9','#d5cbf5'),('#d94f5c','#f8a8a4'),('#f0e6d8','#ffffff')]
def flower(x,z,h,s,kind,seed,lean=None):
    rg=np.random.default_rng(seed);y=float(gh(x,z)[0]);l=rg.uniform(-.16,.16,2) if lean is None else lean;t=np.linspace(0,1,10);p=np.c_[x+l[0]*h*t**2,y+h*t,z+l[1]*h*t**2];stem(p,.0075*(1.2-t*.5),GC[seed%4],5)
    for i in range(2,9):
        a=rg.uniform(0,360);leafy(p[i-1],rot(-35+rg.uniform(-15,15),a,0),s*rg.uniform(.7,1.25),GC[rg.integers(4)],i,w=.36)
    co=FC[seed%6]
    if kind==0: daisy(p[-1],(rg.uniform(-.5,.4),rg.uniform(.35,.9),1.),s,*co,seed,n_=int(rg.integers(6,9)))
    elif kind==1: rose(p[-1],(rg.uniform(-.4,.4),.8,.8),s*.75,*co,seed)
    else:
        for i in range(16):
            u=i/15;a=i*2.4;rr=s*.32*(1-u*.75);c=p[-1]+np.array([math.cos(a)*rr*.5,(u-.75)*h*.42,math.sin(a)*rr*.5]);petal(c,rot(-20,90-math.degrees(a),0),rr*1.5,cup=1.1,w=1.2,col=['#a8508f','#c76aa0','#7d5fb8'][seed%3],tip='#f3c1dc',seed=i,nu=4,nv=4)
for i in range(62):
    a=rng.uniform(0,2*math.pi);r=rng.uniform(0,1)**.6;x,z=2.85+1.15*r*math.cos(a),2.0+.95*r*math.sin(a);flower(x,z,rng.uniform(.28,.62)*(1.15-.25*(z-2.35)),rng.uniform(.13,.20),0 if i%5 else 1,800+i)
for i in range(13): x=rng.uniform(X1+.25,2.0);flower(x,rng.uniform(.48,.75),rng.uniform(.38,.95),rng.uniform(.11,.16),[0,2,0,1][i%4],860+i)
for i in range(11): x=rng.uniform(3.2,4.9);flower(x,rng.uniform(.1,.5),rng.uniform(.75,1.15),rng.uniform(.13,.18),[1,0,2][i%3],880+i)
for i in range(12): flower(rng.uniform(-4.4,-2.75),rng.uniform(1.2,2.4),rng.uniform(.25,.5),rng.uniform(.10,.15),0,900+i)
for i,(x,z,r) in enumerate([(-3.3,-.9,.62),(-4.2,-1.9,.8),(1.5,-1.0,.42),(4.6,-1.2,.7),(5.8,-.4,.9)]): bush((x,float(gh(x,z)[0])+r*.30,z),(r*1.15,r*.8,r),600+i)
for i in range(16):
    a=-1.15+2.3*i/15+rng.uniform(-.05,.05);R_=rng.uniform(12,15);x,z=R_*math.sin(a)*1.1,5-R_*math.cos(a)*1.05;r=rng.uniform(.6,1.0);bush((x,.0+r*.55,z),(r,r*rng.uniform(.9,1.35),r),640+i,.55,'#2f4a38')
for i in range(3):
    a,b=grid2(90,10);x=(a-.5)*46;zz=-9-i*4;y=(-.4+b*(.8+i*.42+.6*fbm(np.c_[x*.16+i*7+3,x*0,x*0],3,90+i)));put('bush',np.c_[x,y,zz-b*1.2],gridf(90,10),None,lin(['#2c4a3a','#243f42','#20364a'][i]),fur=np.zeros(len(x))+.02)
for i in range(46):
    x,z=rng.uniform(-3,2.4),rng.uniform(1.2,4.4);s=rng.uniform(.015,.055)
    if pud(x,z)[()]<1.1 if np.ndim(pud(x,z))==0 else pud(np.array([x]),np.array([z]))[0]<1.1: continue
    rockblob((x,float(gh(x,z)[0])+s*.3,z),(s*1.3,s*.7,s),950+i,sub=8,amp=.15,ry=rng.uniform(0,180),mat='stone',tint='#b8a294')
if __name__=='__main__': save('../out/pigpen.pkl',lamp=(.02,1.72,.18),moon=(.62,.50,-.45))
