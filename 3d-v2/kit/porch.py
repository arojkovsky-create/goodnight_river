"""The cat's porch: clapboard wall, blue door with a lit window, roses, rocking chair, lantern, garden."""
from setkit import *
rg=np.random.default_rng(11)
WZ=-1.55; XC=1.05           # wall plane, wall corner
WHT='#cfc6cf'
# ---- floor boards run towards the viewer
x=-4.2;i=0
while x<3.45:
    w=rg.uniform(.23,.27);board((x+w/2,-.035,.30),3.86,w-.012,.07,R=rot(0,90,0),c=float(rg.uniform(.74,1.05)),seed=i,r=.010,nx=84,wear=.003);x+=w;i+=1
board((-.4,-.13,2.24),7.7,.05,.20,c=.8,seed=50,nx=30); board((-.4,-.34,2.18),7.7,.04,.22,c=.55,seed=51,nx=30)
# steps on the right front
for k,(y,z) in enumerate(((-.24,2.55),(-.47,2.9))):
    board((2.15,y,z),1.9,.40,.06,c=.9-.08*k,seed=60+k,nx=16); board((2.15,y-.13,z-.17),1.86,.03,.20,c=.55,seed=63+k,nx=16)
# ---- clapboards, each leaning out a little
DX0,DX1,DH=-2.42,-.98,2.95
rows=int(4.3/.225)
for r in range(rows):
    y=.10+r*.225
    for (a,bb) in (((-4.6,DX0-.12),(DX1+.12,XC)) if y<DH+.1 else ((-4.6,XC),)):
        n=int(max(6,(bb-a)*13));board(((a+bb)/2,y,WZ+.012),bb-a,.040,.245,R=rot(6,0,0),mat='wood',c=np.array([1.,.93,.86])*float(rg.uniform(.95,1.22)),seed=100+r*2+(a>-3),r=.008,nx=n,wear=.004)
# corner board, door frame, threshold
P='paint'
beam((XC+.03,0,WZ+.03),(XC+.03,4.3,WZ+.03),.15,.12,mat=P,c=WHT,seed=1,nx=34)
for x_ in(DX0-.06,DX1+.06): beam((x_,0,WZ+.05),(x_,DH+.02,WZ+.05),.14,.10,mat=P,c=WHT,seed=2,nx=26)
beam((DX0-.22,DH+.09,WZ+.055),(DX1+.22,DH+.09,WZ+.055),.12,.17,mat=P,c=WHT,seed=3,nx=16);beam((DX0-.27,DH+.20,WZ+.08),(DX1+.27,DH+.20,WZ+.08),.20,.05,mat=P,c=WHT,seed=4,nx=16)
board(((DX0+DX1)/2,.02,WZ+.13),1.56,.26,.05,c=.72,seed=5)
# ---- door: stiles, rails, bevelled panels, round-headed lit window
BL='#3f6f9e';W=DX1-DX0;cx=(DX0+DX1)/2;dz=WZ+.0
def dbox(x0,x1,y0,y1,z,t,c=BL,s=0,r=.014): board((cx+(x0+x1)/2,(y0+y1)/2,dz+z),x1-x0,y1-y0,t,R=rot(90,0,0),mat=P,c=c,seed=s,r=r,nx=max(4,int((x1-x0)/.06)),wear=.002)
h=W/2
dbox(-h,-h+.19,0.03,DH,.02,.09,s=11);dbox(h-.19,h,.03,DH,.02,.09,s=12)
for y0,y1,s in((.03,.30,13),(1.02,1.18,14),(1.58,1.76,15),(DH-.18,DH,16)): dbox(-h+.17,h-.17,y0,y1,.018,.085,s=s)
for y0,y1 in((.30,1.02),(1.18,1.58)):
    dbox(-h+.18,h-.18,y0-.01,y1+.01,-.012,.05,c='#33608c',s=18);dbox(-h+.27,h-.27,y0+.08,y1-.08,.016,.05,c='#4a7dae',s=19,r=.022)
# window in the upper part: four panes of warm glass
gx,gy0,gy1=h-.19,1.76,DH-.18
a=np.linspace(-gx,gx,19);bb=np.linspace(gy0,gy1,19);A_,B_=np.meshgrid(a,bb,indexing='ij');v=np.c_[cx+A_.ravel(),B_.ravel(),np.full(A_.size,dz+.0)];put('glow',v,orient(v,gridf(18,18),np.array([cx,2,dz-1])),np.c_[A_.ravel()/gx,(B_.ravel()-gy0)/(gy1-gy0)*2-1])
dbox(-.025,.025,gy0,gy1,.022,.05,s=21);dbox(-gx,gx,(gy0+gy1)/2-.025,(gy0+gy1)/2+.025,.022,.05,s=22)
# little curtains behind the frame
for s in(-1,1):
    u=np.linspace(0,1,34);t=np.linspace(0,1,16);U_,T_=np.meshgrid(u,t,indexing='ij');U_=U_.ravel();T_=T_.ravel();wd=(.30-.16*np.sin(np.clip(T_*1.25,0,1)*math.pi)**1.5*.9);v=np.c_[cx+s*(gx-U_*wd),gy1-T_*(gy1-gy0),dz+.012+.012*np.sin(U_*26)];put('cloth',v,orient(v,gridf(33,15),np.array([cx,2.3,dz-2])),np.c_[U_,T_],lin('#f3d9c0'))
# brass knob and plate
board((cx+h-.095,1.30,dz+.072),.30,.085,.016,R=rot(90,0,0)@rot(0,90,0),mat='brass',c='#c8963e',seed=1,wear=0)
v,f,uv,n=lathe(smoothprof([(.001,.115),(.035,.108),(.050,.080),(.040,.050),(.018,.036),(.020,.0)],40),32,(0,0,0),rot(90,0,0));put('brass',v+np.array([cx+h-.095,1.36,dz+.075]),f,uv,lin('#d7a548'),n=n)
v,f,nn,uv=sphere((cx+h-.095,1.215,dz+.083),(.010,.018,.004),12,8);put('brass',v,f,uv,lin('#1a1208'))
# ---- eave: beam and rafters above
beam((XC-.0,3.42,WZ+.05),(3.40,3.42,WZ+.05),.13,.16,mat=P,c=WHT,seed=31,nx=20);beam((-4.6,3.42,2.05),(3.45,3.42,2.05),.13,.16,mat=P,c=WHT,seed=32,nx=40)
for k,x_ in enumerate(np.arange(-3.9,3.5,.82)): beam((x_,3.55,-1.6),(x_,3.55,2.3),.07,.13,c=.55,seed=33+k,nx=20)
for k in range(17): board((-.5,3.64,-1.55+k*.235),7.9,.23,.03,c=float(rg.uniform(.40,.55)),seed=70+k,nx=20)
# ---- posts and railing
PX=3.30
for (px,pz) in((PX,WZ+.05),(PX,2.05)):
    beam((px,-.0,pz),(px,3.42,pz),.15,.15,mat=P,c=WHT,seed=41,nx=40);beam((px,.0,pz),(px,.16,pz),.20,.20,mat=P,c=WHT,seed=42,nx=4);beam((px,3.22,pz),(px,3.32,pz),.21,.21,mat=P,c=WHT,seed=43,nx=4)
def rail(a,b,n):
    a=np.array(a,float);b=np.array(b,float);beam(a+[0,1.02,0],b+[0,1.02,0],.17,.055,mat=P,c=WHT,seed=44,nx=24);beam(a+[0,.94,0],b+[0,.94,0],.07,.07,mat=P,c=WHT,seed=45,nx=20);beam(a+[0,.14,0],b+[0,.14,0],.07,.08,mat=P,c=WHT,seed=46,nx=20)
    for i in range(n):
        p=a+(b-a)*(i+.5)/n;pr=smoothprof([(.026,.16),(.026,.24),(.036,.27),(.024,.31),(.036,.46),(.028,.66),(.021,.80),(.036,.84),(.026,.87),(.026,.92)],36);v,f,uv,nn=lathe(pr,14,p);put(P,v,f,uv,lin(WHT),n=nn)
rail((XC+.1,0,WZ+.05),(PX-.08,0,WZ+.05),10); rail((PX,0,WZ+.13),(PX,0,.55),9); beam((PX,0,.55),(PX,1.14,.55),.13,.13,mat=P,c=WHT,seed=47,nx=12)
v,f,nn,uv=sphere((PX,1.21,.55),.085,24,16);put(P,v,f,uv,lin(WHT),n=nn)
# ---- lantern on the railing
LC=np.array([PX-.01,1.052,-.62])
def lat(pr,mat,col,n=50,seg=40,c=LC,x=None): v,f,uv,nn=lathe(smoothprof(pr,n),seg,c);put(mat,v,f,uv,lin(col),n=nn)
lat([(.001,0),(.13,.0),(.140,.012),(.137,.03),(.125,.042),(.118,.085),(.10,.11),(.06,.118),(.055,.135),(.075,.14),(.075,.152),(.03,.156)],'brass','#a5672f')
lat([(.066,.152),(.098,.19),(.112,.25),(.100,.31),(.076,.35),(.070,.362)],'glass','#ffffff')
lat([(.074,.358),(.082,.362),(.080,.385),(.060,.395),(.062,.430),(.088,.436),(.090,.448),(.05,.478),(.022,.49),(.020,.505),(.001,.51)],'brass','#a5672f')
for s in(-1,1):
    p=spline([(s*.105,.05,0),(s*.165,.09,0),(s*.172,.22,0),(s*.158,.36,0),(s*.085,.425,0)],40)+LC;tube(p,.0125,10,False,'#a5672f','brass')
for a in(0,90): 
    for s in(-1,1): q=np.linspace(-1,1,26);r_=.117*np.sqrt(1-(q*.42)**2);an=np.radians(a+45)+s*q*.75;tube(np.c_[LC[0]+np.cos(an)*r_,LC[1]+.255+q*.082,LC[2]+np.sin(an)*r_],.0042,6,False,'#a5672f','brass');tube(np.c_[LC[0]-np.cos(an)*r_,LC[1]+.255+q*.082,LC[2]-np.sin(an)*r_],.0042,6,False,'#a5672f','brass')
p=spline([(-.166,.20,0),(-.19,.42,.01),(-.10,.62,.02),(0,.665,.02),(.10,.62,.02),(.19,.42,.01),(.166,.20,0)],60)+LC;tube(p,.0065,8,False,'#8a5a30','brass')
# ---- rocking chair
CR=rot(0,-34,0);CC=np.array([1.88,0,-.52]);ch=lambda *p:CC+CR@np.array(p,float);WD=np.array([1,.74,.50])*.88
def rod(P_,r,seed=0,seg=12): 
    p=spline(P_,34);tube(np.array([ch(*q) for q in p]),r,seg,False,WD*float(rg.uniform(.85,1.08)),'wood',.8)
for s in(-1,1):
    a=np.linspace(-1,1,40);tube(np.array([ch(s*.36,.055+.16*t*t+.045,.02+t*.72) for t in a]),.030*(1-.35*np.abs(a)**3),12,False,WD*.85,'wood',.8)
    turned=lambda n=34:.026*(1+.30*np.sin(np.linspace(0,math.pi*3,n))**2)
    rod([(s*.36,.11,.33),(s*.345,.32,.31),(s*.33,.56,.29)],turned());rod([(s*.36,.11,-.27),(s*.34,.32,-.26),(s*.32,.56,-.25)],turned())
    rod([(s*.32,.60,-.28),(s*.325,1.05,-.40),(s*.34,1.52,-.56)],turned());v,f,nn,uv=sphere(ch(s*.342,1.56,-.572),(.040,.045,.040),20,14);put('wood',v,f,uv,WD,n=nn)
    rod([(s*.35,.60,.24),(s*.375,.74,.24),(s*.38,.865,.23)],.021);p=spline([(s*.34,.905,-.36),(s*.385,.90,-.10),(s*.395,.885,.18),(s*.39,.865,.34)],30);tube(np.array([ch(*q) for q in p]),np.r_[np.linspace(.022,.036,22),np.linspace(.038,.030,8)],12,False,WD,'wood',.8)
    rod([(s*.352,.30,.31),(s*.352,.29,0),(s*.35,.30,-.26)],.016)
rod([(-.35,.36,.315),(0,.35,.32),(.35,.36,.315)],.018)
# seat with a soft dish
k=26;a,b=np.meshgrid(np.linspace(-1,1,k+1),np.linspace(-1,1,k+1),indexing='ij');a=a.ravel();b=b.ravel()
for sd in(1,-1):
    sx=np.sign(a)*np.abs(a)**.9*(.40-.02*b**2);sz=b*.36;e=(1-np.abs(a)**8)*(1-np.abs(b)**8);v=np.c_[sx,.60+sd*.026*e.clip(0)**.4-(sd>0)*.022*np.exp(-(a*a*2+b*b*2)),sz];v=v@CR.T+CC;put('wood',v,gridf(k,k,flip=sd>0),np.c_[a*.4,b*.4],WD)
# back: curved top rail + five spindles
for x_ in np.linspace(-.22,.22,5): rod([(x_*.95,.62,-.29),(x_,1.0,-.42),(x_*1.08,1.36,-.53)],turned()*.62)
t=np.linspace(-1,1,31)
q=np.linspace(0,2*math.pi,25);V=[]
for tt in t:
    H_=.115+.035*(1-tt*tt);c0=np.array([tt*.335,1.44+.045*(1-tt*tt),-.545-.035*(1-tt*tt)])
    for a_ in q: V.append(ch(*(c0+np.array([0,math.sin(a_)*H_*(1 if math.sin(a_)>0 else .8),math.cos(a_)*.020-math.sin(a_)*.03]))))
V=np.array(V);put('wood',V,orient(V,gridf(30,24),ch(0,1.44,-.56)),np.c_[np.repeat(t*.4,25),np.tile(q*.05,31)],WD*1.05)
# ---- patchwork quilt draped over the back, the seat and the front edge
PX_,PL=5,8;nu,nv=PX_*14,PL*14
path=spline([(0,1.18,-.66),(0,1.50,-.655),(0,1.60,-.57),(0,1.48,-.475),(0,1.0,-.355),(0,.72,-.22),(0,.665,-.02),(0,.67,.24),(0,.60,.405),(0,.40,.44),(0,.26,.45)],nv+1)
a,b=np.meshgrid(np.linspace(-1,1,nu+1),np.arange(nv+1),indexing='ij');a=a.ravel();b=b.ravel();T_=np.gradient(path,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);Nn=np.cross(T_,[1,0,0])
if Nn[nv//2,1]<0:Nn=-Nn
puff=(np.abs(np.sin((a+1)/2*PX_*math.pi))*np.abs(np.sin(b/nv*PL*math.pi)))**.4;hw=.30+.10*np.sin(b/nv*3+.4);off=.018+.028*puff+.022*fbm(np.c_[a*2,b/nv*7,a*0],3,5);dx=.07*(b/nv-.4)
v=np.c_[a*hw+dx,path[b,1],path[b,2]]+Nn[b]*off[:,None];wr=np.clip((b/nv-.80)*5,0,1);v[:,2]+=wr*.045*np.sin(a*7+1);v[:,1]+=-wr*.05*a
v2=v-Nn[b]*.022;w1=v@CR.T+CC;w2=v2@CR.T+CC;uvq=np.c_[(a+1)/2*PX_/6+.17,b/nv*PL/6];f=gridf(nu,nv);nq=vn(w1,f)
if (nq*(Nn[b]@CR.T)).sum()<0:f=f[:,::-1]
put('quilt',w1,f,uvq,np.ones((len(w1),3))*(.45+.55*np.clip(puff*1.5,0,1))[:,None]);put('quilt',w2,f[:,::-1],uvq,np.ones(3)*.5)
idx=lambda i,j:i*(nv+1)+j;ed=[idx(i,0) for i in range(nu+1)]+[idx(nu,j) for j in range(nv+1)]+[idx(i,nv) for i in range(nu,-1,-1)]+[idx(0,j) for j in range(nv,-1,-1)];pe=((w1+w2)/2)[ed][::2];tube(pe,.017,8,True,'#b5626f')
# ---- the cat's cushion: flowered, piped, with tassels
CU=np.array([-.72,.155,.42]);RC=rot(0,14,0);pillow(CU,(.80,.19,.70),RC,'#ffffff',4,mat='print',k=64,uvs=1.6,pipe='#caa050')
for sx in(-1,1):
    for sz in(-1,1):
        p0=CU+RC@np.array([sx*.80,-.02,sz*.70]);d=RC@np.array([sx,0,sz])*.72;v,f,nn,uv=sphere(p0+d*.045,(.030,.030,.030),16,12);put('cloth',v,f,uv,lin('#d3a94e'),n=nn)
        for q_ in range(26):
            a_=q_*2.4;r_=.030*math.sqrt(q_/26);o=np.array([math.cos(a_)*r_,math.sin(a_)*r_*.8,-math.cos(a_)*r_*sx*sz]);e=p0+d*rg.uniform(.20,.24)+o*1.7;e[1]=max(.012,e[1]-.10);tube(spline([p0+d*.06+o*.5,p0+d*.13+o*1.2-[0,.035,0],e],9),.0055,5,False,'#d8b25c','cloth')
# ---- saucer of milk, on the boards
SA=np.array([.62,0,1.18])
lat([(.001,.012),(.10,.010),(.125,.0),(.14,.004),(.15,.022),(.215,.052),(.262,.070),(.268,.078),(.258,.079),(.205,.062),(.155,.036),(.001,.028)],'china','#e9eef6',n=70,seg=64,c=SA)
M['china'][-1]['c'][:]=np.where((np.abs(np.hypot(M['china'][-1]['v'][:,0]-SA[0],M['china'][-1]['v'][:,2]-SA[2])-.246)<.012)[:,None],lin('#3f6fb4'),lin('#eef2f8'))
lat([(.001,.052),(.12,.052),(.176,.0535),(.186,.0520),(.184,.047)],'milk','#fffaf0',n=30,seg=56,c=SA)
# ---- stone path, ground and garden beyond
N_=120;X,Z=np.meshgrid(np.linspace(-7,11,N_+1),np.linspace(-15,6,N_+1),indexing='ij');xz=np.c_[X.ravel(),X.ravel()*0,Z.ravel()]
def gy(x,z): x=np.atleast_1d(np.asarray(x,float));z=np.atleast_1d(np.asarray(z,float));P_=np.c_[x,x*0,z];return -.62+.10*fbm(P_*.5,3,3)+.9*np.clip((-z-4)/9,0,1)**1.4
y=gy(xz[:,0],xz[:,2]);v=np.c_[xz[:,0],y,xz[:,2]];und=(v[:,0]<3.2)&(v[:,2]>-1.5)&(v[:,2]<2.1);put('soil',v,gridf(N_,N_,flip=True),np.c_[v[:,0]/2.6,v[:,2]/2.6],lin('#7f8a5a'),fur=np.where(und,0,np.clip(1.2-np.abs(v[:,2])*.06,.3,1)))
for c,r,n,ls,ro in(((1.9,.0,-2.75),(.95,.95,.55),520,.17,7),((3.2,.1,-2.9),(1.0,1.15,.6),560,.17,8),((4.45,.0,-1.5),(.85,1.0,.8),520,.17,8),((4.55,-.2,.3),(.75,.8,.8),420,.17,7),((.9,-.1,-3.6),(1.0,1.0,.6),260,.20,3)): bush(c,r,rg,n,ls,roses=ro,rs=.15,rcol=('#a32a48','#ef94a0') if ro%2 else ('#8f2140','#e87a8c'))
for i,(x_,z_,s) in enumerate(((5.8,-4.5,1.6),(3.2,-5.4,1.4),(.9,-6.3,1.7),(7.8,-6.8,2.1),(4.9,-8.2,1.9),(2.0,-9.2,2.1),(-1,-8.,1.8),(9.5,-10,2.6),(6.6,-11.5,2.5))): bush((x_,float(gy(x_,z_)[0])+s*.35,z_),(s*1.05,s*.72,s*.7),rg,620,.19*s**.5,cols=['#2c5a48','#35684c','#264d4a','#3e7350'])
# front corners: rose bushes that frame the picture
bush((-1.98,.30,2.50),(.56,.72,.40),rg,820,.105,roses=15,rs=.115);bush((-1.52,-.02,2.95),(.42,.50,.30),rg,460,.10,roses=8,rs=.105,rcol=('#a32a48','#ef94a0'));bush((2.62,.16,2.66),(.46,.56,.34),rg,560,.10,roses=9,rs=.11)
# climbing roses: up the corner, along the eave, round the post
f3=np.array([.25,.15,1.])
vine([(.62,.0,-1.42),(.86,.5,-1.44),(.70,1.05,-1.43),(.98,1.6,-1.42),(.74,2.2,-1.42),(.90,2.8,-1.41),(.80,3.35,-1.38)],rg,.024,58,.17,(.10,.22,.33,.45,.57,.70,.83,.95),.150,f3,90)
vine([(1.02,-.1,-1.40),(1.10,.6,-1.38),(.94,1.25,-1.40),(1.16,1.9,-1.38),(1.0,2.6,-1.38),(1.25,3.2,-1.35),(1.7,3.30,-1.33)],rg,.020,54,.17,(.16,.29,.40,.52,.65,.78,.92),.145,f3,90)
vine([(.80,3.1,-1.38),(.2,3.28,-1.36),(-.4,3.20,-1.36),(-1.1,3.36,-1.34),(-1.9,3.30,-1.34),(-2.8,3.38,-1.34)],rg,.018,60,.16,(.12,.27,.42,.57,.74,.9),.14,(0,-.2,1),80,cols=('#a32a48','#ef94a0'))
for x_,l in((.35,.55),(-.25,.35),(1.5,.7),(1.95,.42),(2.55,.55)): vine([(x_,3.30,-1.34),(x_+.05,3.30-l*.5,-1.28),(x_-.04,3.30-l,-1.26)],rg,.009,int(12+l*16),.14,(.8,) if l>.5 else (),.12,(0,0,1),30)
vine([(1.3,3.32,-1.33),(2.1,3.36,-1.32),(2.8,3.28,-1.32),(3.35,3.34,-1.32)],rg,.016,38,.16,(.25,.55,.85),.13,(0,-.2,1),60)
an=np.linspace(0,math.pi*5.2,90);vine(np.c_[PX+np.cos(an)*.115,.0+an/an[-1]*3.2,WZ+.05+np.sin(an)*.115],rg,.014,52,.15,(.18,.36,.55,.72,.90),.13,None,120,cols=('#a32a48','#ef94a0'))
vine([(1.4,.0,-1.38),(1.62,.45,-1.40),(1.5,.9,-1.38),(1.9,1.10,-1.36),(2.1,1.02,-1.34)],rg,.012,24,.13,(.4,.78),.11,f3,50)
save('../out/porch.pkl',lantern=(LC+[0,.255,0]).tolist(),world=((.16,.28,.95),.55),
 cool=[('SUN',(4,6,-6),.9,(.45,.62,1.),.15,(0,0,0)),('AREA',(-1,3.0,6.5),60,(.50,.55,1.),4.,(0,1,0))],
 warm=[('AREA',(cx,2.32,dz+.10),26,(1,.62,.26),.8,(cx,1.2,3)),('POINT',(cx,2.3,dz+.35),6,(1,.60,.25),.25),('POINT',tuple(LC+[0,.255,.0]),170,(1,.56,.21),.07)],
hide=['glass','glow'],alb=dict(wood=.38,quilt=.5,print=.7,paint=.8,leaf=.8,petal=.8,soil=.4),extra=['petal'],ao=.7,nobake=dict(leaf=(.10,.15,.36),petal=(.12,.15,.34)))
