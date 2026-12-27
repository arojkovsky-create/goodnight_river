"""The frog in a patched turtleneck: smooth wet skin, bulging eyes, vocal sac on its own bone. Sculpted sitting on a chair."""
from sculpt import *
from aqua_fish import vn,sm
from noise import fbm
import time
t0=time.time();EY=np.array([.158,1.492,.085]);ER=.092;MY=1.268
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.60,-.02),parent='root'),dict(name='spine',head=(0,.74,-.03),parent='hips'),dict(name='chest',head=(0,.92,-.02),parent='spine'),
 dict(name='neck',head=(0,1.08,-.01),parent='chest'),dict(name='head',head=(0,1.17,-.01),parent='neck'),dict(name='jaw',head=(0,MY+.02,-.13),parent='head'),dict(name='sac',head=(0,1.222,.085),parent='jaw')]
for s,S in((1,'L'),(-1,'R')):
    bones+=[dict(name='brow'+S,head=EY*[s,1,1]+[0,.06,.05],parent='head'),dict(name='arm'+S,head=(s*.185,.985,.0),parent='chest'),dict(name='fore'+S,head=(s*.40,.80,.06),parent='arm'+S),dict(name='hand'+S,head=(s*.52,.72,.30),parent='fore'+S),
      dict(name='thigh'+S,head=(s*.135,.60,.03),parent='hips'),dict(name='shin'+S,head=(s*.27,.60,.44),parent='thigh'+S),dict(name='foot'+S,head=(s*.31,.085,.50),parent='shin'+S)]
names=[b['name'] for b in bones];ix=names.index
b=Clay()
b.ell((0,.63,-.02),(.215,.175,.185),k=.08,bone='hips')
b.ell((0,.82,-.01),(.160,.18,.140),k=.08,bone='spine')
b.cone((0,.98,-.01),(0,1.16,.0),.085,.115,k=.08,bone='neck')
# head: wide and low, one big mouth
b.ell((0,1.300,.030),(.300,.165,.235),k=.06,bone='head')
b.ell((0,1.265,.125),(.235,.120,.180),k=.08,bone='head')
b.ell((0,1.205,.075),(.245,.085,.190),k=.05,bone='head')
b.ell((.150,1.440,.055),(.112,.100,.112),k=.060,bone='head',m=True)
b.ell(EY+[.006,.008,.028],(.099,.092,.092),k=.022,m=True,op=1)
b.ell((.050,1.372,.296),(.011,.009,.014),k=.012,m=True,op=1)
b.ell((0,MY-.012,.095),(.225,.026,.185),k=.015,op=1)
b.ell((0,MY,.10),(.420,.0085,.330),k=.006,op=1)
# legs
b.cone((.135,.60,.03),(.27,.605,.44),.118,.082,k=.07,bone='thighL',m=True)
b.cone((.27,.60,.44),(.30,.30,.44),.070,.066,k=.045,bone='shinL',m=True)
b.cone((.30,.30,.44),(.31,.10,.49),.062,.036,k=.05,bone='shinL',m=True)
b.ell((.315,.050,.53),(.052,.036,.085),k=.04,bone='footL',m=True)
for a in(-30,-9,12,34):
    q=math.radians(a);L=.215 if abs(a)<20 else .185;p=np.array([.315+math.sin(q)*.04,.036,.55]);e=np.array([.315+math.sin(q)*L,.022,.55+math.cos(q)*L])
    b.cone(p,e,.020,.0145,k=.018,bone='footL',m=True);b.ell(e,(.026,.017,.026),k=.014,bone='footL',m=True)
for a in(-20,1.5,23):
    q=math.radians(a);b.ell((.315+math.sin(q)*.095,.024,.55+math.cos(q)*.095),(.044,.0085,.072),k=.016,bone='footL',m=True,ry=a)
# arms (mostly under the sleeves)
b.cone((.185,.985,.0),(.40,.80,.06),.062,.050,k=.04,bone='armL',m=True)
b.cone((.40,.80,.06),(.52,.72,.30),.048,.037,k=.03,bone='foreL',m=True)
D=np.array([.12,-.08,.24]);D/=np.linalg.norm(D);Sd=np.cross([0,1,0],D);Sd/=np.linalg.norm(Sd);Hc=np.array([.52,.72,.30])
b.ell(Hc+D*.045,(.050,.030,.056),k=.03,bone='handL',m=True,ry=math.degrees(math.atan2(D[0],D[2])),rx=18)
for a,L in((-46,.105),(-14,.135),(14,.135),(44,.112)):
    q=math.radians(a);d=D*math.cos(q)+Sd*math.sin(q);p=Hc+D*.050+d*.02;e=Hc+D*.040+d*L+[0,-.012,0];b.cone(p,e,.0175,.0135,k=.014,bone='handL',m=True);b.ell(e,(.0225,.019,.0225),k=.010,bone='handL',m=True)
A,v,f,n=mesh(b,(-.75,-.02,-.30),(.75,1.66,.86),h=.0082,tris=40000)
a=attributes(b,A,v,f,n,bones,sig=.016,base='#ffffff',ao=.28)
W=a['W'];hd=sm((v[:,1]-1.10)/.07);rest=W.copy()
wj=sm((MY+.004-v[:,1])/.010)*sm((v[:,2]+.12)/.09)*(1-sm((MY-.050-v[:,1])/.070))*(v[:,1]>1.12);W[:,ix('jaw')]=0;W=W*(1-wj)[:,None];W[:,ix('jaw')]=wj
th=np.clip(1-(v[:,0]/.215)**2-((v[:,2]-.145)/.165)**2,0,1)**.55*sm((1.226-v[:,1])/.028)*(v[:,1]>1.09)*sm((.45-n[:,1])/.4);W=W*(1-th*.92)[:,None];W[:,ix('sac')]=th*.92;W/=W.sum(1,keepdims=True)
# skin colour: mossy top, cream belly and chin, freckles, blush
top=srgb('#5fae2e');dark=srgb('#2f7d24');lite=srgb('#a9d64a');cream=srgb('#f4ecae')
nz=fbm(v*7,3,5);C=top*(1-np.clip(.5+nz,0,1)[:,None]*.45)+lite*np.clip(.5+nz,0,1)[:,None]*.45
up=sm((n[:,1]+.1)/1.1)[:,None];C=C*(1-up*.25)+dark*up*.25
bel=np.maximum(sm((MY+.004-v[:,1])/.03)*(v[:,1]>1.02)*sm((n[:,2]*.7-n[:,1]*.8+.55)/.5),sm((v[:,2]*.0+n[:,2]-.25)/.5)*(v[:,1]<.95)*(np.abs(v[:,0])<.2)*(v[:,2]<.25));leg=(v[:,1]<.66)*sm((-n[:,1]-.35)/.5)*.7
bel=np.maximum(bel,leg)[:,None];C=C*(1-bel)+cream*bel
rg=np.random.default_rng(4);sp=np.zeros(len(v))
P=v[(n[:,1]>.35)&(v[:,1]>1.33)];P=P[rg.choice(len(P),46)];Q=v[(v[:,1]<.72)&(n[:,1]>-.1)&(np.abs(v[:,0])>.12)];Q=Q[rg.choice(len(Q),60)]
for p in np.r_[P,Q]:
    r=rg.uniform(.010,.027);d=np.linalg.norm(v-p,axis=1);sp=np.maximum(sp,1-sm((d-r*.75)/(r*.4)))
C=C*(1-sp[:,None]*.62)+srgb('#2a6b20')*sp[:,None]*.62;v=v+n*(sp*.0022)[:,None]
for s in(1,-1):
    d=np.linalg.norm((v-[s*.225,1.315,.175])/[.075,.050,.085],axis=1);k=(1-sm(d/1.15))[:,None]*.62*(v[:,1:2]>MY);C=C*(1-k)+srgb('#ff8060')*k
    d=np.linalg.norm(v-EY*[s,1,1],axis=1);k=(1-sm((d-.098)/.022))[:,None]*.5;C=C*(1-k)+srgb('#c8dc58')*k
mth=np.clip(1.5-np.linalg.norm((v-[0,MY-.012,.075])/[.215,.030,.175],axis=1),0,1)*sm((.30-v[:,2])/.05);
ln=np.exp(-((v[:,1]-MY)/.012)**2)*sm((v[:,2]+.02)/.1)*(1-mth)*.35;C*=(1-ln)[:,None]
# a smile lives in the shape itself: corners of the mouth curl up
def warp(p):
    k=np.exp(-((p[:,1]-MY)/.075)**2)*sm((p[:,2]+.05)/.12)*(p[:,1]>1.1);p=p.copy();p[:,1]+=k*(np.clip(np.abs(p[:,0])/.26,0,1.2)**2.2*.062-.012);return p
v=warp(v);n=vn(v,f)
g=Glb();g.skeleton(bones)
g.add('body',v,f,n,W=W,C=C,AO=a['AO'],FL=np.tile([0,-1,0.],(len(v),1)),F=np.zeros(len(v)),uv=np.zeros((len(v),2)),extra=np.c_[mth,sp,th,bel[:,0]])
# tongue
tc=Clay((0,MY-.030,.10));tc.ell((0,0,0),(.120,.016,.140),k=.02,bone='jaw').cone((0,.026,-.12),(0,.026,.12),.012,.004,k=.03,op=1)
A2,v2,f2,n2=mesh(tc,(-.16,MY-.07,-.08),(.16,MY+.02,.28),h=.007,tris=1600);g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#e0707a'),(len(v2),1)))
# ---------------- sweater ---------------------------------------------------
w=Clay()
w.ell((0,.735,-.015),(.243,.150,.212),k=.09,bone='spine');w.ell((0,.90,-.01),(.215,.170,.185),k=.10,bone='chest')
def ring(c,R,r,k,bone,N,ax=None,m=False,sq=1.):
    ax=np.array([0,1,0.]) if ax is None else np.array(ax,float)/np.linalg.norm(ax);u=np.cross(ax,[0,0,1.]) if abs(ax[2])<.9 else np.cross(ax,[1.,0,0]);u/=np.linalg.norm(u);t=np.cross(ax,u);q=[np.array(c)+(u*math.cos(x)+t*math.sin(x)*sq)*R for x in np.linspace(0,2*math.pi,N+1)]
    for i in range(N): w.cone(q[i],q[i+1],r,r,k=k,bone=bone,m=m)
ring((0,1.075,-.004),.128,.034,.03,'neck',14);ring((0,1.110,-.002),.133,.030,.012,'neck',14)
ring((0,.632,-.015),.205,.030,.03,'hips',16,sq=.86)
w.cone((.165,.985,.0),(.40,.80,.06),.098,.082,k=.05,bone='armL',m=True);w.cone((.40,.80,.06),(.488,.742,.236),.080,.066,k=.04,bone='foreL',m=True)
ring((.492,.739,.245),.046,.021,.02,'foreL',10,ax=(.12,-.08,.24),m=True)
A3,v3,f3,n3=mesh(w,(-.65,.55,-.32),(.65,1.20,.40),h=.0085,tris=26000);a3=attributes(w,A3,v3,f3,n3,bones,sig=.028,base='#d9b07c',ao=.30)
# knit coordinates: torso by angle+height, sleeves by their own axis (blended in the shader)
sl=np.zeros(len(v3));al=np.zeros(len(v3));ra=np.zeros((len(v3),2));ax_=np.abs(v3[:,0]);vm=np.c_[ax_,v3[:,1:]]
p0,p1,p2=np.array([.165,.985,0]),np.array([.40,.80,.06]),np.array([.50,.734,.26]);L1=np.linalg.norm(p1-p0)
for i,(P0,P1,o) in enumerate(((p0,p1,0),(p1,p2,L1))):
    d=P1-P0;L=np.linalg.norm(d);d/=L;t=(vm-P0)@d;r=vm-P0-t[:,None]*d;u=np.cross(d,[0,0,1.]);u/=np.linalg.norm(u);k=np.cross(d,u);m=np.ones(len(vm),bool) if i==0 else ((vm-P0)@d>0)&(vm[:,0]>.36);al[m]=o+t[m];ra[m]=np.c_[r[m]@u,r[m]@k]
sw=a3['W'][:,[ix('armL'),ix('armR'),ix('foreL'),ix('foreR')]].sum(1);rib=np.maximum(np.maximum(sm((v3[:,1]-1.045)/.02),sm((.662-v3[:,1])/.02)*(sw<.4)),sm((al-(L1+.165))/.015)*(sw>.5))
cc=a3['C']*(.86+.2*fbm(v3*5,2,9))[:,None]
g.add('sweater',v3,f3,n3,W=a3['W'],C=cc,AO=a3['AO'],FL=a3['FL'],F=np.full(len(v3),.55),uv=np.c_[al,rib],extra=np.c_[ra*8+4,sm((sw-.35)/.3),np.full(len(v3),0)])
e=warp(EY[None])[0]
json.dump(dict(eye=dict(c=EY.tolist(),r=ER)),open('../out/frog.json','w'));g.save('../out/frog.glb');print(len(v),len(f),len(v3),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
