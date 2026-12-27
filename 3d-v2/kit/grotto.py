"""The rainbow fish's grotto: skylight to the water surface, kelp curtains, coral armchair, treasure chest, tufted bed."""
from aqua_kit import *
import time;t0=time.time()
# ---------------- walls -----------------------------------------------------
NU,NV=360,120;a0,a1=math.radians(-40),math.radians(220);U,V_=np.meshgrid(np.linspace(0,1,NU+1),np.linspace(0,.905,NV+1),indexing='ij');ang=(a0+(a1-a0)*U).ravel();h=V_.ravel()
prof=np.cos(h**1.7*math.pi/2)**.62;y=3.12*np.sin(h*math.pi/2)**.95;d=np.stack([np.cos(ang),ang*0,-np.sin(ang)],-1);w_=fbm(np.c_[ang*1.3,h*2.2,h*0],3,3)*.55
fold=fbm(np.c_[(ang+w_*.35)*3.0,h*1.6,h*0+4],3,14,ridge=True);fine=fbm(np.c_[(ang+w_*.35)*9,h*4,h*0+8],3,24,ridge=True);big=fbm(np.c_[ang*1.1,h*1.5,h*0+2],2,33);sh=fbm(np.c_[ang*2,h*7,h*0+1],3,44)
r=1-.10*fold-.04*fine+.12*big*(1-h)-.05*sh;v=np.stack([d[:,0]*3.85,ang*0,d[:,2]*3.1],-1)*(r*prof)[:,None];v[:,1]=y-.12+.10*fold*h
XA=-.25;hw=.86;ah=2.05;q=np.maximum(np.abs(v[:,0]-XA)/hw,0)**2.4+np.maximum(v[:,1]/ah,0)**2.4+.10*fbm(v*2.5,2,8);inn=(v[:,2]<-1)&(q<1.6);push=np.where(inn,sm((1.18-q)/.42),0);v[:,2]-=push*1.25
f=gridf(NU,NV);f=f[~((push[f]>.93).all(1))];n=vn(v,f)
if (n*(np.array([0,1.2,0])-v)).sum()<0:f=f[:,::-1]
tint=np.clip(.62+.42*fold+.16*fine+.12*sh,.18,1.3)[:,None];mx=np.clip(.5+.8*fbm(v*.7,2,77),0,1)[:,None];col=(lin('#5b7fb8')*mx+lin('#8a76b4')*(1-mx))*tint;col+=lin('#58c0c8')*np.clip(fbm(v*1.6,3,60)-.25,0,1)[:,None]*.6
w1=fbm(v*.8,2,5);w2=fbm(v*.8+5,2,6);put('rock',v,f,np.c_[U.ravel()*5+w1*.45,h*1.8+w2*.35],col)
# ---------------- sand ------------------------------------------------------
def floor_h(x,z):
    x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P=np.c_[x,x*0,z];d=np.sqrt((x/3.7)**2+((z+.1)/3.0)**2);w=fbm(P*.9,3,41)
    rp=np.sin((z*1.0+x*.25+w*.9)*15)*.5+.5;return .07*w+.022*rp**1.6*np.clip(1.3-d,0,1)*(.5+fbm(P*.7,2,9))+np.clip(d-.85,0,None)**1.5*1.0*(z<2.2)
N=260;X,Z=np.meshgrid(np.linspace(-4.8,4.8,N+1),np.linspace(-6.2,5.6,N+1),indexing='ij');X=X.ravel();Z=Z.ravel();y=floor_h(X,Z);y=np.where(Z<-2.4,np.minimum(y,.1),y);v=np.c_[X,y,Z];put('sand',v,gridf(N,N,flip=True),v[:,[0,2]]/2.6,lin('#ffd890')*(.86+.22*fbm(v*1.7,3,61))[:,None])
G=lambda x,z,dy=0:np.array([x,float(floor_h(x,z)[0])+dy,z])
# frame rocks and boulders
for c,r,s,t in[((-3.05,.12,2.55),(.80,.80,.7),1,'#7a80b4'),((-3.42,1.75,2.0),(.78,1.25,.8),2,'#6f7cae'),((3.20,.12,2.6),(.85,.72,.75),3,'#7f78b0'),((3.50,1.95,2.0),(.80,1.25,.85),4,'#6c7ab0'),((-2.6,-.02,3.3),(.75,.36,.5),5,'#7d86b0'),((2.7,-.05,3.4),(.8,.34,.5),6,'#8a7cae'),((-1.45,.05,-2.35),(.5,.42,.4),7,'#6a86b4'),((1.0,.05,-2.5),(.55,.36,.4),8,'#7a7cb4'),((2.7,.1,-1.2),(.7,.6,.6),9,'#6f80b0'),((-3.1,.1,-.9),(.7,.5,.6),10,'#7884b0'),((-1.35,.35,-4.1),(.9,.9,.6),12,'#4f74a8'),((1.15,.3,-4.4),(1.0,.8,.6),13,'#4f74a8')]:rockblob(c,r,s,tint=t)
for i in range(46):
    x,z=rng.uniform(-3,3),rng.uniform(-1.4,3.6);s=rng.uniform(.016,.05);rockblob(G(x,z,s*.3),(s*1.3,s*.75,s),100+i,sub=9,amp=.12,ry=rng.uniform(0,180),mat='shell',tint=['#d8c8b8','#b8a8c8','#e8b8a0','#98a8b8'][i%4])
S=[(-1.55,2.75,-.3,.75,.17),(-1.95,2.6,.7,1.0,.2),(1.45,2.8,-.5,.62,.14),(1.75,2.72,.2,.95,.19),(-2.7,2.3,1.2,.8,.2),(2.55,2.4,1.1,.85,.2),(2.1,2.5,1.5,.5,.12),(-2.2,2.5,1.7,.5,.12)]
for i,(x,y_,z,L,r) in enumerate(S):y_+=.32;stalactite((x,y_+.25,z),L*1.15,r,200+i);p=M['rock'][-1];p['c']=lin('#6f86bc')*(.55+.6*np.clip(1-(y_+.25-p['v'][:,1:2])/L,0,1))
# ---------------- treasure chest --------------------------------------------
m=mark();W,Dp,Hh=1.0,.62,.42;wc='#b87a48';gd='#ffc94a'
for z,s in((Dp/2,1),(-Dp/2,-1)):
    for j in range(3):plank((0,.075+j*.142,z),W,.140,.045,10+j+s,R=rot(90,0,0),c=wc)
for x,s in((W/2,1),(-W/2,-1)):
    for j in range(3):plank((x,.075+j*.142,0),Dp,.140,.045,20+j+s,R=rot(0,90,0)@rot(90,0,0),c=wc)
plank((0,.03,0),W,Dp,.04,33,c=wc)
def band(p,L,w_,t,R):plank(p,L,w_,t,3,R=R,mat='gold',c=gd,q=.35)
for x in(-.42,.42):
    band((x,.215,Dp/2+.026),.45,.075,.018,rot(0,0,90)@rot(90,0,0));band((x,.215,-Dp/2-.026),.45,.075,.018,rot(0,0,90)@rot(90,0,0))
for y_ in(.02,.425):
    band((0,y_,Dp/2+.026),W+.09,.050,.022,rot(90,0,0));band((0,y_,-Dp/2-.026),W+.09,.050,.022,rot(90,0,0))
    for x in(W/2+.026,-W/2-.026):band((x,y_,0),Dp+.07,.050,.022,rot(0,90,0)@rot(90,0,0))
band((0,.335,Dp/2+.040),.17,.17,.030,rot(90,0,0));ball('gold',(0,.36,Dp/2+.058),(.030,.030,.012),'#3a2408');ball('gold',(0,.325,Dp/2+.058),(.014,.035,.010),'#3a2408')
t=np.linspace(0,math.pi,20)
for x in(W/2+.045,-W/2-.045):tube(np.c_[np.full(20,x)+np.sign(x)*np.sin(t)*.05,.26-np.sin(t)*.09,np.cos(t)*.10],.014,10,False,gd,'gold')
for a in range(4):
    for x in(-.42,.42):ball('gold',(x+(-.022 if a%2 else .022),.09+.09*a,Dp/2+.038),.0105,gd,10,8)
ml=mark();R0=Dp/2
for j in range(8):
    a=math.pi*(j+.5)/8;plank((0,math.sin(a)*R0*.86,math.cos(a)*R0),W,.128,.040,40+j,R=rot(-math.degrees(a)+90,0,0),c=wc)
for x in(-.42,.42,0):
    t=np.linspace(0,math.pi,34);wv=.040 if x else .03;P_=np.concatenate([np.c_[np.full(34,x+q),np.sin(t)*(R0*.86+.030),np.cos(t)*(R0+.030)] for q in(-wv,-wv*.8,wv*.8,wv)]);P_[:34,1:]*=.95;P_[-34:,1:]*=.95;ff=gridf(3,33);nn=vn(P_,ff)
    if (nn[:,1]*P_[:,1]).sum()<0:ff=ff[:,::-1]
    put('gold',P_,ff,None,lin(gd))
for x,s in((-W/2+.01,-1),(W/2-.01,1)):
    t=np.linspace(0,math.pi,30);P_=np.r_[[[x,.02,0]],np.c_[np.full(30,x),np.sin(t)*R0*.86,np.cos(t)*R0]];ff=np.array([(0,i,i+1) for i in range(1,30)]);ff=np.r_[ff,ff[:,::-1]+31];put('wood',np.r_[P_,P_+[-s*.02,0,0]],ff if s<0 else ff[:,::-1],np.r_[P_[:,[2,1]],P_[:,[2,1]]],lin(wc)*.8)
place(ml,(0,.445,-R0),rot(0,0,0));
for k,L in M.items():
    for p in L[ml.get(k,0):]:q=p['v']-[0,.445,-2*R0+.0];Rr=rot(-74,0,0);p['v']=q@Rr.T+[0,.45,-R0-.03];p['n']=p['n']@Rr.T
# gold heap
k=46;a,b=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');a=a.ravel();b=b.ravel();hp=lambda a,b:.36+.17*(1-a**2)*(1-b**2)+.025*np.sin(a*7+b*3);v=np.c_[a*W*.47,hp(a,b),b*Dp*.46];put('gold',v,gridf(k,k,flip=True),None,lin('#d99a28'))
cp=[(.001,.006),(.034,.006),(.036,.010),(.043,.010),(.045,.006),(.045,-.006),(.043,-.010),(.001,-.010)]
g=np.random.default_rng(3)
def coin(p,R,s=1.):v,f,uv,n=lathe(np.array(cp)*s,22,(0,0,0));put('gold',v@R.T+p,f,uv,lin(['#ffcf4e','#ffc035','#ffdd7a'][int(g.integers(3))]),n=n@R.T)
for i in range(210):a,b=g.uniform(-.96,.96,2);coin(np.array([a*W*.47,hp(a,b)+g.uniform(.0,.022),b*Dp*.46]),rot(g.uniform(-38,38),g.uniform(0,360),g.uniform(-38,38)))
def gem(p,s,col,R):
    k_=8;a=np.arange(k_)*2*math.pi/k_;rings=[(.55,.42),(1,.12),(.0,-.85)];V=[(0,.42,0)]+[(math.cos(x)*.55,.42,math.sin(x)*.55) for x in a]+[(math.cos(x+.39),.12,math.sin(x+.39)) for x in a]+[(0,-.85,0)];V=np.array(V);F=[]
    for i in range(k_):j=(i+1)%k_;F+=[(0,1+j,1+i),(1+i,1+j,1+k_+i),(1+j,1+k_+j,1+k_+i),(1+k_+i,1+k_+j,17)]
    F=np.array(F);v=V[F.ravel()];f=np.arange(len(v)).reshape(-1,3);n=vn(v,f)
    if (n*v).sum()<0:f=f[:,::-1]
    put('gem',(v*s)@R.T+p,f,None,lin(col))
for i,c in enumerate(['#ff2a5a','#22e08a','#ff3a78','#30b0ff','#b050ff','#22e08a','#ff2a5a','#ffb020','#30d0ff','#ff4a90','#40e8a0']):a,b=g.uniform(-.8,.8),g.uniform(-.5,.9);gem(np.array([a*W*.47,hp(a,b)+.04,b*Dp*.46]),g.uniform(.042,.066),c,rot(g.uniform(-40,40),g.uniform(0,360),g.uniform(-40,40)))
def beads(P,r,col):
    P=np.array(P,float);from_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(from_,P);n_=int(from_[-1]/(r*2.02))
    for s in np.linspace(0,from_[-1],n_):ball('pearl',cs(s),r,col,14,10)
beads([(.10,.55,.10),(.22,.50,.27),(.27,.40,.375),(.30,.22,.40),(.27,.10,.42),(.36,.03,.50),(.52,.03,.60),(.70,.03,.52),(.80,.03,.62)],.017,'#dff0ff');beads([(-.18,.53,.12),(-.24,.48,.30),(-.27,.34,.37),(-.29,.25,.385)],.019,'#ffd8ea')
place(m,G(-1.95,.70,.01),rot(0,30,0),1.12)
for x,z in((-1.15,1.75),(-.95,1.45),(-1.4,1.95),(-2.6,1.75)):coin(G(x,z,.012),rot(g.uniform(-9,9),0,g.uniform(-9,9)),1.2)
gem(G(-1.2,2.05,.06),.07,'#30e090',rot(20,30,30));gem(G(-.65,1.75,.05),.055,'#ff4a90',rot(-20,60,-30))
# ---------------- coral armchair --------------------------------------------
m=mark()
for i,(x,y_,s_,sd) in enumerate([(-.26,.42,.62,31),(.02,.46,.78,32),(.28,.42,.62,33)]):coral((x,y_,-.24),s_,'#f0524a',sd,4,.20,.075,yaw=0,spread=40,trunk=.26,tip='#ffb8a0')
c=Clay();
for x in(-.40,.40):
    c.cone((x,.0,.28),(x*.95,.42,.24),.070,.080,k=.06);c.cone((x*.95,.0,-.24),(x*.9,.46,-.22),.065,.080,k=.06);c.cone((x*.95,.42,.24),(x*1.05,.62,.26),.080,.070,k=.06);c.cone((x*1.05,.62,.26),(x*1.0,.60,-.20),.066,.070,k=.06)
    for q in range(4):c.ell((x*1.08+(.03 if q%2 else -.04),.69,.28-q*.13),(.045,.055,.045),k=.04)
c.cone((-.38,.40,.25),(.38,.40,.25),.075,.075,k=.05);c.cone((-.36,.42,-.22),(.36,.42,-.22),.075,.075,k=.05);c.ell((0,.38,0),(.38,.07,.26),k=.08)
clay_put('coral',c,(-.62,-.06,-.42),(.62,.82,.46),.016,15000,base='#e8604a',colf=lambda v,n:(.55+.5*np.clip(v[:,1:2]/.6,0,1))*(1+.2*fbm(v*24,2,5))[:,None],post=lambda v:v+vn_noise(v,5,.010))
c=Clay();c.ell((0,.515,.01),(.335,.085,.255),k=.05);clay_put('cloth',c,(-.42,.38,-.32),(.42,.65,.34),.018,5000,base='#a060d0',uvs=5)
place(m,G(-1.12,-.75),rot(0,16,0),1.0)
# ---------------- bed -------------------------------------------------------
BY=-16;BC=np.array([1.72,0,.35]);quiltbox(BC+[0,.02,0],BY,1.95,1.42,.60,('#2a7f96','#7fd8cf'))
bd=lambda x,y,z:np.array([x,y,z])@rot(0,BY,0).T+BC
pillow(bd(.74,.79,-.12),(.38,.19,.54),rot(0,BY,0)@rot(0,0,11),'#bfe6f2',3)
for i,(x,z,s_) in enumerate([(-1.08,.80,.62),(-.42,.93,.72),(.34,.95,.62),(-1.10,-.55,.80)]):p=bd(x,0,z);coral(G(p[0],p[2],-.02),s_,'#f07848',50+i,3,.45,.085,yaw=20*i,spread=44,trunk=.34,tip='#ffd0a8')
starfish(bd(-.42,.665,.30),rot(4,30,4),.30,'#ff8a42',4)
# ---------------- bedside lamp ----------------------------------------------
c=Clay();c.cone((0,-.05,0),(0,.46,0),.17,.13,k=.08);c.ell((0,.50,0),(.24,.045,.24),k=.06);m=mark();clay_put('coral',c,(-.3,-.08,-.3),(.3,.58,.3),.016,6000,base='#8a64c0',colf=lambda v,n:(.7+.5*fbm(v*14,2,5))[:,None],post=lambda v:v+vn_noise(v,6,.012));LP=G(2.42,1.42);place(m,LP)
pr=smoothprof([(.001,.0),(.075,.0),(.105,.05),(.105,.16),(.060,.25),(.040,.29),(.045,.325),(.036,.33)],50);v,f,uv,n=lathe(pr*1.25,44,LP+[0,.545,0]);put('glass',v,f,uv,None,n=n);ball('lamp',LP+[0,.66,0],(.070,.095,.070),'#ffd070',28,20);
v,f,uv,n=lathe(np.array([(.001,.0),(.10,0),(.11,.012),(.10,.024),(.001,.024)])*1.25,30,LP+[0,.53,0]);put('gold',v,f,uv,lin(gd),n=n);ball('gold',LP+[0,.975,0],(.055,.022,.055),gd,20,12);ball('gold',LP+[0,1.005,0],.022,gd,14,10)
# ---------------- kelp, curtains --------------------------------------------
KC=['#3f9a4a','#2f8a50','#5fae48','#2a7a4e','#74b850']
for i in range(17):x=-3.05+i*.085+rng.uniform(-.1,.1);z=-.62+rng.uniform(-.45,.12);kelp((x,float(floor_h(x,z)[0])-.03,z),rng.uniform(1.2,2.45),rng.uniform(.055,.095),KC[i%5],i,(rng.uniform(-.2,.35),0))
for i in range(9):x,z=2.35+rng.uniform(-.35,.5),-.95+rng.uniform(-.3,.3);kelp((x,float(floor_h(x,z)[0])-.03,z),rng.uniform(.9,1.9),rng.uniform(.05,.08),KC[i%5],40+i)
for cx,cz,n_ in((-.42,2.85,8),(-1.95,2.85,6),(1.75,2.75,7),(2.5,2.2,5)):
    for i in range(n_):x,z=cx+rng.uniform(-.2,.2),cz+rng.uniform(-.12,.12);kelp((x,float(floor_h(x,z)[0])-.03,z),rng.uniform(.3,.68),rng.uniform(.022,.036),KC[(i+2)%5],70+i+int(cx*9),(rng.uniform(-.15,.15),0),.05,26)
for s in(-1,1):   # curtains: long blades gathered by a rope
    tx=XA+s*1.02
    for i in range(15):
        q=i/14;t=np.linspace(0,1,50);top=np.array([XA+s*(.12+q*.92),2.42-.10*q,-2.02-.09*(i%3)]);tie=np.array([tx+s*(.02+.10*(q-.5)),.98,-1.93+.05*(i%3)]);bot=np.array([tx+s*(.16*(q-.5)-.02),.03,-1.92+.07*(i%3)]);k_=.62
        e=np.clip(t/k_,0,1);p=top*(1-e[:,None])+tie*e[:,None];p[:,0]+=-s*.20*np.sin(e*math.pi)*(1-q)*1.0;l=np.clip((t-k_)/(1-k_),0,1)[:,None];p=p*(1-l)+bot*l;p[:,2]+=.035*np.sin(t*9+i)
        ribbon(p,.075*(1-.45*np.exp(-((t-k_)/.10)**2)),KC[i%5],'kelp',200+i,yaw=.25*((i%3)-1),phase=.1*i,seg=6,xs=.32*np.sin(t*math.pi)**1.0*(1-np.exp(-((t-k_)/.12)**2)))
    a=np.linspace(0,2*math.pi,80);
    for o_ in(0,1):tube(np.c_[tx+s*.02+np.cos(a)*.165,.98+np.sin(a*1+1)*.02+.018*np.sin(a*16+o_*math.pi),-1.90+np.sin(a)*.155+.018*np.cos(a*16+o_*math.pi)],.021,9,True,'#d9a860','cloth')
tube(np.c_[np.linspace(XA-1.32,XA+1.32,40),2.44+.02*np.sin(np.linspace(0,9,40)),np.full(40,-2.02)],.050*(1+.12*np.sin(np.linspace(0,40,40))),14,False,'#c89a68','wood',.8)
for s in(-1,1):ball('gold',(XA+s*1.36,2.44,-2.02),(.085,.085,.085),gd,24,16)
# ---------------- corals, crystals, anemones --------------------------------
coral(G(-1.05,-2.75),1.0,'#c070d0',61,4,.4,.05,spread=36,tip='#f0c8f0');coral(G(.72,-2.7),1.0,'#e09a50',62,4,.4,.045,spread=36,tip='#ffe0b0');coral(G(-.55,-3.7),1.1,'#40a8b0',63,4,.4,.05,tip='#b0f0f0');coral(G(.45,-3.9),1.2,'#b060c8',64,4,.4,.05,tip='#f0c0f0')
coral(G(2.55,-.35),1.5,'#a868d8',65,4,.35,.050,spread=36,tip='#f0d0ff');coral((2.72,.45,2.35),.62,'#ff7a9a',66,4,.5,.06,tip='#ffe0e0');coral((-2.78,.68,2.3),.62,'#ffa040',67,4,.5,.06,tip='#ffe8b0');coral(G(1.35,3.0),.40,'#e070d8',68,3,.8,.10,spread=30,trunk=.34,tip='#ffd8f8')
anemone(G(-2.32,2.02,-.03),.55,.20,'#7a3fa8','#58f0ff',1,30,.50);anemone(G(-1.86,2.42,-.03),.30,.14,'#8a48b0','#58f0ff',2,24,.34);anemone(G(2.95,1.55,-.0),.30,.14,'#7a3fa8','#ff9ae8',3,22,.30)
for i in range(11):   # tube sponges
    a=i*2.4;q=.20*math.sqrt(i/11);x,z=-1.42+math.cos(a)*q*1.2,2.85+math.sin(a)*q;h_=.13+.10*(1-i/11);rr=.062;v,f,uv,n=lathe(smoothprof([(rr*1.0,-.03),(rr*1.05,h_*.5),(rr*1.2,h_*.93),(rr*1.0,h_),(rr*.72,h_*.96),(rr*.5,h_*.6),(.001,h_*.35)],30),26,(0,0,0));t=np.clip(v[:,1:2]/h_,0,1);inn=(uv[:,1]>uv[:,1].max()*.62)[:,None];mm=mark();put('coral',v,f,uv,lin('#b45ac8')*(.5+.6*t)*np.where(inn,.35,1),n=n);place(mm,G(x,z),rot(math.sin(a)*14*q*5,0,-math.cos(a)*14*q*5))
cluster(G(1.82,2.85),[(0,0,.62,.090,-4,6,10),(.16,.04,.40,.066,6,-20,40),(-.14,.03,.40,.064,6,20,20),(.05,.13,.24,.05,24,-6,5)],'#6a9cff')
cluster(G(-.72,2.75),[(0,0,.66,.090,-2,2,10),(.16,.05,.40,.065,8,-20,40),(-.15,.03,.44,.07,8,20,0),(.03,.13,.24,.05,28,4,0)],'#e08aff')
cluster((-2.05,1.62,-1.72),[(0,0,.50,.07,12,4,10),(.13,.05,.32,.055,16,-20,40),(-.13,.03,.34,.055,16,22,0),(.03,.10,.22,.045,40,4,0)],'#6affc8')
rockblob((-2.05,1.48,-1.85),(.42,.17,.40),71,tint='#7484b8')
# ---------------- shells and stars on the rocks ------------------------------
K_=Stick((0,1.72,6.5),(0,1.12,0),3.6,2.02)
for u,v_,q,z,a,b in[(-.93,.62,10,.21,'#b070d0','#f0d0ff'),(-.80,.80,-20,.14,'#ff8a80','#ffe0d0'),(.79,.70,15,.18,'#a878d8','#f0dcff'),(.93,.12,-15,.17,'#ff8a88','#ffe4d8'),(.77,.34,20,.12,'#ffb090','#fff0e0'),(-.66,.60,30,.12,'#ff9a8a','#ffe8d8')]:t,R=K_(u,v_,q,.02);scallop(t,R,z,a,b)
for u,v_,q,z,c in[(-.80,.42,0,.13,'#ffc040'),(-.94,.16,25,.16,'#ff6a4a'),(.92,.48,10,.23,'#ff8040'),(.68,.82,40,.11,'#ffb050')]:t,R=K_(u,v_,q,-.01);starfish(t,R,z,c,int(z*100))
t,R=K_(-.92,.38,0,.05);conch(t,R@rot(70,0,40),.17,'#e8a0d0','#fff0e8')
conch(G(.15,2.95,.07),rot(80,30,20),.17,'#ffb890','#fff0dc');conch(G(-.1,.75,.05),rot(84,130,0),.13,'#d0a0e0','#fff0f8')
scallop(G(.35,1.35,.03),rot(-8,40,0),.13,'#ff9a90','#fff0e4');scallop(G(1.05,2.55,.03),rot(-8,-30,6),.12,'#b088e0','#f4e8ff');starfish(G(.55,2.15,.02),rot(0,20,0),.13,'#ff7a5a',9)
for i in range(7):x,z=rng.uniform(-.8,1.0),rng.uniform(1.0,3.2);ball('pearl',G(x,z,.02),rng.uniform(.018,.03),'#f4f0ff',16,12)
save('grotto',[dict(group='A',type='AREA',loc=(0,3.9,.2),to=(0,0,.4),energy=330,col=(.42,.85,1.),size=2.6),dict(group='A',type='AREA',loc=(0,2.6,6.2),to=(0,.8,0),energy=70,col=(.42,.55,1.),size=3.),dict(group='A',type='AREA',loc=(-.25,1.6,-5.4),to=(-.25,1,0),energy=70,col=(.15,.6,1.),size=2.),
 dict(group='B',type='POINT',loc=tuple(LP+[0,.80,.16]),energy=34,col=(1,.62,.26),size=.12)],{'crystal':('A',2.2),'tent':('A',5.),'lamp':('B',6.)},skip=['glass'],world=(.010,.022,.045),albedo=dict(rock=.75,sand=.8,kelp=.8,gold=.7))
print(round(time.time()-t0,1),'s')
