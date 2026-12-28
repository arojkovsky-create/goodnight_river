"""The frog's home: a leaf house with a woven roof on a giant lily pad, cattails, lanterns, lotus flowers, glowing mushrooms."""
from aqua_kit import *
import time;t0=time.time();g=np.random.default_rng(11)
WD='#c08a58';GL=['#5c9a34','#4a8a3a','#74ac3e','#3c7a34','#86b848']
# ---------------- the great pad ---------------------------------------------
PY=.10;NA,NR=300,60;nt=math.radians(52)  # notch direction from +z toward +x
def padsheet(c,R,sq,y0,rim,notch,nw,cols,seed,NA=300,NR=60,vein=17,thick=.05,mat='pad'):
    a=np.linspace(nw,2*math.pi-nw,NA+1);r=np.linspace(0,1,NR+1);A_,Q=np.meshgrid(a,r,indexing='ij');A_=A_.ravel();Q=Q.ravel();ed=np.minimum(A_-nw,2*math.pi-nw-A_)
    th=A_+notch;wob=1+.03*np.sin(th*5+seed)+.02*np.sin(th*11+seed*2);nn_=np.exp(-(ed*Q*3/.35)**2)
    y=y0+rim*np.clip((Q-.88)/.12,0,1)**1.8*(1+.4*np.sin(th*7+seed))+.035*R/3*np.sin(th*4+seed)*Q**2+.05*nn_*Q*R/3;vn1=1-np.abs(np.sin(A_*vein/2)) ;v1=np.clip(1-np.abs(np.sin(A_*vein/2))/(.045/(Q+.10)),0,1);br=np.abs(((A_*vein/(2*math.pi))%1)-.5)*2;v2=np.clip(1-np.abs(np.sin((Q*13-br*1.6)*math.pi))/.13,0,1)*(Q>.12)*.55;ve=np.maximum(v1,v2)
    y=y+(-ve*.014+.010*np.cos(A_*vein))*min(1,R/2)*(Q<.93);v=np.c_[c[0]+np.sin(th)*Q*R*wob,c[1]+y,c[2]+np.cos(th)*Q*R*sq*wob]
    f=gridf(NA,NR);n=vn(v,f)
    if n[:,1].sum()<0:f=f[:,::-1]
    base=lin(cols[0])*(1-Q[:,None])+lin(cols[1])*Q[:,None];cc=base*(.82+.30*fbm(v*2.2/ max(R/3,.3),3,seed))[:,None]*(1-ve[:,None]*.0)+lin('#c4dc78')*(ve*.40)[:,None]+lin('#8a3a3a')*(np.clip((Q-.955)/.045,0,1)*.35)[:,None];put(mat,v,f,v[:,[0,2]],cc)
    # the rounded underside of the edge
    k=8;s=np.linspace(0,1,k+1);E=v.reshape(NA+1,NR+1,3)[:,-1];ce=np.array([c[0],0,c[2]]);o=E-ce;o[:,1]=0;o/=np.linalg.norm(o,axis=1,keepdims=True);W_=np.concatenate([E+np.array([0,-1,0])*(thick+rim*.8)*s[:,None]+oo*(.03*np.sin(s*math.pi)-.10*s**2)[:,None] for E,oo in zip(E,o)]);f=gridf(NA,k);n=vn(W_,f)
    if (n*np.repeat(o,k+1,0)).sum()<0:f=f[:,::-1]
    sg=np.tile(s,NA+1);ag=np.repeat(np.linspace(0,1,NA+1),k+1);rb=(.5+.5*np.sin(ag*2*math.pi*vein*5))**3;cu=lin('#9cc850')*(1-sg[:,None])**1.2+lin('#5a8a3a')*(1-(1-sg[:,None])**1.2);cu=cu*(1-.55*rb[:,None])+lin('#a84a5a')*(.55*rb*(1-sg*.5))[:,None];cu=cu*(.85+.3*fbm(W_*6,2,seed))[:,None]+lin('#c8506a')*(np.exp(-(sg/.10)**2)*.35)[:,None];put(mat,W_,f,W_[:,[0,2]],cu)
padsheet((.12,0,.05),3.0,.80,PY,.20,nt,.045,('#7cb042','#4f9234'),1)
# ---------------- house body -------------------------------------------------
HC=np.array([1.12,PY-.02,-.52]);HP=smoothprof([(1.06,-.02),(1.20,.20),(1.30,.55),(1.27,.92),(1.12,1.24),(.90,1.42)],70);Rh=lambda y:np.interp(y,HP[:,1],HP[:,0]);NS=9
def hfn(v,A_,J):
    s=((A_*NS/(2*math.pi))%1)-.5;k=1+.045*np.abs(np.cos(s*math.pi))**.5-.035;v[:,0]*=k;v[:,2]*=k;return v
v,f,uv,n=lathe(HP,360,(0,0,0),fn=hfn);A_=uv[:,0]*2*math.pi;s=((A_*NS/(2*math.pi))%1)-.5;h=v[:,1]/1.42;mid=np.clip(1-np.abs(s)/.020,0,1);side=np.clip(1-np.abs(np.sin((h*8.5-np.abs(s)*4.4)*math.pi))/.10,0,1)*np.clip((.47-np.abs(s))*20,0,1);seamd=np.clip((np.abs(s)-.455)/.045,0,1);ve=np.maximum(mid,side*.6);v=v+n*(ve*.012-seamd*.02)[:,None]
cc=(lin('#4f9a34')*(1-h[:,None]*.5)+lin('#8cc04a')*h[:,None]*.5)*(.85+.28*fbm(v*3,3,4))[:,None];cc=cc*(1-.45*seamd[:,None])+lin('#d4e68a')*(ve*.42)[:,None];put('leafy',v+HC,f,uv,cc)
HOUSE=np.array([0,0,0.])
def onh(deg,y,off=0.):
    a=math.radians(deg);e=.02;r=float(Rh(y));dr=float(Rh(y+e)-Rh(y-e))/(2*e);d=np.array([math.sin(a),0,math.cos(a)]);n=d-np.array([0,dr,0]);n/=np.linalg.norm(n);x=np.array([math.cos(a),0,-math.sin(a)]);u=np.cross(n,x);return HC+d*r+[0,y,0]+n*off,np.stack([x,u,n],1)   # columns: right, up, out
def window(deg,y,r,seed):
    p,R=onh(deg,y,.012);m=mark();a=np.linspace(0,2*math.pi,70);tube(np.c_[np.cos(a)*r,np.sin(a)*r,a*0+.02],.048*(1+.07*np.sin(a*9+seed)),14,True,WD,'wood',1.4,up=(0,0,1));tube(np.c_[np.cos(a)*r*.86,np.sin(a)*r*.86,a*0+.028],.018,10,True,'#8a5a34','wood',1.4,up=(0,0,1))
    plank((0,0,.030),r*1.8,.034,.034,seed,c=WD,q=.4);plank((0,0,.032),r*1.8,.034,.034,seed+1,R=rot(0,0,90),c=WD,q=.4)
    rr=np.linspace(0,1,14);V=np.concatenate([np.c_[math.cos(t)*rr*r*.95,math.sin(t)*rr*r*.95,.004+.035*(1-rr**2)] for t in a]);ff=gridf(69,13);nn=vn(V,ff)
    if nn[:,2].sum()<0:ff=ff[:,::-1]
    put('win',V,ff,V[:,:2]/r,lin('#ffc870'));place(m,p,R)
window(20,.68,.265,3);window(62,.66,.235,5)
# door
dA=-30;p,R=onh(dA,.0,.0);p1,R1=onh(dA,.55,.010);R=R1@rot(-3,0,0);m=mark();dw,dh=.62,1.02;arch=lambda x:dh-.31+math.sqrt(max(.31**2-x*x,.0001))
for i in range(5):
    x=-.248+i*.124;hh=arch(abs(x)+.03);plank((x,hh/2-.52,.0),hh,.128,.050,60+i,R=rot(0,0,90)@rot(90,0,0),c=['#b87c4a','#c08850','#b07444','#c48c58','#b47a4a'][i])
t=np.linspace(0,1,80);ar=[(-.345,-.55+1.26*q/.32) if q<.32 else ((.345,-.55+1.26*(1-q)/.32) if q>.68 else (-.345*math.cos((q-.32)/.36*math.pi),.18+.345*math.sin((q-.32)/.36*math.pi))) for q in t];ar=np.array([(x,min(y,.18) if (q<.32 or q>.68) else y,.02) for (x,y),q in zip(ar,t)]);ar[t<.32,1]=np.linspace(-.55,.18,(t<.32).sum());ar[t>.68,1]=np.linspace(.18,-.55,(t>.68).sum());tube(ar,.058*(1+.08*np.sin(t*50)),14,False,'#9a6438','wood',1.3,up=(0,0,1))
a=np.linspace(0,2*math.pi,50);tube(np.c_[np.cos(a)*.115,.155+np.sin(a)*.115,a*0+.042],.024,12,True,'#8a5a34','wood',1.4,up=(0,0,1));plank((0,.155,.045),.22,.018,.020,8,c=WD,q=.4);plank((0,.155,.046),.22,.018,.020,9,R=rot(0,0,90),c=WD,q=.4)
rr=np.linspace(0,1,10);V=np.concatenate([np.c_[math.cos(t_)*rr*.108,.155+math.sin(t_)*rr*.108,.034+.012*(1-rr**2)] for t_ in a]);ff=gridf(49,9);put('win',V,ff if vn(V,ff)[:,2].sum()>0 else ff[:,::-1],(V[:,:2]-[0,.155])/.115,lin('#ffc870'))
ball('gold',(-.20,-.06,.060),.028,'#ffc850',20,14)
for y_ in(-.36,.02):plank((.04,y_,.034),.46,.050,.014,20,R=rot(90,0,0),c='#5a4a44',mat='metal',q=.4)
place(m,p1+np.array([0,-.02,0]),R)
# ---------------- woven roof ---------------------------------------------------
RC=HC+[0,1.22,0];RP=smoothprof([(1.40,-.02),(1.36,.10),(1.20,.36),(.92,.64),(.55,.86),(.20,.97),(.001,.99)],90);LL=np.r_[0,np.cumsum(np.linalg.norm(np.diff(RP,axis=0),axis=1))];LL/=LL[-1];rp=lambda s:np.c_[np.interp(s,LL,RP[:,0]),np.interp(s,LL,RP[:,1])]
v,f,uv,n=lathe(RP*[.965,.975],80,RC);put('straw',v,f,uv,lin('#2e4a1c')*.6,n=n)
N_=15;ks=2.35;K=120;sm_=np.linspace(0,.965,K)
for fam in(1,-1):
    for i in range(N_):
        th=i*2*math.pi/N_+fam*ks*sm_/1.0*(1-.0*sm_);P2=rp(sm_);r=P2[:,0];cx=np.c_[np.sin(th)*r,P2[:,1],np.cos(th)*r];mm=2*ks*sm_*N_/(2*math.pi);nrm=np.gradient(P2,axis=0);nrm=np.c_[nrm[:,1],-nrm[:,0]];nrm/=np.linalg.norm(nrm,axis=1,keepdims=True);nm=np.c_[np.sin(th)*nrm[:,0],nrm[:,1],np.cos(th)*nrm[:,0]];nm*=np.sign((nm*np.c_[np.sin(th),th*0+.6,np.cos(th)]).sum(1).mean())
        off=.024*fam*np.cos(mm*math.pi)*np.clip(r/.5,.15,1)+.026;cen=cx+nm*off[:,None];T_=np.gradient(cen,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);S_=np.cross(T_,nm);S_/=np.linalg.norm(S_,axis=1,keepdims=True);w=np.pi*r/N_*.74*np.clip(np.abs(T_[:,1])*1.1+.12,.45,1.)+.006
        u=np.linspace(-1,1,9);U_,I=np.meshgrid(u,np.arange(K),indexing='ij');U_=U_.ravel();I=I.ravel();v=cen[I]+S_[I]*(U_*w[I])[:,None]+nm[I]*(.022*(1-U_**2)-.012*np.abs(U_)**6-.006*np.clip(1-np.abs(U_)*8,0,1))[:,None]+RC;ff=gridf(8,K-1);n=vn(v,ff)
        if (n*nm[I]).sum()<0:ff=ff[:,::-1]
        over=(.5+.5*fam*np.cos(mm*math.pi))[I];fib=.85+.2*np.sin(U_*23+i)+.10*np.sin(U_*41);put('straw',v,ff,np.c_[U_,sm_[I]],lin(['#7fae3c','#98bc4c','#6a9c38','#a4c05a','#88b044'][(i*2+(fam>0))%5])*(fib*(.45+.62*over))[:,None])
def leafsheet(base,yaw,L,W,tilt,curl,col,seed,mat='leafy',k=30,m_=14,cup=.25):
    t,u=np.meshgrid(np.linspace(0,1,k+1),np.linspace(-1,1,m_+1),indexing='ij');t=t.ravel();u=u.ravel();w=W*np.sin(np.clip(t*.90+.10,0,1)*math.pi)**.62*(1-.12*t);an=math.radians(tilt)+np.radians(curl)*t**1.4;q=np.linspace(0,1,200);aq=math.radians(tilt)+np.radians(curl)*q**1.4;zq=np.r_[0,np.cumsum(np.cos(aq))[:-1]]/200*L;yq=np.r_[0,np.cumsum(np.sin(aq))[:-1]]/200*L
    z=np.interp(t,q,zq);y=np.interp(t,q,yq)+cup*w*u**2-.02*np.clip(1-np.abs(u)*9,0,1)+.012*np.sin(t*24+np.abs(u)*5)*np.abs(u);v=np.c_[u*w,y,z]@rot(0,yaw,0).T+np.array(base);f=gridf(k,m_);vv=np.maximum(np.clip(1-np.abs(u)*14,0,1),np.clip(1-np.abs(np.sin((t*7-np.abs(u)*.9)*math.pi))/.14,0,1)*.45*(np.abs(u)<.92));put(mat,v,f,np.c_[u,t],lin(col)*(.72+.32*t+.12*np.sin(u*3+seed))[:,None]+lin('#d8ec90')*(vv*.35)[:,None])
for i in range(11):yw=i*360/11+4;a=math.radians(yw);leafsheet(RC+np.array([math.sin(a)*1.18,.23,math.cos(a)*1.18]),yw,.72+.08*math.sin(i*3),.40,-58+6*math.sin(i*2),66,GL[i%5],i,cup=-.18)
for i in range(6):yw=i*60+20;a=math.radians(yw);leafsheet(RC+np.array([math.sin(a)*.02,1.035,math.cos(a)*.02]),yw,.52,.20,-8,-52,GL[(i+2)%5],i+20,cup=-.25)
t=np.linspace(0,1,30);tube(RC+np.c_[.20*t**2,.98+.40*t-.05*t**3,.02*np.sin(t*4)],.062*(1-.45*t)+.02*np.exp(-((t-1)/.08)**2),12,False,'#6a8a3a','leafy')
# chimney pipe
cp=RC+np.array([.88,.55,.25]);pth=np.array([[0,0,0],[.20,.03,.06],[.33,.10,.10],[.37,.24,.115],[.375,.46,.12]]);from scipy.interpolate import CubicSpline
q=np.linspace(0,1,50);pp=CubicSpline(np.linspace(0,1,5),pth)(q);tube(cp+pp,.066,18,False,'#6a6470','metal');
for q_ in(.10,.55,.97):i=int(q_*49);d=pp[min(i+1,49)]-pp[i-1];d/=np.linalg.norm(d);tube([cp+pp[i]-d*.016,cp+pp[i]+d*.016],.082,18,False,'#8a5a48' if q_<.2 else '#7a7480','metal')
v,f,uv,n=lathe([(.001,.15),(.06,.095),(.150,.0),(.145,-.012),(.001,-.006)],30,cp+pth[-1]+[0,.10,0]);put('metal',v,f,uv,lin('#6a6470'),n=n)
for a in(0,2.1,4.2):o=np.array([math.cos(a),0,math.sin(a)])*.055;tube([cp+pth[-1]+o,cp+pth[-1]+o+[0,.10,0]],.008,6,False,'#6a6470','metal')
SM=cp+pth[-1]+[0,.12,0]
# dew
for i in range(34):
    dg,y=g.uniform(-75,110),g.uniform(.15,1.12)
    if abs(dg-20)<17 and abs(y-.68)<.38 or abs(dg-62)<15 and abs(y-.66)<.35 or abs(dg-dA)<22:continue
    p,R=onh(dg,y,.004);s=g.uniform(.016,.044);mm=mark();ball('dew',(0,0,0),(s,s*1.25,s*.62),'#ffffff',18,12);place(mm,p,R)
for i in range(16):
    a=g.uniform(0,6.28);r=g.uniform(1.2,2.6);x,z=.12+math.sin(a)*r,.05+math.cos(a)*r*.8
    if math.hypot(x-1.12,z+.52)<1.5 or math.hypot(x+1.2,z-.5)<.6:continue
    s=g.uniform(.03,.075);ball('dew',(x,PY+.012,z),(s,s*.45,s),'#ffffff',20,12)
# ---------------- chair --------------------------------------------------------
CH=np.array([-1.28,PY,.42]);m=mark()
plank((0,.475,.02),.56,.50,.055,70,c='#a8683c',q=.4)
for x in(-.225,.225):
    tube([(x*1.12,-.0,.25),(x,.46,.20)],.032,12,False,'#8a5230','wood',1.2);tube([(x*1.12,-.0,-.24),(x,.46,-.20),(x*1.0,1.06,-.31)],.032,12,False,'#8a5230','wood',1.2);ball('wood',(x,1.09,-.315),.042,'#9a6038')
for y_,z_ in((.68,-.243),(.90,-.284)):plank((0,y_,z_),.50,.125,.030,75+int(y_*10),R=rot(80,0,0),c='#a8683c',q=.4)
for z_,x_ in((.22,0),(-.22,0)):tube([(-.24,.20,z_),(.24,.20,z_)],.020,10,False,'#8a5230','wood')
place(m,CH,rot(0,24,0))
# stones and path
for c,r,s in[((.28,PY+.02,.95),(.30,.05,.19),1),((-.12,PY+.015,1.30),(.17,.045,.13),2),((.42,PY+.012,1.42),(.19,.045,.14),3),((-.25,PY+.01,1.70),(.12,.04,.10),4),((1.45,PY+.07,.92),(.21,.14,.15),5),((1.82,PY+.05,.78),(.15,.11,.12),6),((2.10,PY+.06,.52),(.17,.12,.13),7),((-.05,PY+.05,.38),(.11,.09,.09),8),((1.12,PY+.03,1.05),(.12,.075,.09),9),((2.28,PY+.03,.22),(.10,.08,.09),10)]:rockblob(c,r,s,sub=22,tint='#9a9aa4' if s%2 else '#8a8a98',mat='stone',amp=.14,freq=1.1)
# grass and tiny flowers by the wall
def blade(c,H,w,col,seed,lean,K=14,mat='reed',bend=.5):
    t=np.linspace(0,1,K);a=np.random.default_rng(seed).uniform(0,6.28);p=np.c_[c[0]+lean[0]*t**1.8,c[1]+H*(t-bend*.35*t**3),c[2]+lean[1]*t**1.8];ribbon(p,w*(1-t**1.8)+.0008,col,mat,seed,ruf=.0,seg=4,yaw=a,phase=(seed*.37)%1)
for dg in list(range(-8,120,5)):
    for j in range(5):
        a=math.radians(dg+g.uniform(-3,3));r=float(Rh(.05))+g.uniform(.03,.20);H=g.uniform(.12,.38);blade(HC+np.array([math.sin(a)*r,.0,math.cos(a)*r]),H,g.uniform(.008,.014),GL[int(g.integers(5))],int(g.integers(9999)),(math.sin(a)*H*g.uniform(.1,.6),math.cos(a)*H*g.uniform(.1,.6)))
for i in range(26):
    a=math.radians(g.uniform(70,112));r=float(Rh(.05))+g.uniform(.08,.26);H=g.uniform(.24,.52);b=HC+np.array([math.sin(a)*r,0,math.cos(a)*r]);tp=b+[math.sin(a)*.10,H,math.cos(a)*.10];tube([b,(b+tp)/2+[0,.02,0],tp],.004,5,False,'#7aa040','leafy');
    for k in range(5):q=k*1.257;ball('petal',tp+np.array([math.cos(q)*.017,.004,math.sin(q)*.017]),(.012,.006,.012),'#ffe6d0' if i%2 else '#ffc8d8',8,6)
    ball('petal',tp+[0,.006,0],.009,'#ffc040',8,6)
# ---------------- lotus ---------------------------------------------------------
def lotus(c,s,col,tip,seed,open_=1.):
    m=mark();q=np.random.default_rng(seed)
    for cnt,ti,L,W,y0 in((9,14,1.0,.235,0),(9,34,.92,.225,.02),(8,54,.80,.20,.04),(6,70,.62,.165,.05)):
        for i in range(cnt):
            yw=(i+q.uniform(-.08,.08)+(.5 if ti%20>10 else 0))*360/cnt+ti*3;ti_=ti*open_+ (1-open_)*66;k,m_=16,8;t,u=np.meshgrid(np.linspace(0,1,k+1),np.linspace(-1,1,m_+1),indexing='ij');t=t.ravel();u=u.ravel();w=W*np.sin(np.clip(t*.90+.08,0,1)*math.pi)**.75;v=np.c_[u*w,.55*w*u**2+.22*t**2.2,t*L]@rot(-ti_,0,0).T@rot(0,yw,0).T+[0,y0,0];f=gridf(k,m_);tt=t[:,None]
            cc=(lin('#fff4e8')*(1-tt)**1.5+lin(col)*(1-(1-tt)**1.5))*(1-tt**3)+lin(tip)*tt**3;cc=cc*(.86+.16*np.cos(u*11))[:,None];put('petal',v,f,np.c_[u,t],cc)
    for i in range(34):a=i*2.4;r=.05+.13*math.sqrt(i/34);tube([(math.cos(a)*r*.5,.02,math.sin(a)*r*.5),(math.cos(a)*r,.20,math.sin(a)*r),(math.cos(a)*r*1.25,.27+.03*math.sin(i),math.sin(a)*r*1.25)],[.008,.007,.013],6,False,'#ffb030','petal')
    v,f,uv,n=lathe([(.05,.0),(.10,.17),(.001,.19)],20);put('petal',v,f,uv,lin('#e8c84a'),n=n);place(m,c,rot(0,seed*40,0),s)
for i,(x,z,s,a,b) in enumerate([(1.62,2.72,.52,'#f49ac0','#e0508e'),(-2.55,-.55,.60,'#f49ac0','#e0508e'),(-2.35,1.55,.42,'#ffffff','#fff4d8'),(3.25,.65,.34,'#f7a8c8','#e05a94'),(-3.6,-2.0,.45,'#ffffff','#ffeec8'),(3.6,-1.6,.42,'#f49ac0','#e0508e'),(-.55,3.15,.30,'#ffffff','#ffe8f0')]):lotus((x,.05,z),s,a,b,i+1)
for x,z,h in((2.62,-.05,1.35),(2.85,-.25,1.05)):tube([(x,-.05,z),(x+.05,h*.5,z),(x-.02,h,z+.05)],.016,8,False,'#6a9a3c','leafy');lotus((x-.02,h,z+.05),.20,'#f49ac0','#d84a88',9,.30)
for i,(x,z,r) in enumerate([(.98,2.86,.50),(-2.75,-.50,.62),(2.75,2.15,.62),(-2.15,2.30,.40),(-3.15,.70,.42),(3.35,.95,.50),(-3.7,-1.6,.6),(3.9,-1.1,.55),(-1.6,-2.9,.5),(.6,3.35,.30),(-3.0,2.0,.35),(2.4,-2.9,.55),(-.3,-3.6,.45),(-4.6,.1,.5),(4.7,.6,.45)]):padsheet((x,0,z),r,1.,.055,.018,g.uniform(0,6.28),.12,(GL[i%5],'#4a8a4a'),i+3,60,12,11,.02)
# ---------------- reeds, cattails -------------------------------------------------
def cattail(x,z,H,seed,lean=0,s=1.):
    q=np.random.default_rng(seed);t=np.linspace(0,1,24);p=np.c_[x+lean*t**2,-.1+H*t,z+.05*np.sin(t*3+seed)];ph=q.random();tube(p,.016*s*(1.1-.4*t),8,False,'#7a9a48','reed');L=M['reed'][-1];L['x']=np.c_[np.tile(t,9),np.full(216,ph),np.zeros(216),np.zeros(216)]
    e=p[-3];d=p[-1]-p[-4];d/=np.linalg.norm(d);u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);R=np.stack([u,d,np.cross(u,d)],1);v,f,uv,n=lathe(smoothprof([(.001,-.23),(.040,-.225),(.053,-.19),(.056,.0),(.052,.17),(.038,.205),(.001,.21)],40)*s*1.0,22,fn=lambda v,A_,J:v*(1+.012*np.sin(A_*17+J*1.7))[:,None]);put('reed',v@R.T+e,f,uv,lin('#7a4422')*(.8+.35*fbm(v*40,2,seed))[:,None],n=n@R.T,x=[.9,ph,0,0]);tube([e+d*.24*s,e+d*.46*s],[.010*s,.004*s],6,False,'#c0a060','reed');M['reed'][-1]['x'][:,0]=.95;M['reed'][-1]['x'][:,1]=ph
for i,(x,z,H,l) in enumerate([(-2.62,1.95,2.55,.10),(-2.35,2.2,2.05,.12),(-2.95,1.6,2.9,-.08),(-2.25,1.55,2.15,-.10),(2.72,1.8,2.85,-.10),(2.35,2.1,2.75,-.22),(3.05,1.4,2.45,.08),(-3.3,.5,2.6,-.1),(3.6,.2,2.7,.1)]):cattail(x,z,H,i,l)
for cx,cz,n_,H0,r_ in((-2.75,1.95,34,1.9,.42),(2.75,1.95,34,1.9,.42),(-3.45,.6,26,2.2,.5),(3.6,.5,26,2.1,.5),(-1.95,3.0,16,.62,.32),(2.15,3.0,16,.6,.32)):
    for i in range(n_):a=g.uniform(0,6.28);r=r_*math.sqrt(g.random());H=H0*g.uniform(.5,1.15);blade((cx+math.cos(a)*r*1.2,-.1,cz+math.sin(a)*r),H,.022+.012*H0/2*g.uniform(.6,1.2),['#4a8a34','#5f9a3a','#3a7434','#7aa844'][i%4],int(g.integers(9999)),(math.cos(a)*H*g.uniform(.05,.42),math.sin(a)*H*.15),22,bend=g.uniform(.2,.9))
for i in range(300):   # the far bank, a soft dark hedge of reeds
    a=g.uniform(-1.25,1.25);r=g.uniform(5.6,8.4);x,z=math.sin(a)*r*1.25,-math.cos(a)*r+1.2;H=g.uniform(.9,2.2);blade((x,-.05,z),H,g.uniform(.035,.06),['#2c5a3a','#244e38','#38683c'][i%3],i,(g.uniform(-.4,.4),0),10,bend=g.uniform(.1,.7))
for i in range(12):a=-1.15+i*.21+g.uniform(-.06,.06);r=g.uniform(5.2,6.6);cattail(math.sin(a)*r*1.2,-math.cos(a)*r+1.2,g.uniform(1.7,2.6),30+i,g.uniform(-.2,.2),1.1)
X,Z=np.meshgrid(np.linspace(-16,16,121),np.linspace(-15,-2.0,61),indexing='ij');X=X.ravel();Z=Z.ravel();dd=np.hypot(X/1.25,Z-1.2);y=-.35+.55*sm((dd-5.6)/2.0)+1.6*sm((dd-8)/7)*(.6+.8*fbm(np.c_[X*.3,X*0,Z*.3],3,5))+.10*fbm(np.c_[X,X*0,Z],3,6);v=np.c_[X,y,Z];put('mud',v,gridf(120,60,flip=True),v[:,[0,2]],lin('#3f6a3a')*(.8+.4*fbm(v*.9,3,7))[:,None])
# mud islets with glowing mushrooms
for c,r in(((-2.45,-.06,2.75),(.72,.16,.42)),((2.55,-.06,2.85),(.70,.16,.42)),((-3.3,-.05,-1.1),(.8,.18,.5)),((3.5,-.05,-.4),(.7,.18,.5))):rockblob(c,r,int(abs(c[0]*10)),sub=26,mat='mud',tint='#4f6a38',amp=.18)
OR='#ff9a3c'
for c,h,r,s,l,ry in(((-2.12,.05,2.62),.52,.235,1,8,30),((-1.85,.03,2.85),.26,.13,2,-10,10),((-2.45,.06,2.95),.22,.11,3,14,60),((2.18,.05,2.72),.48,.215,4,-8,20),((2.40,.05,3.0),.24,.12,5,10,0),((1.95,.03,3.0),.19,.09,6,-12,40),((-3.15,.1,-.95),.36,.17,7,10,0),((-2.95,.08,-1.15),.24,.11,8,-10,30),((3.35,.1,-.3),.34,.16,9,8,0),((3.6,.1,-.5),.24,.12,10,-8,0)):mushroom(c,h,r,OR,s,l,ry,'#ffd8a0')
# ---------------- lanterns hung from bent willow rods ----------------------------
LN=[]
def lantern(x,y,z,s):
    m=mark();v,f,uv,n=lathe(np.array([(.001,.20),(.022,.19),(.05,.155),(.115,.105),(.12,.092),(.10,.092),(.001,.095)]),24);put('metal',v,f,uv,lin('#5a5462'),n=n);v,f,uv,n=lathe(np.array([(.001,-.15),(.10,-.15),(.112,-.135),(.105,-.115),(.001,-.115)]),24);put('metal',v,f,uv,lin('#5a5462'),n=n)
    for i in range(6):a=i*math.pi/3;tube([(math.cos(a)*.094,-.12,math.sin(a)*.094),(math.cos(a)*.100,.095,math.sin(a)*.100)],.0075,6,False,'#4a4452','metal')
    v,f,uv,n=lathe(smoothprof([(.075,-.115),(.092,-.05),(.092,.03),(.080,.092)],20),28);put('glass',v,f,uv,None,n=n);ball('lamp',(0,-.030,0),(.040,.062,.040),'#ffc868',20,14);a=np.linspace(0,2*math.pi,24);tube(np.c_[np.cos(a)*.022,.218+np.sin(a)*.022,a*0],.005,6,True,'#5a5462','metal',up=(0,0,1));place(m,(x,y,z),np.eye(3),s);LN.append([x,y,z])
for bx,bz,x,y,z,s in((-3.05,.95,-2.22,1.62,1.05,1.25),(-3.35,.30,-2.62,2.08,.30,1.15),(3.35,.75,2.62,1.82,.95,1.25),(3.6,-.1,3.05,2.28,.15,1.1)):
    t=np.linspace(0,1,40);H=y+.62;p=np.c_[bx+(x-bx)*t**2.2,-.1+(H+.1)*np.sin(np.minimum(t*1.12,1)*math.pi/2)**.9-.22*np.clip(t-.72,0,1)**1.6*4,bz+(z-bz)*t**2];tube(p,.022*(1-.65*t),9,False,'#7a5a3a','wood',1.);e=p[-1];tube([e,(x,y+.23*s,z)],.004,5,False,'#c8b088','cloth');lantern(x,y,z,s)
print('LAMPS',np.round(LN,3).tolist(),'SMOKE',SM.round(3).tolist(),'CHAIR',CH.tolist())
wl=[onh(20,.68,.28)[0],onh(62,.66,.28)[0]]
save('marsh',[dict(group='A',type='SUN',loc=(-1.3,3.4,-3.2),to=(0,0,0),energy=.9,col=(.50,.66,1.),size=.25),dict(group='A',type='AREA',loc=(-1.,4.6,5.2),to=(0,.6,0),energy=170,col=(.36,.50,1.),size=5.)]
 +[dict(group='B',type='POINT',loc=tuple(p),energy=9,col=(1,.60,.24),size=.12) for p in wl]+[dict(group='B',type='POINT',loc=(x,y-.02,z),energy=11,col=(1,.62,.26),size=.05) for x,y,z in LN],{'mush':('B',2.6),'win':('B',3.2)},skip=['glass','lamp','dew'],world=(.020,.032,.070),albedo=dict(pad=.8,leafy=.8,straw=.8,wood=.55),aod=.5)
print(round(time.time()-t0,1),'s')
