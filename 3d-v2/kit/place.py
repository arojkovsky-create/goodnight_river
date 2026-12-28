"""Scatter the plants: away from water, homes and paths."""
import sys;sys.argv=['x'];exec(open('valley.py').read().split('# ---------------- helpers for buildings')[0])
r=np.random.default_rng(4);homes=np.array([(-8.2,-.6,2.2),(-4.5,1.5,1.3),(-5.2,-7.2,1.0),(-1.6,-12.6,2.0),(4.9,-12.8,2.9),(6.3,-7.0,2.5),(7.4,-.8,3.1),(6.7,5.9,2.9),(-6.9,2.2,1.5)]);gi=cKDTree(np.c_[x,z]);O={}
free=lambda X,Z,m:river(X,Z)[0][0]>m and all(math.hypot(X-a,Z-b)>R+m*.5 for a,b,R in homes) and grass[gi.query([X,Z])[1]]>.3
def add(k,X,Z,s,yaw=None,y=None,tilt=0): O.setdefault(k,[]).append([round(float(q),3) for q in(X,H1(X,Z)-.03 if y is None else y,Z,s,r.uniform(0,6.283) if yaw is None else yaw,tilt)])
used=[]
def many(k,n,box,m,s,gap,cond=lambda X,Z:True):
    c=0;t=0
    while c<n and t<n*60:
        t+=1;X=r.uniform(*box[0]);Z=r.uniform(*box[1])
        if cond(X,Z) and free(X,Z,m) and all(math.hypot(X-a,Z-b)>gap+g for a,b,g in used): add(k if isinstance(k,str) else k[r.integers(len(k))],X,Z,r.uniform(*s));used.append((X,Z,gap*.5));c+=1
# hero trees that frame the picture
for k,X,Z,s in(('oak1',-12.2,3.2,1.35),('oak0',-11.5,-4.2,1.2),('oak2',-8.0,-9.5,1.15),('oak1',10.6,-9.0,1.2),('oak0',12.6,-3.6,1.2),('spruce0',9.2,-15.5,1.25),('spruce1',10.9,-13.6,1.2),('spruce0',-9.6,-13.5,1.3),('spruce1',-11.2,-12.0,1.25),('oak0',-14.5,-1.0,1.3)): add(k,X,Z,s);used.append((X,Z,1.1))
op=lambda X,Z:abs(X-1)>4.5+(-15-Z)*.36 or (Z<-40 and abs(X-3)>4)
many(['oak0','oak1','oak2'],34,((-38,38),(-44,-15)),1.2,(1.0,1.6),1.8,op);many(['spruce0','spruce1'],80,((-44,44),(-56,-17)),1.0,(1.0,1.8),1.2,op);many(['oak0','oak1','oak2','spruce0'],22,((-30,30),(-15,6)),1.,(1.0,1.5),1.7,lambda X,Z:abs(X)>13.5)
many('bush',56,((-15,15),(-18,9)),.35,(.7,1.5),.35);many('bush',70,((-34,34),(-45,-16)),.4,(1.2,2.3),.7,op)
many(['fl0','fl1','fl2'],1100,((-13.5,13),(-11,12)),.12,(.8,1.35),-1,lambda X,Z:noise(np.array([[X*.5,3,Z*.5]]))[0]>-.05)
dm_=np.array(DEN);
for i in range(170):
    a=r.uniform(0,6.283);q=r.uniform(.3,2.6);X=dm_[0]+math.cos(a)*q;Z=dm_[1]+math.sin(a)*q
    if math.hypot(X-dm[0],Z-dm[1])>1.25: add(['fl0','fl1','fl2'][r.integers(3)],X,Z,r.uniform(.9,1.4))
for X,Z,s in((-3.6,-46,2.6),(9,-48,2.4),(-7,-50,2.8),(13,-46,2.7),(-9.5,-44,2.4),(16,-50,2.8),(7.4,-52,2.2)): add('spruce0' if s>2.5 else 'spruce1',X,Z,s)
n=0
for zc in np.r_[r.uniform(5.6,9.4,15),r.uniform(-16,4,13),r.uniform(8,12,3)]:
    j=np.argmin(abs(rz-zc));sg=-1 if zc>5 and r.random()<.72 else r.choice([-1,1]);X=rp[j,0]+sg*rw[j]*r.uniform(.90,1.04);h_=H1(X,zc)
    if h_>-.55 and h_<.35 and not(sg<0 and -3<zc<-.2) and not(sg>0 and -3<zc<-.2): add('reed',X,zc,r.uniform(.8,1.25),y=h_-.05)
for X,Z,sc in((.75,3.0,.8),(.7,3.75,.9),(1.9,3.9,1.0),(1.75,2.95,.9)): add('reed',X,Z,sc,y=-.05)
for X,Z in((-4.4,6.4),(-3.9,8.2),(.5,8.6),(1.2,6.9),(-.4,5.6),(-2.7,3.3),(.3,-3.9),(-5.2,9.0)): add('lily',X,Z,r.uniform(1.,1.5),y=.0)
json.dump(O,open('../out/places.json','w'),separators=(',',':'));print({k:len(v) for k,v in O.items()})
