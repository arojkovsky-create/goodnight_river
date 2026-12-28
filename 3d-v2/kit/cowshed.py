"""The cow's home: an open shed with a straw roof, a manger, climbing roses and a rail fence."""
from farmlib import *
rng=np.random.default_rng(11);X=1.85;ZB,ZF=-1.75,1.0;V=rot(0,0,90)   # V: board standing upright, facing +Z after turn
UPF=np.stack([[0,1,0],[0,0,1],[1,0,0]],1).astype(float)  # length up, thickness to +Z, width along X
UPS=np.stack([[0,1,0],[1,0,0],[0,0,-1]],1).astype(float) # length up, thickness to X, width along Z
def gh(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z];o=np.clip(np.maximum(np.abs(x)-2.3,-z-2.2),0,None)
    return .05*fbm(P*.9,3,41)*(1+o*.6)+.012*fbm(P*4,3,42)+.10*np.clip(o,0,1.5)+.05*np.clip(-z-3,0,None)
def hayh(x,z):
    P=np.c_[x,x*0,z];d=np.sqrt(((x-.05)/2.05)**2+((z+.05)/1.95)**2);k=np.clip(1.04-d+.10*fbm(P*1.6,3,71),0,1)
    inn=np.clip((1.80-np.abs(x))*9,0,1);inn=np.where(z>ZF,1,inn);return (k**.55)*(.13+.075*fbm(P*2.1,3,72)+.05*fbm(P*6,2,73))*inn,k*inn
# ground
nx,nz=210,190;a,b=grid2(nx,nz);x=(a-.5)*15;z=-8+b**.8*13.2;v=np.c_[x,gh(x,z),z];P=v*1.
out=np.maximum(np.abs(x)-1.95,-(z+1.9));path=np.clip(1-np.abs(x-.2-.12*np.clip(z-2,0,9))/ (1.75+.35*fbm(P*1.2,3,5)),0,1)*(z>.8);nz_=fbm(P*1.7,3,51)
gr=np.clip((np.maximum(out,-(1.9-np.abs(x)) if False else out)*2.2+nz_*.9+.05),0,1)*np.clip(1.25-path*4,0,1)
gr=np.where((np.abs(x)<1.9)&(z>-1.8)&(z<1.5),0,gr);gr=np.maximum(gr,np.clip((z-3.2)*1.2+nz_*1.6-path*2,0,1)*.8)
put('soil',v,gridf(nx,nz,flip=True),np.c_[x/2.6,z/2.6],lin('#b98a5e')*(1-.55*gr[:,None])*(.85+.25*fbm(P*1.7,3,61)[:,None])*(1+.35*np.array([-.3,.15,-.2])*gr[:,None]),fur=gr)
# straw bed; the loose straws at its rim reach out over the path
a,b=grid2(120,110);x=-2.7+a*5.4;z=-1.72+b*4.6;h,k=hayh(x,z);v=np.c_[x,gh(x,z)+h-.012,z];loose=np.clip(.55-np.hypot((x-.1)/2.5,(z-1.3)/1.5)*.5+.30*fbm(v*1.8,2,6),0,1)*.14*((np.abs(x)<1.8)|(z>1.05))
put('hay',v,gridf(120,110,flip=True),np.c_[x,z],lin('#c98f35')*(.62+.5*np.clip(k*2,0,1)[:,None]*(.8+.5*fbm(v*5,2,9)[:,None])),fur=np.maximum(np.clip(k*2.6,0,1),loose))
# back and side walls
def wall(p0,p1,R,seed,y1,gap=.012,w0=.20):
    p0=np.array(p0,float);p1=np.array(p1,float);L=np.linalg.norm(p1-p0);n=round(L/w0);ws=rng.uniform(.82,1.18,n);ws*=L/ws.sum();o=0
    for i,w in enumerate(ws):
        c=p0+(p1-p0)*((o+w/2)/L);o+=w;y=y1(c) if callable(y1) else y1;plank(c+np.array([0,y/2-.02,0]),R,y+.06,w-gap,.045,seed+i,c=.95,segs=(30,12))
wall((-X,0,ZB),(X,0,ZB),UPF,100,2.72);
sy=lambda c:2.62
wall((-X,0,ZB),(-X,0,ZF),UPS,140,sy);wall((X,0,ZB),(X,0,ZF),UPS,170,sy)
for y in(.95,2.05): beam((-X+.05,y,ZB+.05),(X-.05,y,ZB+.05),.11,.06,200+int(y*9),c=.8)
for s in(-1,1):
    beam((s*(X-.05),1.02,ZB+.1),(s*(X-.05),1.02,ZF-.05),.12,.06,210+s,c=.8)
    beam((s*X,-.05,ZF),(s*X,2.62,ZF),.21,.20,220+s,c=.92);beam((s*(X-.08),-.05,ZB+.08),(s*(X-.08),2.7,ZB+.08),.14,.14,224+s,c=.8)
    beam((s*(X-.02),1.72,ZF),(s*(X-.80),2.50,ZF),.13,.12,230+s,c=.95)
    beam((s*X,2.60,ZB),(s*X,2.60,ZF+.32),.17,.16,234+s,c=.85)
beam((-X-.30,2.57,ZF),(X+.30,2.57,ZF),.20,.19,240,c=.98,segs=(60,20))
# roof: boards and rafters below, straw above
RY,RZ=3.76,-.42;EY,EZ=2.58,1.46
for x in np.linspace(-1.35,1.35,5): beam((x,2.56,ZF+.30),(x,RY-.18,RZ),.13,.11,int(250+x*9),c=.72);beam((x,2.62,ZB-.05),(x,RY-.18,RZ),.13,.11,int(270+x*9),c=.72)
for i in range(9):
    t=(i+.5)/9;y=2.66+(RY-2.70)*t;beam((-X-.25,y,ZF+.26+(RZ-ZF-.26)*t),(X+.25,y,ZF+.26+(RZ-ZF-.26)*t),.19,.03,300+i,c=.6,segs=(40,10));beam((-X-.25,y,ZB-.1+(RZ-ZB+.1)*t),(X+.25,y,ZB-.1+(RZ-ZB+.1)*t),.16,.03,320+i,c=.6,segs=(40,10))
nu,nv=150,60;a,b=grid2(nu,nv);xx=(a-.5)*2*(X+.52)*(1+.03*(1-b));s=b  # s: 0 ridge .. 1 lip .. underside
def roofp(xx,s):
    t=np.clip(s/.80,0,1);y=RY+.20+(EY+.06-RY-.10)*t-.10*np.sin(t*math.pi)*.8;z=RZ+(EZ+.10-RZ)*t;u=np.clip((s-.80)/.20,0,1);ang=u*math.pi*.92
    y=y-.13*(1-np.cos(ang))*1.0;z=z+.10*np.sin(ang)-.22*u*u;return y,z
y,z=roofp(xx,s);P=np.c_[xx,y,z];lay=np.abs(((s/.80*4.2+.10*fbm(np.c_[xx*1.2,s*0,s*0],2,3))%1));bump=.075*lay**2*(s<.8)+.05*fbm(np.c_[xx*1.1,s*2,s*0],3,81)+.025*fbm(np.c_[xx*7,s*3,s*0],2,82)
v=P.copy();f=gridf(nu,nv);n=vn(v,f)
if n[:,1].sum()<0:f=f[:,::-1];n=-n
v+=n*bump[:,None];n=vn(v,f);fr=np.clip(1.15-np.abs(s-.80)/.1,0,1)
put('thatch',v,f,np.c_[xx,s],lin('#a8763a')*(.55+.5*lay[:,None])*(.9+.35*fbm(P*np.array([5,1,1]),2,4)[:,None]),fur=np.clip(.55+.45*fr-(s>.90)*1.2,0,1),n=n)
for s_ in(-1,1): tube([(s_*(X+.50),RY+.22+(EY+.02-RY-.15)*t-.07*math.sin(t*3.14),RZ+(EZ+.05-RZ)*t) for t in np.linspace(0,1,24)],.075,12,False,'#8a5f2c','thatch')
# manger
MC=np.array([-1.02,0,.42]);MR=rot(0,24,0);mp=lambda p:np.array(p,float)@MR.T+MC+[0,float(gh(MC[0],MC[2])[0])+.06,0]
def mb(a,b,W,H,seed,**k):beam(mp(a),mp(b),W,H,seed,**k)
for sz in(-1,1):
    for j,(y,zz) in enumerate(((.42,.155),(.545,.205),(.665,.250))):
        x_=MR@np.array([1,0,0.]);n_=MR@np.array([0,-.36,sz*.93]);n_/=np.linalg.norm(n_);plank(mp((0,y,sz*zz)),np.stack([x_,n_,np.cross(x_,n_)],1),1.22,.135,.032,400+j+sz*9,c=1.05,segs=(34,14))
plank(mp((0,.36,0)),MR,1.15,.27,.035,420,c=.8)
for sx in(-1,1):
    for j,(y,w) in enumerate(((.42,.30),(.545,.40),(.655,.48))): plank(mp((sx*.585,y,0)),MR@rot(0,90,0)@np.stack([[1,0,0],[0,0,-1],[0,1,0]],1),w,.125,.032,430+j+sx*5,c=.95,segs=(14,12))
    for sz in(-1,1): mb((sx*.44,-.10,sz*.30),(sx*.44,.60,-sz*.11 if False else sz*.16),.085,.07,440+sx*2+sz,c=.85)
a,b=grid2(40,18);x=(a-.5)*1.16;z=(b-.5)*.44;dm=np.clip(1-(np.abs(z)/.22)**2.5,0,1)*np.clip(1-(np.abs(x)/.58)**6,0,1);y=.60+.17*dm*(1+.5*fbm(np.c_[x*4,x*0,z*4],3,7));v=np.array([mp((i,j,k)) for i,j,k in zip(x,y,z)])
put('hay',v,gridf(40,18,flip=True),np.c_[x,z],lin('#d9a03c')*(.6+.5*dm[:,None]),fur=np.ones(len(v)))
# rail fence with crooked rails
def rail(p,q,r,seed):
    p=np.array(p,float);q=np.array(q,float);t=np.linspace(0,1,34);path=p+(q-p)*t[:,None];path[:,1]+=.035*np.sin(t*4+seed)+.02*np.sin(t*9+seed*2);path[:,2]+=.03*np.sin(t*5+seed)
    tube(path,r*(1+.12*np.sin(t*13+seed)-.25*np.abs(t-.5)),14,False,np.array([.95,.82,.70])*rng.uniform(.8,1.),'wood',.5);U_=M['wood'][-1];d=fbm(np.c_[U_['uv'][:,1]*12,U_['uv'][:,0]*4,U_['uv'][:,0]*0+seed],3,seed,ridge=True);U_['v']=U_['v']+U_['n']*(d*r*.16)[:,None];U_['c']*=(.75+.35*d)[:,None];U_['uv']=np.c_[.05+(U_['uv'][:,0]*.55)%.9,.05+U_['uv'][:,1]*.25]
def post(x,z,h,seed,r=.085):
    y=float(gh(x,z)[0]);rail((x,y-.1,z),(x+rng.uniform(-.05,.05),y+h,z+rng.uniform(-.04,.04)),r,seed);U_=M['wood'][-1];top=np.array([x,y+h,z]);v,f,n,uv=sphere(U_['v'][33::34].mean(0)-[0,.012,0],(r*.9,.035,r*.9),18,10);put('wood',v,f,np.c_[.2+v[:,0]*.4,.17+v[:,2]*.4],np.array([1,.86,.72])*1.1,n=n)
for s in(-1,1):
    ps=[(s*2.28,1.25),(s*3.15,1.75),(s*4.15,2.15),(s*5.3,2.3)]
    for i,(x,z) in enumerate(ps): post(x,z,[1.12,1.05,1.12,1.0][i],500+i+s*9)
    for i in range(3):
        for y in(.42,.86): p,q=ps[i],ps[i+1];rail((p[0],float(gh(*p)[0])+y,p[1]+.05),(q[0],float(gh(*q)[0])+y+rng.uniform(-.06,.06),q[1]+.05),.052,520+i*2+int(y*10)+s*20)
# climbing roses on both posts
RC=[('#c9405a','#f29aa0'),('#d8607a','#f9c3c0'),('#e08a86','#ffe0d0')];LCc=['#4f7d35','#3f6b34','#6d9440','#35603a']
for s in(-1,1):
    for j in range(5):
        a0=rng.uniform(0,6);t=np.linspace(0,1,60);hh=rng.uniform(1.7,2.45);x=s*(X+.20+.13*np.sin(t*9+a0)*(.4+t)+rng.uniform(0,.38)*np.sin(t*2.6));z=ZF+.10+.12*np.cos(t*8+a0)+rng.uniform(0,.16);p=np.c_[x,t*hh-.05,z];stem(p,.013*(1.15-t*.7),'#5a4a28')
        for i in range(4,60):
            for q_ in range(1):
                if rng.random()<.92:
                    d=np.array([s*rng.uniform(-.5,1.2),rng.uniform(-.2,.8),rng.uniform(.0,1.2)]);d/=np.linalg.norm(d);yaw=math.degrees(math.atan2(d[0],d[2]));L_=rng.uniform(.05,.16);c=p[i]+d*L_;stem(np.linspace(p[i],c,4),.004,'#5d7d34',4)
                    for w in(-46,0,46): leafy(c,rot(-math.degrees(math.asin(d[1]))*.6+rng.uniform(-20,25),yaw+w+rng.uniform(-14,14),rng.uniform(-35,35)),rng.uniform(.075,.12),LCc[rng.integers(4)],i)
        for i in rng.choice(np.arange(16,60),4,replace=False):
            d=np.array([s*rng.uniform(-.2,.7),rng.uniform(.0,.6),1.]);co=RC[rng.integers(3)];rose(p[i]+d/np.linalg.norm(d)*rng.uniform(.09,.16),d,rng.uniform(.085,.125),*co,int(rng.integers(999)))
# bushes and far trees
def bush(c,r,seed,dens=1.,tint='#4b6b34'): rockblob(c,r,seed,amp=.35,sub=26,freq=1.9,mat='bush',tint=tint);M['bush'][-1]['fur'][:]=dens
for i,(x,z,r) in enumerate([(-3.0,-.9,.55),(-4.0,-1.9,.65),(3.05,-.8,.55),(4.0,-1.8,.7),(-5.4,-1.2,.7),(5.5,-.9,.7)]): bush((x,float(gh(x,z)[0])+r*.35,z),(r*1.15,r*.8,r),600+i)
for i in range(16):
    a=-1.15+2.3*i/15+rng.uniform(-.05,.05);R_=rng.uniform(12,15);x,z=R_*math.sin(a)*1.1,5-R_*math.cos(a)*1.05;r=rng.uniform(.7,1.15);bush((x,.0+r*.6,z),(r,r*rng.uniform(.9,1.35),r),640+i,.55,'#2f4a38')
for i in range(3):
    a,b=grid2(90,10);x=(a-.5)*46;zz=-9-i*4;y=(-.4+b*(.9+i*.45+.7*fbm(np.c_[x*.16+i*7,x*0,x*0],3,90+i)));put('bush',np.c_[x,y,zz-b*1.2],gridf(90,10),None,lin(['#2c4a3a','#243f42','#20364a'][i]),fur=np.zeros(len(x))+.02)
# pebbles
for i in range(34):
    x,z=rng.uniform(-3,3),rng.uniform(1.9,4.6);s=rng.uniform(.015,.045);rockblob((x,float(gh(x,z)[0])+s*.3,z),(s*1.3,s*.7,s),700+i,sub=8,amp=.15,ry=rng.uniform(0,180),mat='stone',tint='#b8a294')
if __name__=='__main__': save('../out/cowshed.pkl',lamp=(-1.28,1.86,.72),moon=(-.62,.50,-.45))
