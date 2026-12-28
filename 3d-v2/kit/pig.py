from sculpt import *; from noise import fbm
import sys,time
t0=time.time()
H=np.array([0,.93,.60])
bones=[dict(name='root',head=(0,0,0)),
 dict(name='hips',head=(0,.60,-.42),parent='root'),dict(name='spine',head=(0,.64,-.16),parent='hips'),dict(name='belly',head=(0,.54,-.08),parent='spine'),dict(name='chest',head=(0,.66,.10),parent='spine'),
 dict(name='neck',head=(0,.74,.28),parent='chest'),dict(name='head',head=(0,.86,.46),parent='neck'),
 dict(name='jaw',head=H+[0,-.13,.06],parent='head'),dict(name='tail',head=(0,.78,-.70),parent='hips')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='ear'+S,head=H+[s*.185,.225,-.05],parent='head'),dict(name='brow'+S,head=H+[s*.125,.165,.20],parent='head'),
     dict(name='arm'+S,head=(s*.20,.52,.20),parent='chest'),dict(name='fore'+S,head=(s*.21,.27,.245),parent='arm'+S),dict(name='hand'+S,head=(s*.21,.09,.215),parent='fore'+S),
     dict(name='thigh'+S,head=(s*.21,.54,-.44),parent='hips'),dict(name='shin'+S,head=(s*.22,.28,-.515),parent='thigh'+S),dict(name='foot'+S,head=(s*.22,.09,-.47),parent='shin'+S)]
b=Clay(); BK=(0,-.2,-1)
b.ell((0,.62,-.42),(.375,.345,.335),k=.16,bone='hips',flow=BK)
b.ell((0,.63,-.12),(.405,.385,.42),k=.16,bone='spine',flow=BK)
b.ell((0,.52,-.10),(.37,.30,.40),k=.12,bone='belly',flow=BK)
b.ell((0,.66,.16),(.36,.345,.29),k=.16,bone='chest',flow=BK)
b.cone((0,.72,.22),(0,.88,.48),.285,.235,k=.14,bone='neck',flow=BK)
for A0,B0,b1,b2,b3 in (((.20,.50,.17),(.21,.27,.245),'arm','fore','hand'),):
    b.ell((.205,.50,.17),(.155,.19,.165),k=.11,bone='armL',m=True)
    b.cone((.21,.42,.20),(.21,.27,.245),.125,.098,k=.07,bone='armL',m=True)
    b.cone((.21,.26,.243),(.21,.12,.218),.096,.086,k=.05,bone='foreL',m=True)
    b.ell((.21,.095,.222),(.092,.055,.094),k=.05,bone='handL',m=True)
b.ell((.215,.54,-.46),(.185,.235,.225),k=.12,bone='thighL',m=True)
b.cone((.22,.42,-.47),(.22,.285,-.51),.140,.102,k=.08,bone='thighL',m=True)
b.cone((.22,.275,-.512),(.22,.12,-.472),.098,.088,k=.05,bone='shinL',m=True)
b.ell((.22,.095,-.466),(.094,.055,.096),k=.05,bone='footL',m=True)
# curly tail
t=np.linspace(0,1,34);an=t*2*math.pi*1.55+.6;rr=.062*(1-.15*t)*np.clip(t*5,0,1);tp=np.c_[rr*np.sin(an)+.0,.79+.075*t+rr*np.cos(an)*.9-.0,-.735-.135*t]
for i in range(33): b.cone(tp[i],tp[i+1],.030-.020*t[i],.030-.020*t[i+1],k=.012,bone='tail')
# head
q=lambda *a,**k:b.p.extend(Clay(H).__getattribute__(k.pop('f'))(*a,**k).p)
q((0,.065,-.03),(.290,.262,.262),f='ell',k=.10,bone='head',flow=(0,.4,-1))
q((.165,-.075,.040),(.160,.155,.175),f='ell',k=.09,bone='head',m=True,flow=(.5,-.3,-1))
q((0,-.02,.14),(0,-.030,.335),.145,.098,f='cone',k=.09,bone='head',flow=(0,.5,-1),fur=.6)
q((0,-.028,.372),(.122,.100,.044),f='ell',k=.028,bone='head',fur=0,rx=-6)   # snout disc
q((0,-.028,.415),(.092,.072,.022),f='ell',k=.03,op=1,rx=-6)
q((0,-.028,.372),(.098,.080,.036),f='ell',k=.02,bone='head',fur=0,rx=-6)
q((.130,.182,.196),(.036,.009,.014),f='ell',k=.012,bone='browL',m=True,rz=-4,ry=26,fur=.35)
# ears: big soft triangles, tip leaning forward and out
for (x,y,z,rx_,ry_,rz_,a_,b_,c_) in ((.225,.270,-.055,10,18,-34,.120,.110,.040),(.285,.345,-.020,34,18,-40,.092,.092,.032),(.335,.375,.045,78,18,-46,.056,.070,.026)):
    q((x,y,z),(a_,b_,c_),f='ell',k=.045,bone='earL',m=True,rx=rx_,ry=ry_,rz=rz_,flow=(.3,1,0),fur=.8)
q((.250,.300,.004),(.080,.100,.034),f='ell',k=.03,m=True,op=1,rx=22,ry=18,rz=-36)
E=np.array([.137,.075,.200]); ER=.072
q(E+[.002,0,.010],(.077,.074,.074),f='ell',k=.026,m=True,op=1)
q((.036,-.030,.412),(.0165,.026,.030),f='ell',k=.012,m=True,op=1,rz=-8)
# smiling mouth: the slit climbs towards the cheeks
q((.050,-.192,.255),(.100,.056,.165),f='ell',k=.018,op=1,rx=10,rz=17,m=True)
q((.132,-.128,.180),(.076,.0085,.080),f='ell',k=.012,op=1,rx=10,rz=37,ry=20,m=True)
q((0,-.196,.255),(.070,.054,.160),f='ell',k=.02,op=1,rx=10)
q((0,-.150,.02),(0,-.182,.180),.115,.064,f='cone',k=.035,bone='jaw',flow=(0,-.3,-1),fur=.4)
q((.034,-.180,.205),(.072,.040,.095),f='ell',k=.035,bone='jaw',m=True,rz=17,rx=8,flow=(0,-.3,-1),fur=.3)
q((0,-.140,.190),(.078,.019,.092),f='ell',k=.012,op=1,rx=9)
A,v,f,n=mesh(b,(-.72,-.02,-1.02),(.72,1.55,1.14),h=.0105,tris=int(sys.argv[1]) if len(sys.argv)>1 else 50000)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
P((0,-.03,.40),(.13,.11,.075),col='#e58a8c',fur=0,soft=.22)
P((.036,-.030,.405),(.020,.030,.04),col='#7d3038',fur=0,soft=.3,m=True)
P((.215,-.055,.150),(.085,.070,.09),col='#ee7d78',soft=.75,m=True,amt=.85)
P((0,-.158,.15),(.092,.045,.13),col='#6e262e',fur=0,soft=.2,nrm=(0,1,0))
P((0,-.125,.17),(.105,.045,.14),col='#8a3a40',fur=0,soft=.2,nrm=(0,-1,-.2))
P((.132,-.125,.20),(.085,.030,.08),col='#c8655f',fur=0,soft=.35,m=True,rz=37,amt=.8)
P(E+[.0,.0,.03],(.095,.092,.095),col='#d98a86',fur=.05,soft=.3,m=True)
P((.252,.302,.012),(.080,.105,.045),col='#e27f82',fur=.1,soft=.3,m=True,rx=22,ry=18,rz=-36)
P((.130,.182,.196),(.04,.016,.03),col='#c98a6c',soft=.4,m=True)
b.paint((0,.40,-.08),(.32,.16,.45),col='#f3bcae',soft=.6,amt=.7)
b.paint((.21,.06,.222),(.12,.07,.12),col='#dc9088',soft=.6,m=True,amt=.7);b.paint((.22,.06,-.466),(.12,.07,.12),col='#dc9088',soft=.6,m=True,amt=.7)
a=attributes(b,A,v,f,n,bones,sig=.035,base='#eda79c')
a['C']=np.clip(a['C']*(1+.10*fbm(v*2.4,3,5)[:,None])*np.array([1,1-.0,1])*(1+.06*fbm(v*7,2,9)[:,None]*np.array([0,1,1])),0,1)
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
tc=Clay(H+[0,-.158,.15]);tc.ell((0,0,0),(.058,.016,.105),k=.02,bone='jaw').cone((0,.026,-.08),(0,.026,.08),.009,.004,k=.02,op=1)
_,v2,f2,n2=mesh(tc,H+[-.09,-.21,.0],H+[.09,-.11,.29],h=.006,tris=1000);g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#d0606a'),(len(v2),1)))
VV=[];FF=[];NN=[];WW=[];o=0;names=[x['name'] for x in bones]
for x0,z0,bn in((.21,.230,'hand'),(.22,-.458,'foot')):
    hc=Clay((x0,0,z0))
    for sx in(-1,1): hc.ell((sx*.041,.040,.014),(.047,.060,.084),k=.012,bone='hips').ell((sx*.043,.018,.030),(.050,.036,.080),k=.03,bone='hips')
    hc.ell((0,-.045,0),(.3,.045,.3),k=.012,op=1)
    _,v2,f2,n2=mesh(hc,(x0-.12,-.03,z0-.12),(x0+.12,.14,z0+.15),h=.007,tris=1500)
    for s,S in((1,'L'),(-1,'R')):
        VV.append(v2*[s,1,1]);NN.append(n2*[s,1,1]);FF.append((f2 if s>0 else f2[:,::-1])+o);o+=len(v2);w_=np.zeros((len(v2),len(bones)));w_[:,names.index(bn+S)]=1;WW.append(w_)
g.add('claws',np.concatenate(VV),np.concatenate(FF),np.concatenate(NN),W=np.concatenate(WW))
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER)),open('../out/pig.json','w'));g.save('../out/pig.glb')
print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
