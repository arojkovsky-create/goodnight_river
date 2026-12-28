"""Clothes shared by the three children."""
from human import *
def top(c,J,col,cuff,hem,seam=True):
    """Pajama jacket: torso + sleeves."""
    b=Clay(); hy,sy,sx=c['hip_y'],c['sh_y'],c['sh_x']; T=sy-hy; rb=c['belly']; rc=c['chest']; ra=c['r_arm']; F=(0,-1,0)
    yh=hy+hem
    b.ell((0,yh+T*.10,.002),(rb*1.02,T*.30,rb*.86),k=.03,bone='hips'); b.ell((0,hy+T*.38,.004+c.get('tummy',0)),(rb,T*.36,rb*.86),k=.06,bone='spine'); b.ell((0,hy+T*.74,-.004),(rc,T*.33,rc*.76),k=.06,bone='chest')
    b.cone((0,sy-T*.03,-.010),(0,sy+.030,-.012),rc*.62,c['neckr'],k=.05,bone='chest')
    b.ell((sx*.92,sy-.004,-.012),(ra*1.05,ra*.98,ra*1.05),k=.045,bone='chest',m=True)
    b.cone(J['sh'],J['el'],ra*1.02,ra*.93,k=.022,bone='armL',m=True); w=J['wr']-J['fd']*.018
    b.cone(J['el'],w,ra*.93,ra*.90,k=.012,bone='foreL',m=True)
    b.ell(w+J['fd']*(.006+ra*.95),(ra*.72,)*3,k=.006,op=1,m=True)
    # the hem is cut straight and slightly flared
    b.ell((0,yh-T*.42,0),(rb*3,T*.42,rb*3),k=.012,op=1)
    b.ell((0,sy+.060,-.006),(c['neckr']*.84,.05,c['neckr']*.84),k=.008,op=1)
    return b
def pants(c,J,col,cuff,over=.0):
    b=Clay(); hy=c['hip_y']; rl=c['r_leg']; rb=c['belly']; an=J['an']+np.array([0,c.get('panty',.028),0])
    b.ell((0,hy+.030,-.004),(rb*.93,.070*c['pz'],rb*.80),k=.03,bone='hips'); b.ell((.030*c['pz'],hy-.002,-.024),(rb*.55,.050*c['pz'],rb*.62),k=.03,bone='hips',m=True)
    b.cone(J['hp']+[0,-.01,0],J['kn'],rl*1.12,rl*.98,k=.030*c['pz'],bone='thighL',m=True); b.cone(J['kn'],an,rl*.98,rl*1.0,k=.012,bone='shinL',m=True)
    b.ell(an+[0,-.008-rl*1.05,0],(rl*.86,)*3,k=.006,op=1,m=True)
    return b
def trims(c,g,B,J,items,name='trim'):
    """items: list of (Clay, lo, hi, h)"""
    V=[];F=[];N=[];C=[];W=[];O=[];o=0
    for cl,lo,hi,h in items:
        A=cl.arrays(); fn=lambda P:evalp(A,P); v,f,n=fmesh(fn,lo,hi,h,relax=2,frac=.42); D=primd(A,v); D[:,[p['op']==1 for p in cl.p]]=1e3; w=np.exp(-(D-D.min(1,keepdims=True))/.002); cc=sum(w[:,i:i+1]*srgb(p['col'] or '#ffffff') for i,p in enumerate(cl.p) if not p['op'])/w.sum(1,keepdims=True)
        V.append(v);F.append(f+o);N.append(n);C.append(cc);W.append(bweights(cl,v,f,B,.006,2));O.append(occl(fn,v,n,f,.2,(.006,.015,.03)));o+=len(v)
    v=np.concatenate(V); g.add(name,v,np.concatenate(F),np.concatenate(N),W=np.concatenate(W),C=np.concatenate(C),AO=np.concatenate(O),uv=np.full((len(v),2),9.)); print(name,len(v))
def front(A,x,y):
    z=np.linspace(.3,-.1,1600); P=np.c_[np.full(1600,x),np.full(1600,y),z]; return float(z[np.argmax(evalp(A,P)<0)])
def buttons(c,A,ys,r,col,x=0):
    b=Clay()
    for y in ys:
        z=front(A,x,y); b.ell((x,y,z+.0012),(r,r,.0038),k=.001,bone='spine' if y<c['hip_y']+(c['sh_y']-c['hip_y'])*.6 else 'chest',col=col); b.ell((x,y,z+.0055),(r*.62,r*.62,.0022),k=.002,op=1)
        for s in(-1,1): b.ell((x+s*r*.24,y,z+.004),(r*.12,r*.12,.004),k=.0006,op=1)
    return b,(x-.02,min(ys)-.02,.0),(x+.02,max(ys)+.02,.3),.0013
def collar(c,A,col,w=.030,pts=1.,gap=.12,drop=.0):
    """Two soft lobes that lie on the shoulders. pts>0 pointed lapels, 0 round (Peter Pan)."""
    b=Clay(); R=c['neckr']*1.04; y0=c['sh_y']+.024
    for i in range(44):
        i=i/43*14; a=gap+(math.pi-gap)*i/14; wi=w*(1+.75*pts*max(0,1-i/3.2))*(1 if pts else ss(-1.6,1.4,np.float64(i))); d=np.array([math.sin(a),0,math.cos(a)]); p0=np.array([0,y0,-.010])+d*R+[0,.004,0]
        # follow the garment outwards and down
        P=[p0]
        for j in range(1,4):
            q=P[-1]+(d*.62+np.array([0,-.78,0])+np.array([0,-.25*pts*max(0,1-i/3.2),0]))*wi/3
            for _ in range(3): gr,_g=grad(A,q[None]); q=q+gr[0]*(.0055-evalp(A,q[None])[0])
            P.append(q)
        for j in range(3): b.cone(P[j],P[j+1],.0052,.0052 if j<2 else .0046,k=.006,bone='chest',col=col,m=True)
    return b,(-.17,c['sh_y']-.12,-.16),(.17,c['sh_y']+.06,.17),.0026
def neckband(c,col,r=.0062):
    b=Clay(); q=lambda a:np.array([math.sin(a)*c['neckr']*.93,c['sh_y']+.041-.006*math.cos(a),math.cos(a)*c['neckr']*.93-.011])
    for i in range(48): b.cone(q(2*math.pi*i/48),q(2*math.pi*(i+1)/48),r,r,k=.003,bone='chest',col=col)
    R=c['neckr']+.02; y=c['sh_y']; return b,(-R,y+.01,-R-.01),(R,y+.07,R),.0026
def slippers(c,J,col,sole,kind='slipper'):
    b=Clay(); a=J['an']; k=c['foot']; x=a[0]; tilt=.010
    if kind=='slipper':
        b.ell((x+tilt*1.4,.030*k,.052*k),(.036*k,.029*k,.046*k),k=.02,bone='footL',m=True,col=col); b.ell((x,.022*k,-.010),(.029*k,.020*k,.046*k),k=.03,bone='footL',m=True,col=col)
        b.ell((x,.056*k,-.014),(.0235*k,.030*k,.032*k),k=.010,op=1,m=True)
    else:
        b.ell((x+tilt,.030*k,.044*k),(.034*k,.028*k,.046*k),k=.02,bone='footL',m=True,col=col); b.ell((x,.032*k,-.012),(.030*k,.030*k,.034*k),k=.03,bone='footL',m=True,col=col); b.cone((x,.04*k,-.010),(x,a[1]+.035,-.010),.027*k,.028*k,k=.02,bone='footL',m=True,col=col)
    b.ell((x+tilt*.8,.006*k,.022*k),(.037*k,.0072*k,.076*k),k=.003,bone='footL',m=True,col=sole)
    return b,(-.2,-.01,-.09*k),(.2,.16,.13*k),.0046
def feet(c,g,B,J):
    """Bare ankle and instep inside a slipper"""
    b=Clay(); a=J['an']; k=c['foot']; b.cone((a[0],a[1]+.05,a[2]),(a[0],.045*k,a[2]+.002),.0215*k,.0235*k,k=.01,bone='shinL',m=True).ell((a[0],.032*k,.020*k),(.024*k,.020*k,.046*k),k=.02,bone='footL',m=True)
    A=b.arrays(); fn=lambda P:evalp(A,P); v,f,n=fmesh(fn,(-.2,0,-.08),(.2,a[1]+.1,.1),.0045,relax=2,frac=.4); C=np.tile(srgb(c['skin']),(len(v),1)); g.add('feet',v,f,n,W=bweights(b,v,f,B,.012,3),C=C,AO=occl(fn,v,n,f,.2,(.01,.02)),uv=np.full((len(v),2),9.))

def cuffs(c,J,arm=None,leg=None,la=.022,ll=.026):
    """Turned-up bands, separate pieces so their edge stays crisp"""
    b=Clay(); it=[]; ra=c['r_arm'];rl=c['r_leg']; w=J['wr']-J['fd']*.018
    if arm: b.cone(w-J['fd']*(la-.010),w+J['fd']*.008,ra*.965,ra*.99,k=.004,bone='foreL',m=True,col=arm); b.ell(w-J['fd']*(la-.010+ra*1.5),(ra*1.72,)*3,k=.004,op=1,m=True).ell(w+J['fd']*(.008+ra*1.42),(ra*1.5,)*3,k=.005,op=1,m=True); x=.4; it.append((b,(-x,w[1]-.09,-.06),(x,w[1]+.09,.15),.0032))
    if leg:
        b=Clay(); an=J['an']+np.array([0,c.get('panty',.028),0]); q=lambda t:an+[0,t,0]; b.cone(q(ll-.008),q(-.010),rl*1.05,rl*1.08,k=.004,bone='shinL',m=True,col=leg); b.ell(q(ll-.008+rl*1.55),(rl*1.8,)*3,k=.004,op=1,m=True).ell(q(-.010-rl*1.42),(rl*1.6,)*3,k=.005,op=1,m=True); it.append((b,(-.2,an[1]-.05,-.1),(.2,an[1]+.07,.1),.0036))
    return it
def fz(v,n,x,y):
    m=(n[:,2]>.3)&(np.abs(v[:,0]-x)<.03)&(np.abs(v[:,1]-y)<.03); q=v[m]; d,i=cKDTree(q[:,:2]).query((x,y),k=4); return float((q[i,2]/(d+1e-4)).sum()/(1/(d+1e-4)).sum())
def buttons(c,sf,ys,r,col,x=0):
    b=Clay()
    for y in ys:
        z=fz(*sf,x,y)+.001; b.ell((x,y,z+.0012),(r,r,.0040),k=.001,bone='spine' if y<c['hip_y']+(c['sh_y']-c['hip_y'])*.6 else 'chest',col=col); b.ell((x,y,z+.0058),(r*.62,r*.62,.0022),k=.002,op=1)
        for s in(-1,1): b.ell((x+s*r*.24,y,z+.004),(r*.12,r*.12,.004),k=.0006,op=1)
    return b,(x-.02,min(ys)-.02,.0),(x+.02,max(ys)+.02,.3),.0013
def placket(c,sf,x,y0,y1,col,r=.0032):
    b=Clay(); ys=np.linspace(y0,y1,40); Q=[np.array([x,y,fz(*sf,x,y)+.0006]) for y in ys]
    for p,q in zip(Q[:-1],Q[1:]): b.cone(p,q,r,r,k=.002,bone='spine' if p[1]<c['hip_y']+(c['sh_y']-c['hip_y'])*.6 else 'chest',col=col)
    return b,(x-.02,y0-.02,0),(x+.02,y1+.02,.3),.0018
