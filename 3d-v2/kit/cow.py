from sculpt import *; from noise import fbm
import sys,time
t0=time.time()
H=np.array([0,1.46,.80])   # head centre
bones=[dict(name='root',head=(0,0,0)),
 dict(name='hips',head=(0,.98,-.52),parent='root'),dict(name='spine',head=(0,1.0,-.18),parent='hips'),dict(name='belly',head=(0,.88,-.08),parent='spine'),dict(name='chest',head=(0,1.02,.16),parent='spine'),
 dict(name='neck',head=(0,1.12,.36),parent='chest'),dict(name='head',head=(0,1.40,.66),parent='neck'),
 dict(name='jaw',head=H+[0,-.14,.04],parent='head'),
 dict(name='tail',head=(0,1.20,-.86),parent='hips'),dict(name='tail2',head=(0,.94,-.97),parent='tail'),dict(name='tail3',head=(0,.68,-.99),parent='tail2')]
for s,S in ((1,'L'),(-1,'R')):
    bones+=[dict(name='ear'+S,head=H+[s*.225,.15,-.09],parent='head'),dict(name='brow'+S,head=H+[s*.15,.165,.13],parent='head'),
     dict(name='arm'+S,head=(s*.215,.80,.24),parent='chest'),dict(name='fore'+S,head=(s*.225,.44,.29),parent='arm'+S),dict(name='hand'+S,head=(s*.225,.13,.255),parent='fore'+S),
     dict(name='thigh'+S,head=(s*.22,.86,-.56),parent='hips'),dict(name='shin'+S,head=(s*.235,.46,-.68),parent='thigh'+S),dict(name='foot'+S,head=(s*.235,.13,-.61),parent='shin'+S)]
b=Clay(); BK=(0,-.25,-1)
# barrel
b.ell((0,.99,-.55),(.355,.355,.36),k=.16,bone='hips',flow=(0,-.7,-1))
b.ell((0,1.17,-.70),(.24,.13,.17),k=.12,bone='hips',flow=(0,-.4,-1))
b.ell((0,.94,-.16),(.415,.395,.46),k=.16,bone='spine',flow=BK)
b.ell((0,.80,-.10),(.37,.31,.42),k=.12,bone='belly',flow=(0,-.3,-1))
b.ell((0,.99,.17),(.36,.375,.33),k=.16,bone='chest',flow=BK)
b.ell((0,1.22,.10),(.17,.13,.25),k=.12,bone='chest',flow=BK)
b.ell((0,.80,.36),(.22,.24,.18),k=.12,bone='chest',flow=(0,-1,-.1))
b.cone((0,1.08,.30),(0,1.38,.66),.265,.195,k=.14,bone='neck',flow=(0,-.8,-.6))
b.cone((0,.88,.42),(0,1.20,.66),.085,.075,k=.10,bone='neck',flow=(0,-1,-.1))   # dewlap
# front legs
b.ell((.215,.80,.20),(.145,.23,.17),k=.11,bone='armL',m=True,flow=(0,-1,-.2))
b.cone((.22,.70,.23),(.225,.45,.285),.118,.088,k=.08,bone='armL',m=True)
b.ell((.226,.435,.292),(.090,.085,.092),k=.05,bone='foreL',m=True)
b.cone((.225,.40,.285),(.225,.17,.256),.080,.074,k=.05,bone='foreL',m=True)
b.ell((.226,.135,.262),(.093,.075,.095),k=.05,bone='handL',m=True)
# hind legs
b.ell((.215,.86,-.60),(.185,.30,.245),k=.12,bone='thighL',m=True,flow=(0,-1,-.2))
b.cone((.225,.70,-.61),(.235,.475,-.675),.150,.094,k=.09,bone='thighL',m=True)
b.ell((.236,.465,-.690),(.082,.095,.092),k=.05,bone='shinL',m=True)
b.cone((.235,.42,-.675),(.235,.17,-.615),.082,.076,k=.05,bone='shinL',m=True)
b.ell((.236,.135,-.605),(.095,.075,.097),k=.05,bone='footL',m=True)
# udder
b.ell((0,.545,-.40),(.185,.135,.185),k=.07,bone='hips',fur=0,col='#e79a92')
for z in(-.33,-.47): b.cone((.075,.46,z),(.080,.385,z),.034,.024,k=.035,bone='hips',m=True,fur=0,col='#df857f')
# tail
b.cone((0,1.21,-.84),(0,1.13,-.95),.060,.046,k=.06,bone='tail',flow=(0,-1,-.2));b.cone((0,1.13,-.95),(0,.94,-.98),.044,.034,k=.03,bone='tail');b.cone((0,.94,-.98),(0,.68,-.99),.034,.030,k=.02,bone='tail2')
b.ell((0,.56,-.985),(.056,.155,.056),k=.05,bone='tail3',fur=1.9)
# head
q=lambda *a,**k:b.p.extend(Clay(H).__getattribute__(k.pop('f'))(*a,**k).p)
q((0,.075,-.055),(.225,.215,.235),f='ell',k=.10,bone='head',flow=(0,.4,-1))
q((0,.215,-.075),(.150,.085,.12),f='ell',k=.08,bone='head',flow=(0,.6,1),fur=1.3)
q((.125,-.035,.0),(.120,.155,.17),f='ell',k=.08,bone='head',m=True,flow=(.4,-.5,-1))
q((0,.03,.10),(0,-.105,.315),.170,.128,f='cone',k=.10,bone='head',flow=(0,.6,-1),fur=.7)
q((0,-.135,.345),(.188,.118,.118),f='ell',k=.075,bone='head',flow=(0,.5,-1),fur=.12)
q((.092,-.150,.355),(.098,.098,.098),f='ell',k=.05,bone='head',m=True,fur=.12)
q((.135,.150,.075),(.085,.045,.085),f='ell',k=.06,bone='head',m=True,flow=(.4,.8,-.5))  # brow ridge
# lids sit on own bones
q((.150,.172,.128),(.050,.012,.022),f='ell',k=.012,bone='browL',m=True,rz=-14,ry=34,flow=(1,.2,-.4),fur=.7)
# ears: leaf shaped, held out sideways
q((.335,.135,-.105),(.150,.082,.050),f='ell',k=.05,bone='earL',m=True,rz=-12,ry=14,flow=(1,-.05,-.2),fur=1.0)
q((.425,.112,-.120),(.085,.056,.036),f='ell',k=.05,bone='earL',m=True,rz=-16,ry=14,flow=(1,-.1,-.2),fur=1.1)
q((.345,.128,-.052),(.115,.050,.036),f='ell',k=.03,m=True,op=1,rz=-13,ry=14)
# sockets
E=np.array([.165,.055,.115]); ER=.074
q(E+[.006,0,.012],(.078,.074,.076),f='ell',k=.028,m=True,op=1)
# nostrils
q((.088,-.105,.462),(.034,.024,.034),f='ell',k=.022,m=True,op=1,rz=28,ry=22)
# mouth
q((.115,-.285,.345),(.200,.088,.255),f='ell',k=.022,op=1,rx=7,rz=13,m=True)
q((0,-.290,.345),(.150,.080,.250),f='ell',k=.03,op=1,rx=7)
q((0,-.185,.00),(0,-.262,.250),.118,.070,f='cone',k=.035,bone='jaw',flow=(0,-.3,-1),fur=.4)
q((.062,-.258,.300),(.112,.052,.125),f='ell',k=.045,bone='jaw',m=True,rz=10,rx=6,flow=(0,-.3,-1),fur=.12)
q((0,-.204,.268),(.138,.026,.130),f='ell',k=.016,op=1,rx=7)
def P(c,r,**k): b.paint(np.array(c,float)+H,r,**k)
PK='#e9a49a'
W0='#efe2cc'
A,v,f,n=mesh(b,(-.72,-.02,-1.16),(.72,1.90,1.42),h=.0125,tris=int(sys.argv[1]) if len(sys.argv)>1 else 52000)
# painted after the brown/white map
P((0,-.165,.42),(.215,.150,.155),col=PK,fur=.02,soft=.22)
P((0,-.27,.33),(.20,.085,.15),col=PK,fur=.02,soft=.25)
P((0,-.225,.22),(.150,.060,.18),col='#7a2f36',fur=0,soft=.2,nrm=(0,1,0))
P((0,-.190,.25),(.165,.050,.19),col='#9a4a4e',fur=0,soft=.2,nrm=(0,-1,-.2))
P((.088,-.105,.455),(.040,.030,.05),col='#8a4147',fur=0,soft=.3,m=True)
P(E+[.01,.0,.03],(.098,.092,.10),col='#5e2d18',fur=.10,soft=.25,m=True)
P((.350,.126,-.062),(.105,.046,.040),col='#d98f84',fur=.15,soft=.3,m=True)
b.paint((0,.52,-.40),(.17,.12,.17),col='#eba59c',fur=0,soft=.2)
for s_ in(1,): b.paint((.226,.075,.262),(.115,.05,.115),col='#cdb79c',fur=.4,soft=.4,m=True);b.paint((.236,.075,-.605),(.115,.05,.115),col='#cdb79c',fur=.4,soft=.4,m=True)
pa=b.paint_;b.paint_=[]
a=attributes(b,A,v,f,n,bones,sig=.035,base=W0)
# ---- brown patches: large soft-edged islands, white blaze, socks and belly
w=v+.05*np.c_[fbm(v*3,3,1),fbm(v*3+9,3,2),fbm(v*3+5,3,3)]
def isl(c,r,R=None): 
    d=(w-np.array(c)); return 1-np.linalg.norm(d/np.array(r),axis=1)
s_=np.sign(v[:,0]+1e-9)
br=np.full(len(v),-9.)
for c,r in [((.36,1.08,.12),(.30,.27,.20)),((.36,1.12,-.42),(.32,.22,.19)),((.36,.76,-.10),(.20,.13,.15)),((.33,.98,-.80),(.25,.22,.13)),((.34,.62,-.62),(.14,.10,.12)),((.0,1.10,.40),(.40,.24,.17)),((.30,.72,.20),(.13,.12,.10)),
            ((-.36,1.00,.18),(.30,.33,.20)),((-.34,1.14,-.32),(.36,.26,.24)),((-.36,.80,-.66),(.24,.23,.15)),((-.38,.78,-.16),(.14,.11,.12)),((-.30,.62,.22),(.13,.09,.12)),((-.2,1.2,-.72),(.26,.14,.12))]: br=np.maximum(br,isl(c,r))
hd=v-H; head=(a['W'][:,[i for i,x in enumerate(bones) if x['name'] in('head','jaw','earL','earR','browL','browR')]].sum(1)>.5)
blaze=.062+.05*np.clip(-hd[:,1]*2+.1,0,1)+.03*np.clip(hd[:,1]-.12,0,1)*4+.012*fbm(v*9,2,8)
hb=(np.abs(hd[:,0])-blaze)/.10
br=np.where(head,np.maximum(hb,0*hb-9),br)
nk=a['W'][:,[i for i,x in enumerate(bones) if x['name']=='neck'][0]]; br=np.where(head,br,np.where(nk>.3,np.maximum(br,(v[:,1]-1.08+.10*fbm(v*4,2,4))*2.2-np.clip(v[:,2]-.52,0,1)*1.5),br))
m_=np.clip(br/.10+.5,0,1);m_=m_*m_*(3-2*m_)
tone=fbm(v*2.2,3,12)[:,None]; BR=srgb('#97501f')*(1+.35*tone)+srgb('#c87a34')*.12
a['C']=a['C']*(1-m_[:,None])+BR*m_[:,None] if False else np.where((a['F']<.02)[:,None],a['C'],a['C']*(1-m_[:,None])+BR*m_[:,None])
tl=a['W'][:,[i for i,x in enumerate(bones) if x['name']=='tail3'][0]][:,None]; a['C']=a['C']*(1-tl)+srgb('#7d3514')*tl
tuft=np.clip(1.2-np.linalg.norm((hd-[0,.25,-.04])/[.13,.10,.13],axis=1),0,1)[:,None]*1.6; tuft=np.clip(tuft,0,1); a['C']=a['C']*(1-tuft)+srgb('#f3e6cc')*tuft; a['F']+= (2.3-a['F'])*tuft[:,0]
for p in pa:
    l=(v-p['c'])@p['R']/p['r'];d=np.linalg.norm(l,axis=1);k=np.clip((1+p['soft']-d)/(2*p['soft']),0,1);k=k*k*(3-2*k)*p['amt']
    if p['col'] is not None:a['C']+=(p['col']-a['C'])*k[:,None]
    if p['fur'] is not None:a['F']+=(p['fur']-a['F'])*k
g=Glb();g.skeleton(bones);g.add('body',v,f,n,**a)
# tongue
tc=Clay(H+[0,-.232,.20]);tc.ell((0,0,0),(.082,.020,.15),k=.02,bone='jaw').cone((0,.032,-.12),(0,.032,.12),.010,.004,k=.02,op=1)
_,v2,f2,n2=mesh(tc,H+[-.12,-.30,.0],H+[.12,-.17,.40],h=.007,tris=1200);g.add('tongue',v2,f2,n2,bone='jaw',C=np.tile(srgb('#d06a72'),(len(v2),1)))
# hooves: two toes each
VV=[];FF=[];NN=[];WW=[];o=0;names=[x['name'] for x in bones]
for x0,z0,bn in((.226,.272,'hand'),(.236,-.595,'foot')):
    hc=Clay((x0,0,z0))
    for sx in(-1,1): hc.ell((sx*.044,.052,.012),(.050,.075,.092),k=.012,bone='hips').ell((sx*.046,.022,.030),(.054,.045,.088),k=.03,bone='hips')
    hc.ell((0,-.045,0),(.3,.045,.3),k=.012,op=1)
    _,v2,f2,n2=mesh(hc,(x0-.13,-.03,z0-.13),(x0+.13,.16,z0+.16),h=.007,tris=1500)
    for s,S in((1,'L'),(-1,'R')):
        VV.append(v2*[s,1,1]);NN.append(n2*[s,1,1]);FF.append((f2 if s>0 else f2[:,::-1])+o);o+=len(v2);w_=np.zeros((len(v2),len(bones)));w_[:,names.index(bn+S)]=1;WW.append(w_)
g.add('claws',np.concatenate(VV),np.concatenate(FF),np.concatenate(NN),W=np.concatenate(WW))
# horns
VV=[];FF=[];NN=[];CC=[];o=0
for s in(1,-1):
    K=26;t=np.linspace(0,1,K);p=np.c_[.115+.115*np.sin(t*1.75),.215+.02*t+.135*t**1.7,-.085+.035*t]*1.0;r=.040*(1-t)**.62+.003;r=r*(1+.035*np.sin(t*46)*(1-t))
    T_=np.gradient(p,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);S1=np.cross(T_,[0,0,1.]);S1/=np.linalg.norm(S1,axis=1,keepdims=True);S2=np.cross(S1,T_);sg=22;aa=np.linspace(0,2*math.pi,sg,endpoint=False)
    vv=np.concatenate([p+(S1*math.cos(x)+S2*math.sin(x))*r[:,None] for x in aa]);nn=np.concatenate([S1*math.cos(x)+S2*math.sin(x) for x in aa]);ff=[]
    for i in range(sg):
        for j in range(K-1):A_=i*K+j;B_=((i+1)%sg)*K+j;ff+=[(A_,B_,A_+1),(B_,B_+1,A_+1)]
    ff=np.array(ff)
    if (np.cross(vv[ff[:,1]]-vv[ff[:,0]],vv[ff[:,2]]-vv[ff[:,0]])*nn[ff[:,0]]).sum()<0:ff=ff[:,::-1]
    tt=np.tile(t,sg)[:,None];VV.append(vv*[s,1,1]+H);NN.append(nn*[s,1,1]);FF.append((ff if s>0 else ff[:,::-1])+o);o+=len(vv);CC.append(srgb('#e8d5ac')*(1-tt)+srgb('#7d6248')*tt)
C_=np.concatenate(CC);g.add('horns',np.concatenate(VV),np.concatenate(FF),np.concatenate(NN),bone='head',C=C_)
json.dump(dict(eye=dict(c=(H+E).tolist(),r=ER)),open('../out/cow.json','w'));g.save('../out/cow.glb')
print(len(v),len(f),len(g.b)//1024,'KB',round(time.time()-t0,1),'s')
