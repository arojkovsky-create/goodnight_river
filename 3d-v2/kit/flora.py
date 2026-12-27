"""Trees, bushes, reeds, lilies, flowers: each kind is one small mesh, instanced at run time from places.json."""
from forms import *
import forms
rgn=np.random.default_rng
def bark(name,cl,lo,hi,h,tris,col,sc=3.):
    A,v,f,n=mesh(cl,lo,hi,h=h,tris=tris);d=fbm(np.c_[np.arctan2(v[:,0],v[:,2])*2.2,v[:,1]*.55*sc/3,np.hypot(v[:,0],v[:,2])*0],3,5,ridge=True);d2=fbm(np.c_[v[:,0]*9,v[:,1]*1.6,v[:,2]*9],3,6,ridge=True);v=v+n*(d2*.018+d*.02)[:,None]*np.clip(hi[1]/6,.4,1.4);n=vn(v,f)
    put(name,v,f,np.c_[np.arctan2(v[:,0],v[:,2])/6.283*4,v[:,1]/2],lin(col)*np.clip(.72+.42*d2+.2*d,.25,1.4)[:,None],n=n,fur=np.clip(n[:,1]*.9-.25,0,1)*(v[:,1]<1.4)*1.)
OUT=[(0,0),(-.5,0),(-.27,.80),(.03,1.04),(.32,.66),(.52,0),(.32,-.66),(.03,-1.04),(-.27,-.80)]
def leaves(name,blobs,n,size,cols,seed,droop=.3,shell=.55,rnd=0):
    # curved leaves whose normals follow the crown, so that the crown shades like one soft cloud
    r=rgn(seed);blobs=np.array(blobs,float);w=(blobs[:,3]**2)*1.;w/=w.sum();V=[];Nn=[];C=[];F=[];cen=(blobs[:,:3]*w[:,None]).sum(0);o=0;ci=[lin(c) for c in cols]
    for i in range(n):
        b=blobs[r.choice(len(blobs),p=w)];d=r.normal(size=3);d[1]=d[1]*.8+.12;d/=np.linalg.norm(d);rad=b[3]*(shell+(1.06-shell)*r.random()**.5);p=b[:3]+d*rad*[1,.82,1];ax=np.cross(d,r.normal(size=3));ax/=np.linalg.norm(ax);dn=d*.35+ax*.8+np.array([0,-droop,0]);dn/=np.linalg.norm(dn);s=np.cross(dn,d);s/=np.linalg.norm(s)+1e-9;L_=size*r.uniform(.7,1.35);W=L_*r.uniform(.42,.62);q=np.cross(s,dn)
        if q@d<0:q=-q
        nd=d*.75+(p-cen)/np.linalg.norm(p-cen)*.45+q*.25;nd/=np.linalg.norm(nd);dep=np.clip((rad/b[3]-shell)/(1.06-shell),0,1);under=np.clip(.62+.5*d[1],.25,1);c=ci[r.integers(len(ci))]*r.uniform(.78,1.2)*(.35+.65*dep)*under
        if rnd: # round outline, a fold along the middle vein, a tip that bends down
            for a_,w_ in OUT: P=p+dn*L_*a_+s*W*w_*.5+q*L_*(.16*abs(w_)-.42*max(0,a_)**2);V.append(P);Nn.append(nd+s*.45*w_+dn*.3*a_);C.append(c*(.95+.32*a_+.10*abs(w_)))
            F+=[(o,o+1+m,o+1+(m+1)%8) for m in range(8)];o+=9;continue
        P=[p-dn*L_*.5,p+s*W*.5+q*L_*.10,p-s*W*.5+q*L_*.10,p+dn*L_*.5-q*L_*.05,p+q*L_*.0]
        V+=P;Nn+=[nd+s*.0,nd+s*.3,nd-s*.3,nd+dn*.2,nd];C+=[c*.8,c,c,c*1.18,c*.9];F+=[(o,o+4,o+1),(o,o+2,o+4),(o+1,o+4,o+3),(o+4,o+2,o+3)];o+=5
    Nn=np.array(Nn);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);V=np.array(V);put(name,V,np.array(F),(np.c_[np.tile([.5]+[a_+.5 for a_,_ in OUT[1:]],n),np.repeat(r.random(n),9)] if rnd else np.c_[np.tile([0,.5,.5,1,.5],n),np.repeat(r.random(n),5)]),np.array(C),n=Nn)
GR=['#4f7d2c','#6a9a36','#3f6c2b','#86ab3f','#5b8a31'];OL=['#5e8a33','#7ba23c','#4b7a35','#94ad48']
# three oaks
def oak(i,H_,sd):
    r=rgn(sd);c=Clay();c.cone((0,-.3,0),(.06,H_*.45,.0),.34,.20,k=.1);tips=[]
    for k in range(6):
        a=k*2.1+r.uniform(-.3,.3);c.cone((math.cos(a)*.1,.18,math.sin(a)*.1),(math.cos(a)*.62,-.16,math.sin(a)*.62),.15,.05,k=.18)
    for k in range(7):
        a=k*2.4+r.uniform(-.3,.3);y=H_*(.34+.05*k);e=np.array([math.cos(a)*r.uniform(.8,1.25),y+r.uniform(.55,1.),math.sin(a)*r.uniform(.8,1.25)]);c.cone((.05,y*.92,0),e,.12,.05,k=.10);e2=e+[math.cos(a+.5)*.5,.6,math.sin(a+.5)*.5];c.cone(e,e2,.05,.02,k=.05);tips+=[e,e2]
    bark(f'oak{i}_bark',c,(-1.9,-.4,-1.9),(1.9,H_*1.0,1.9),.045,5200,'#7d6a58')
    B=[(t[0]*1.1,t[1]+.25,t[2]*1.1,r.uniform(.62,.95)) for t in tips]+[(0,H_*.98,0,1.0),(.4,H_*.86,.3,.9),(-.5,H_*.88,-.2,.95)];leaves(f'oak{i}_leaf',B,3500,.200,GR if i<2 else OL,sd,rnd=1);leaves(f'oak{i}_leaff',B,1600,.30,GR if i<2 else OL,sd)
oak(0,3.9,1);oak(1,4.7,2);oak(2,3.3,3)
leaves('bush_leaf',[(0,.28,0,.42),(.36,.22,.1,.34),(-.34,.24,-.05,.36),(.05,.24,.33,.30),(0,.5,-.1,.30)],560,.165,GR,7,rnd=1)
leaves('bush_leaff',[(0,.28,0,.42),(.36,.22,.1,.34),(-.34,.24,-.05,.36),(.05,.24,.33,.30),(0,.5,-.1,.30)],380,.20,GR,7)
# spruces: tiers of drooping, needled boughs
def spruce(i,H_,sd,n=36):
    r=rgn(sd);tube(np.c_[np.zeros(9),np.linspace(-.2,H_*.98,9),np.zeros(9)],np.linspace(.13,.015,9)*H_/4,10,False,'#5d4634',f'spruce{i}_bark');V=[];Nn=[];C=[];F=[];o=0;cs=[lin(x) for x in('#2f5a3a','#3c6b42','#28503a','#4a7a48')]
    for t in range(n):
        u=t/(n-1);y=H_*(.10+.88*u);R_=H_*.27*(1-u)**.85*(.86+.28*((t*7919)%5)/4)+.05;k=int(8+11*(1-u));
        for j in range(k):
            a=j*6.283/k+t*1.7+r.uniform(-.15,.15);d=np.array([math.cos(a),0,math.sin(a)]);s=np.array([-d[2],0,d[0]]);L_=R_*r.uniform(.85,1.12);c=cs[r.integers(4)]*r.uniform(.8,1.15);m=9
            for q in range(m):
                h=(q+.4)/m;p=d*L_*h+[0,y-L_*(.34*h*h+.16*h),0];wd=L_*.38*(1-h*.72)*(.5+min(1,h*3)*.5)
                for sd_ in(-1,1):
                    e=p+s*sd_*wd+d*L_*.13+[0,-wd*.42,0];b=p-d*L_*.055;b2=p+d*L_*.085;nd=np.array([d[0]*.55,.72,d[2]*.55]);V+=[b,b2,e];Nn+=[nd,nd,nd+s*sd_*.5];cc=c*(.42+.6*h);C+=[cc*.8,cc*.8,cc*1.25];F+=[(o,o+1,o+2)];o+=3
                if q<m-1:
                    nd=np.array([d[0]*.8,.45,d[2]*.8]);e=p+d*L_*.06+[0,-L_*(.20-.07*h)*r.uniform(.8,1.25),0]+s*r.uniform(-.3,.3)*wd;V+=[p-s*wd*.55,p+s*wd*.55,e];Nn+=[nd]*3;cc=c*(.34+.5*h);C+=[cc,cc,cc*1.15];F+=[(o,o+1,o+2)];o+=3
    Nn=np.array(Nn);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);put(f'spruce{i}_leaf',V,F,np.c_[np.tile([0,0,1],o//3),np.zeros(o)],np.array(C),n=Nn)
spruce(0,5.2,11);spruce(1,4.0,12,20)
# cattails
r=rgn(21)
for i in range(16):
    a=r.uniform(0,6.283);b=np.array([math.cos(a),0,math.sin(a)])*r.uniform(0,.38);l=r.uniform(.9,1.7);d=np.array([math.cos(a),0,math.sin(a)])*r.uniform(.12,.5);t=np.linspace(0,1,9);w=.030*np.clip(1.15-t,0,1)**.6;p=b+d*(t**2)[:,None]*l*.5+np.c_[t*0,t*l*(1-.12*t),t*0];s=np.array([-math.sin(a+.6),0,math.cos(a+.6)]);v=np.concatenate([p-s*w[:,None],p+np.array([d[0],0,d[2]])*.02,p+s*w[:,None]]);f=np.array([q for u in(0,9) for j in range(8) for q in((u+j,u+j+1,u+j+9),(u+j+1,u+j+10,u+j+9))]);n=np.tile(np.array([math.cos(a)*.5,.7,math.sin(a)*.5]),(27,1));put('reed',v,f,np.c_[np.tile(t,3),np.zeros(27)],lin('#5f8a3a')*r.uniform(.7,1.2)*(.45+.7*np.tile(t,3))[:,None],n=n)
for i in range(5):
    a=r.uniform(0,6.283);b=np.array([math.cos(a),0,math.sin(a)])*r.uniform(0,.26);h=r.uniform(1.25,1.75);lean=np.array([math.cos(a),0,math.sin(a)])*.10;P_=np.array([b+lean*t*t+[0,h*t,0] for t in np.linspace(0,1,7)]);tube(P_,.010,6,False,'#7f9a4c','reed');M['reed'][-1]['uv'][:,0]=np.tile(np.linspace(0,1,7),7)
    e=P_[-1];v,f,uv,n=lathe(smoothprof([(.001,-.24),(.022,-.23),(.027,-.16),(.027,-.06),(.021,-.015),(.001,0)],18),12,e);put('reed',v,f,np.c_[np.ones(len(v)),v[:,1]*0],lin('#94602f'),n=n);tube([e,e+[0,.10,0]],[.006,.002],5,False,'#c9b27a','reed');M['reed'][-1]['uv'][:,0]=1
# lily: pads with a notch, one flower
for (x,z,R_,ya) in((0,0,.30,0),(.52,.20,.23,2),(-.30,.46,.25,4)):
    na,nr=36,6;a=np.linspace(.16,6.283-.16,na+1)+ya;rr=np.linspace(0,1,nr+1);A_,B_=np.meshgrid(a,rr,indexing='ij');A_=A_.ravel();B_=B_.ravel();v=np.c_[x+np.cos(A_)*B_*R_,.018+.045*B_**6+.008*np.sin(A_*3)*B_,z+np.sin(A_)*B_*R_];f=gridf(na,nr);n=vn(v,f)
    if n[:,1].sum()<0:f=f[:,::-1];n=-n
    vein=np.abs(np.sin(A_*7));put('lily',v,f,None,lin('#4e8a45')*(.75+.25*vein+.2*B_)[:,None],n=n)
def petal(c,yaw,tilt,L_,W,col,name,curl=.4,k=8,m_=5):
    t,u=np.meshgrid(np.linspace(0,1,k+1),np.linspace(-1,1,m_+1),indexing='ij');t=t.ravel();u=u.ravel();v=np.c_[u*W*np.sin(np.clip(t*.92+.06,0,1)*math.pi)**.7,L_*curl*t*t+W*.5*u*u*np.sin(t*3),t*L_]@rot(-tilt,0,0).T@rot(0,yaw,0).T+np.array(c);f=gridf(k,m_);n=vn(v,f)
    if n[:,1].sum()<0:f=f[:,::-1];n=-n
    put(name,v,f,np.c_[t*0+1,t*0],np.array(lin(col))*(.72+.4*t)[:,None],n=n)
for ring,(cnt,ti,L_,co) in enumerate(((9,12,.17,'#f3a9c4'),(8,38,.145,'#f8c6d8'),(6,62,.11,'#ffe3ea'))):
    for j in range(cnt): petal((.05,.05+ring*.008,.05),j*360/cnt+ring*17,ti,L_,.042,co,'lily')
v,f,n,uv=sphere((.05,.085,.05),(.028,.03,.028),12,8);put('lily',v,f,None,lin('#f2b632'),n=n)
# meadow flowers: daisy, bell, poppy
def stem(name,h,b=.04):
    P_=np.array([(b*t*t,h*t,0) for t in np.linspace(0,1,6)]);tube(P_,.0065,3,False,'#5f8a3a',name);M[name][-1]['uv'][:,0]=P_[:,1].repeat(1)[np.abs(M[name][-1]['v'][:,1][:,None]-P_[:,1][None]).argmin(1)]/h;return P_[-1]
def fl(name,h,cnt,L_,W,tilt,col,ce,cr,curl=.2):
    e=stem(name,h)
    for j in range(cnt): petal(e,j*360/cnt,tilt,L_,W,col,name,curl,3,2)
    v,f,n,uv=sphere(e+[0,.006,0],(cr,cr*.7,cr),7,4);put(name,v,f,np.c_[np.ones(len(v)),v[:,0]*0],lin(ce),n=n)
fl('fl0',.30,9,.062,.016,14,'#fff6ea','#f0b030',.020);fl('fl1',.25,5,.058,.026,38,'#a98af0','#ffe08a',.012);fl('fl2',.28,5,.062,.034,30,'#ff8f8a','#5a2a3a',.014)
# hedgehog tree: a giant with roots and a burrow
c=Clay();c.cone((0,-.4,0),(.25,2.6,-.1),.95,.62,k=.3);c.cone((.25,2.4,-.1),(-.35,5.2,.1),.66,.42,k=.3)
rt=[(-2.5,.35,.9),(-2.0,.30,2.1),(-.55,.30,2.75),(1.2,.28,2.5),(2.4,.30,1.2),(2.3,.32,-1.0),(-1.9,.3,-1.4),(.3,.3,-2.3)]
for i,(x,rad,z) in enumerate(rt):
    p=np.array([x*.22,.75,z*.22]);q=np.array([x*.60,.18+.10*(i%2),z*.60]);e=np.array([x+.2*math.sin(i*3),-.34,z+.2*math.cos(i*2)]);c.cone(p,q,.40,.20,k=.28);c.cone(q,e,.20,.06,k=.14)
br=[((-.3,4.7,.1),(-2.4,6.1,.9)),((-.3,4.9,.1),(1.9,6.3,.7)),((0,3.9,0),(-1.9,4.7,1.6)),((.1,4.2,0),(2.2,5.0,-.9)),((-.35,5.1,.1),(-.6,7.2,-.4)),((.1,3.6,0),(1.7,4.5,1.7))]
for a,b in br:
    a=np.array(a,float);b=np.array(b,float);md=(a+b)/2+[0,.25,0];c.cone(a,md,.30,.20,k=.2);c.cone(md,b,.20,.08,k=.1)
c.ell((-.62,.22,1.28),(.46,.42,.62),k=.16,op=1)
bark('giant_bark',c,(-3.0,-.55,-2.9),(3.0,7.5,3.2),.055,26000,'#84705e')
v,f,n,uv=sphere((-.58,.18,.98),(.40,.36,.30),24,16);put('giant_hole',v,f,None,[.10,.045,.015],n=n)
B=[]
r=rgn(5)
for a,b in br:
    for t in(.55,.8,1.05): p=np.array(a)+(np.array(b)-np.array(a))*t;B.append((*(p+r.uniform(-.35,.35,3)+[0,.35,0]),r.uniform(.75,1.15)))
B+=[(-.4,7.3,0,1.3),(.7,7.0,.6,1.1),(-1.3,6.7,-.5,1.1)]
leaves('giant_leaf',B,9000,.215,GR+['#9ab84a'],6,rnd=1)
forms.flush('../out/flora.pkl')
