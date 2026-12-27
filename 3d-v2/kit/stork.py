from sculpt import *
from birdkit import neck
import sys,time
from scipy.spatial import cKDTree
t0=time.time(); Q=float(sys.argv[1]) if len(sys.argv)>1 else 1
H=np.array([0,1.80,.325]); NK=[(0,1.225,.185),(0,1.35,.262),(0,1.47,.285),(0,1.59,.278),(0,1.70,.282)]
bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.98,-.12),parent='root'),dict(name='spine',head=(0,1.03,-.05),parent='hips'),dict(name='chest',head=(0,1.10,.05),parent='spine'),
 dict(name='tail',head=(0,.95,-.40),parent='hips')]
for i,p in enumerate(NK): bones.append(dict(name=f'n{i+1}',head=p,parent='chest'))
bones+=[dict(name='head',head=(0,1.765,.292),parent='chest'),dict(name='jaw',head=H+[0,-.028,.055],parent='head')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='thigh'+S,head=(s*.10,.93,-.05),parent='hips'),dict(name='shin'+S,head=(s*.105,.50,-.095),parent='thigh'+S),dict(name='foot'+S,head=(s*.105,.060,-.03),parent='shin'+S),dict(name='toes'+S,head=(s*.105,.030,.0),parent='foot'+S)]
b=Clay(); BK=(0,-.25,-1)
b.ell((0,1.035,-.10),(.215,.215,.385),k=.12,bone='spine',rx=-20,flow=BK)
b.ell((0,.985,-.20),(.180,.170,.26),k=.12,bone='hips',rx=-14,flow=BK)
b.ell((0,1.115,.085),(.188,.205,.185),k=.12,bone='chest',flow=(0,-.8,-.6))
b.ell((0,1.115,-.13),(.165,.165,.31),k=.10,bone='spine',rx=-22,flow=BK)
b.cone((0,.955,-.36),(0,.925,-.53),.125,.055,k=.10,bone='tail',flow=(0,-.15,-1))
neck(b,[(0,1.15,.13)]+NK+[H+[0,-.02,-.02]],[.165,.128,.098,.080,.071,.068,.078],[('chest',0),('n1',.10),('n2',.28),('n3',.45),('n4',.62),('n5',.80)])
b.cone((.098,.95,-.05),(.105,.73,-.072),.112,.046,k=.07,bone='thighL',m=True,flow=(0,-1,-.1))
q=lambda f,*a,**k:b.p.extend(getattr(Clay(H),f)(*a,**k).p)
q('ell',(0,.012,-.012),(.108,.104,.128),k=.06,bone='head',flow=(0,.1,-1),fur=.45)
q('ell',(.052,-.022,.010),(.066,.064,.085),k=.05,bone='head',m=True,flow=(.2,-.4,-1),fur=.45)
q('cone',(0,-.004,.06),(0,-.014,.135),.074,.046,k=.05,bone='head',flow=(0,.2,-1),fur=.2)
E=np.array([.0765,.026,.048]); ER=.0355
q('ell',E+[.012,0,.004],(.034,.037,.038),k=.022,m=True,op=1)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
P(E+[.008,-.002,.012],(.040,.040,.058),col='#2a2024',fur=.0,soft=.22,m=True)
P((0,-.010,.140),(.070,.060,.030),col='#7c2018',fur=.0,soft=.4)
b.paint((0,1.24,.36),(.13,.17,.14),fur=1.35,soft=1.0)
b.paint((0,1.02,-.05),(.3,.12,.4),col='#e6ddd0',soft=.6,amt=.5)
A,v,f,n=mesh(b,(-.34,.60,-.68),(.34,2.02,.58),h=.0075/Q**.5,tris=int(24000*Q))
a=attributes(b,A,v,f,n,bones,sig=.022,base='#f1ece2',smooth=9,ao=.22);a['F']=np.where(a['F']<.12,a['F'],lap(f,len(v),a['F'],10))
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
# --- bill: a long dagger with a real mouth line
up=Clay(H); up.cone((0,.004,.085),(0,-.030,.36),.054,.030,k=.03,bone='head',col='#d8341c').cone((0,-.030,.36),(0,-.074,.640),.030,.0075,k=.03,bone='head',col='#e0452a')
up.ell((0,-.092,.36),(.10,.062,.40),k=.006,op=1,rx=7.6)
up.ell((.040,.022,.165),(.012,.0045,.024),k=.006,op=1,m=True,rx=8)
up.paint((0,-.07,.62),(.05,.05,.10),col='#b3240f',soft=.7).paint((0,.0,.09),(.08,.07,.05),col='#7e1c14',soft=.6)
A2,v2,f2,n2=mesh(up,H+[-.08,-.12,.02],H+[.08,.08,.67],h=.0042,tris=5200); a2=attributes(up,A2,v2,f2,n2,bones,smooth=0,base='#d8341c'); g.add('billU',v2,f2,n2,bone='head',C=a2['C'],AO=a2['AO'])
lo=Clay(H); lo.cone((0,-.030,.075),(0,-.052,.36),.042,.024,k=.03,bone='jaw',col='#c92f1a').cone((0,-.052,.36),(0,-.080,.625),.024,.0065,k=.03,bone='jaw',col='#d23c24')
lo.ell((0,.028,.36),(.10,.062,.40),k=.005,op=1,rx=7.2)
lo.ell((0,-.026,.28),(.019,.012,.17),k=.008,op=1,rx=5)
lo.paint((0,-.034,.28),(.022,.013,.2),col='#8c2a2a',soft=.3,rx=5).paint((0,-.03,.07),(.08,.07,.05),col='#7e1c14',soft=.6)
A2,v2,f2,n2=mesh(lo,H+[-.07,-.13,.01],H+[.07,.05,.66],h=.0042,tris=4200); a2=attributes(lo,A2,v2,f2,n2,bones,smooth=0,base='#c92f1a'); g.add('billL',v2,f2,n2,bone='jaw',C=a2['C'],AO=a2['AO'])
# --- legs: scaly red, knobbly heel, four toes
l=Clay(); RED='#cf3a22'
l.cone((.105,.84,-.062),(.105,.50,-.095),.024,.0205,k=.02,bone='thighL',col=RED,m=True)
l.ell((.105,.50,-.092),(.029,.044,.031),k=.03,bone='shinL',col='#b52c1a',m=True)
l.cone((.105,.50,-.095),(.105,.060,-.03),.0205,.0185,k=.02,bone='shinL',col=RED,m=True)
l.ell((.105,.052,-.026),(.028,.030,.032),k=.025,bone='footL',col='#b52c1a',m=True)
for x,z,w in ((-.075,.125,.0145),(.004,.155,.0155),(.082,.120,.0145)):
    l.cone((.105,.034,-.012),(.105+x*.5,.026,z*.5),.0195,w,k=.016,bone='toesL',col=RED,m=True).cone((.105+x*.5,.026,z*.5),(.105+x,.017,z),w*1.12,.0105,k=.010,bone='toesL',col=RED,m=True)
    l.ell((.105+x*.52,.027,z*.52),(.0165,.0155,.0165),k=.012,bone='toesL',col='#b52c1a',m=True)
    l.cone((.105+x*1.0,.018,z*1.0),(.105+x*1.14,.009,z*1.14),.0085,.003,k=.004,bone='toesL',col='#3a2422',m=True)
l.cone((.105,.034,-.040),(.105,.020,-.105),.0165,.0095,k=.014,bone='footL',col=RED,m=True)
A2,v2,f2,n2=mesh(l,(-.24,-.01,-.15),(.24,.88,.22),h=.0055,tris=15000); a2=attributes(l,A2,v2,f2,n2,bones,smooth=3,sig=.012,csig=.008,base=RED); g.add('legs',v2,f2,n2,W=a2['W'],C=a2['C'],AO=a2['AO'])
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER),neck=[list(p) for p in NK]),open('../out/stork.json','w')); g.save('../out/stork.glb'); print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
