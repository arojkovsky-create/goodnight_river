"""Blue-and-white porcelain painting, drawn stroke by stroke in code. x = round the jug (tiles), y = foot to lip.
usage: delft.py out.jpg"""
import numpy as np,math,sys
from PIL import Image,ImageDraw,ImageFilter
SS=2;W,H=2560,1408;im=Image.new('L',(W*SS,H*SS),0);dr=ImageDraw.Draw(im);wash=Image.new('L',(W,H),0);dw=ImageDraw.Draw(wash);g=np.random.default_rng(2)
def dot(x,y,r,v=255):
    for o in(-W,0,W):dr.ellipse([(x+o-r)*SS,(y-r)*SS,(x+o+r)*SS,(y+r)*SS],fill=v)
def stroke(P,w,v=235):   # brush: P points, w widths
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=int(d[-1]/1.6)+2;s=np.linspace(0,d[-1],n);x=np.interp(s,d,P[:,0]);y=np.interp(s,d,P[:,1]);r=np.interp(s,np.linspace(0,d[-1],len(w)),w)
    for a,b,c in zip(x,y,r):dot(a,b,max(c,.5),v)
def fill(P,v):
    for o in(-W,0,W):dw.polygon([(x+o,y) for x,y in P],fill=v)
def curve(f,n=60):t=np.linspace(0,1,n);return [f(q) for q in t]
def band(y,h,v=255):
    P=[(x,y+1.6*math.sin(x*2*math.pi/W*7)) for x in range(-20,W+40,20)];stroke(P,[h/2]*3,v)
def leaf(x,y,a,L,w,v=235,wa=120):
    c,s=math.cos(a),math.sin(a);T=lambda u,q:(x+u*c-q*s,y+u*s+q*c);t=np.linspace(0,1,26);up=[T(L*q,w*math.sin(math.pi*q**.8)+L*.12*q*q) for q in t];lo=[T(L*q,-w*math.sin(math.pi*q**.8)+L*.12*q*q) for q in t]
    fill(up+lo[::-1],wa);stroke(up,[1.2,4.2,1.2],v);stroke(lo,[1.2,2.2,1.0],v);stroke([T(L*q*.92,L*.12*q*q) for q in t],[2,1.3,.7],v)
def spiral(x,y,r,a0,turn,w=7,v=235):stroke(curve(lambda q:(x+r*(1-q)**.8*math.cos(a0+turn*q*5.6),y+r*(1-q)**.8*math.sin(a0+turn*q*5.6)),70),[w*.55,w,w*.7,w*.9],v)
def flower(x,y,R,n=8):
    for i in range(n):
        a=i*2*math.pi/n+.2;P=[(x+math.cos(a+.36*math.sin(q*2*math.pi))*R*(.30+.70*math.sin(q*math.pi)**.6),y+math.sin(a+.36*math.sin(q*2*math.pi))*R*(.30+.70*math.sin(q*math.pi)**.6)) for q in np.linspace(0,1,40)];fill(P,105);stroke(P,[2,4,2.4,4,2],240)
        for k in(-.12,0,.12):stroke([(x+math.cos(a+k)*R*.42,y+math.sin(a+k)*R*.42),(x+math.cos(a+k)*R*.72,y+math.sin(a+k)*R*.72)],[2.2,.7],215)
    dot(x,y,R*.27,250);
    for i in range(8):dot(x+math.cos(i*.785)*R*.15,y+math.sin(i*.785)*R*.15,R*.035,20)
def petals(y0,h,n,up=1):
    w=W/n
    for i in range(n):
        x=(i+.5)*w;o=[(x+w*.47*math.copysign(1,q-.5)*(1-abs(1-2*abs(q-.5))**2.6),y0+up*h*(1-2*abs(q-.5))**.72) for q in np.linspace(0,1,50)];fill(o,130);stroke(o,[3.4,5,6.5,5,3.4],245)
        q=[(x+w*.27*math.copysign(1,z-.5)*(1-abs(1-2*abs(z-.5))**2.4),y0+up*h*.70*(1-2*abs(z-.5))**.72) for z in np.linspace(0,1,40)];stroke(q,[2.5,3.4,2.5],235);dot(x,y0+up*h*.30,w*.075,250);dot(x,y0+up*h*.48,w*.045,250)
        dot(x+w/2,y0+up*h*.80,w*.06,240);dot(x+w/2,y0+up*h*.98,w*.035,240)
# foot
band(30,26);band(62,6);petals(76,120,22);band(222,6);band(240,16);band(258,5)
# belly: a running vine with flowers in its bends
y0,A,n=590,150,6;f=lambda x:y0+A*math.sin(x*2*math.pi*n/2/W)
stroke([(x,f(x)) for x in range(-10,W+20,8)],[5.5]*2,240)
for i in range(n):
    L=W/n;x=(i+.5)*L;s=1 if i%2==0 else -1;flower(x,y0-s*62,118);
    for q,r,sg in((-.40,58,1),(.40,58,-1)):xx=x+q*L;spiral(xx,f(xx)+s*88*(1 if abs(q)<.5 else -1),r,-s*1.57,sg*s,8)
    for q,a,l in((-.30,2.5,120),(-.18,1.9,96),(.18,1.24,96),(.30,.65,120),(-.05,1.75,105),(.06,1.35,105)):xx=x+q*L;leaf(xx,f(xx),s*a,l,20)
    for q,a,l in((-.47,2.3,120),(.47,.85,120),(-.40,-2.2,92),(.40,-.9,92)):xx=x+q*L;leaf(xx,f(xx),s*a,l,21)
    for q in np.linspace(-.42,.42,12):dot(x+q*L,y0+s*(238+18*math.cos(q*30)),5.5+2*math.cos(q*15),225)
band(322,5);band(338,12)
for i in range(64):x=(i+.5)*W/64;stroke(curve(lambda q:(x-W/128+q*W/64,300-26*math.sin(q*math.pi)),24),[2.2,4,2.2],235);dot(x,290,4)
band(852,5);band(868,14);band(886,5)
# shoulder and neck
petals(1030,126,18,-1);band(1046,6);band(1064,16);
for i in range(30):x=(i+.5)*W/30;leaf(x-24,1112,-.55,66,13);leaf(x-24,1112,.55,66,13);dot(x+48,1112,6)
band(1160,14);band(1178,5);petals(1192,120,20);band(1336,5);band(1362,30)
ink=np.asarray(im.resize((W,H),Image.LANCZOS),float)/255
big=Image.fromarray((np.clip(g.normal(.5,.33,(H//32+2,W//32)),0,1)*255).astype(np.uint8)).resize((W,H),Image.BICUBIC);big=np.asarray(big.filter(ImageFilter.GaussianBlur(9)),float)/255
wa=np.asarray(wash.filter(ImageFilter.GaussianBlur(2.2)),float)/255*(.55+.7*big);ink=np.clip(ink*(.74+.42*big),0,1);bl=np.asarray(Image.fromarray((ink*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)),float)/255
white=np.array([238,243,248.])*(1-.035*big[...,None]);mid=np.array([112,152,214.]);dark=np.array([22,58,150.])
o=white*(1-.16*bl[...,None])+np.array([150,180,225.])*.16*bl[...,None];o=o*(1-wa[...,None])+mid*wa[...,None];o=o*(1-ink[...,None])+dark*ink[...,None];Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save(sys.argv[1],quality=80)
