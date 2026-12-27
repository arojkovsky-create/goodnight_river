"""Shared body for the sitting four-legged animals (cat, dog): skeleton, torso, legs, paws, tail."""
from sculpt import *
from noise import fbm
from scipy.spatial import cKDTree
def body(H,o):
    """H: head centre; o: sizes. Returns (bones, clay)."""
    w=o.get('w',1.); L=o.get('leg',1.); tr=o['tail_r']; TL=o.get('tail_l',.165); T0=np.array([0,.17,-.44]); ty=o.get('tail_y',.03)
    NK=np.array(o.get('neck',(0,.88,.03)),float); lw=o.get('lw',1.)
    bones=[dict(name='root',head=(0,0,0)),dict(name='hips',head=(0,.26,-.22),parent='root'),dict(name='spine',head=(0,.46,-.13),parent='hips'),dict(name='chest',head=(0,.66,-.02),parent='spine'),
      dict(name='neck',head=NK,parent='chest'),dict(name='head',head=H+[0,-.13,-.05],parent='neck'),dict(name='jaw',head=H+np.array(o['jaw']),parent='head')]
    nt=len(tr)-1
    for i in range(nt): bones.append(dict(name='tail'+(str(i+1) if i else ''),head=T0+[0,ty*i,-TL*i],parent='tail'+(str(i) if i>1 else '') if i else 'hips'))
    for s,S in ((1,'L'),(-1,'R')):
        bones+=[dict(name='ear'+S,head=H+np.array(o['ear'])*[s,1,1],parent='head'),dict(name='brow'+S,head=H+np.array(o['brow'])*[s,1,1],parent='head'),
          dict(name='arm'+S,head=(s*.145*w,.66,.08),parent='chest'),dict(name='fore'+S,head=(s*.185*w,.38,.085),parent='arm'+S),dict(name='hand'+S,head=(s*.185*w,.105,.22),parent='fore'+S),
          dict(name='thigh'+S,head=(s*.15*w,.28,-.24),parent='hips'),dict(name='shin'+S,head=(s*.265*w,.35,-.03),parent='thigh'+S),dict(name='foot'+S,head=(s*.30*w,.085,-.20),parent='shin'+S)]
    b=Clay(); D=(0,-1,-.25)
    b.ell((0,.29,-.20),(.265*w,.27,.29),k=.10,bone='hips',flow=(0,-.8,-.6))
    b.ell((0,.47,-.10),(.225*w,.25,.24),k=.14,bone='spine',flow=D)
    b.ell((0,.66,.02),(.215*w,.23,.215),k=.12,bone='chest',flow=(0,-1,.1))
    b.ell((0,.62,.135),(.150*w,.22,.13),k=.08,bone='chest',flow=(0,-1,.35),fur=o.get('chestfur',1.25))
    b.cone(NK-[0,.06,.0],H+[0,-.08,-.03],.165*o.get('nw',1),.185*o.get('nw',1),k=.09,bone='neck',flow=(0,-1,0),fur=1.1)
    # front legs
    b.ell((.135*w,.64,.06),(.105*lw,.15,.115),k=.09,bone='armL',m=True,flow=(.1,-1,0))
    b.cone((.150*w,.60,.07),(.185*w,.38,.085),.098*lw,.080*lw,k=.06,bone='armL',m=True,flow=(0,-1,-.1),fur=.8)
    b.cone((.185*w,.38,.085),(.185*w,.12,.215),.078*lw,.066*lw,k=.05,bone='foreL',m=True,flow=(0,-1,.1),fur=.55)
    b.ell((.185*w,.075,.265),(.088*lw,.072,.110),k=.045,bone='handL',m=True,flow=(0,-.4,1),fur=.34)
    for x in (-.058,-.020,.020,.058): b.ell((.185*w+x*lw,.050,.342-abs(x)*.45),(.029*lw,.044,.050),k=.016,bone='handL',m=True,flow=(0,-.4,1),fur=.28)
    # hind legs
    b.ell((.205*w,.265,-.165),(.130*lw,.205,.225),k=.07,bone='thighL',m=True,rx=-12,flow=(.1,-.6,-.7))
    b.cone((.265*w,.30,-.06),(.295*w,.115,-.18),.090*lw,.058*lw,k=.06,bone='shinL',m=True,flow=(0,-1,0),fur=.6)
    b.cone((.300*w,.068,-.19),(.315*w,.066,.035),.058*lw,.068*lw,k=.04,bone='footL',m=True,flow=(0,-.2,1),fur=.36)
    for x in (-.052,-.018,.018,.052): b.ell((.318*w+x*lw,.048,.113-abs(x)*.45),(.027*lw,.042,.050),k=.016,bone='footL',m=True,flow=(0,-.4,1),fur=.28)
    # tail
    for i in range(nt):
        a=T0+[0,ty*i,-TL*i]; c=T0+[0,ty*(i+1),-TL*(i+1)]; b.cone(a,c,tr[i],tr[i+1],k=.05,bone='tail'+(str(i+1) if i else ''),flow=(0,o.get('tail_flow',0),-1),fur=o['tail_f'][i])
    return bones,b
def stripe(v,phase,lo,hi):
    s=.5+.5*np.sin(phase); t=np.clip((s-lo)/(hi-lo),0,1); return t*t*(3-2*t)
def tuft(paths,r,bone_i,nb,seg=6):
    """thin tapered tubes (whiskers, lashes) bound to one bone"""
    P=[];F=[];N=[];o=0
    for path in paths:
        path=np.array(path,float);K=len(path);T_=np.gradient(path,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);S=np.cross(T_,[0,1,.2]);S/=np.linalg.norm(S,axis=1,keepdims=True);U=np.cross(S,T_)
        for j in range(K):
            rr=r*(1-(j/(K-1))**1.5)+.0004
            for i in range(seg): q=2*math.pi*i/seg;d=S[j]*math.cos(q)+U[j]*math.sin(q);P.append(path[j]+d*rr);N.append(d)
        for j in range(K-1):
            for i in range(seg): a=o+j*seg+i;b=o+j*seg+(i+1)%seg;F+=[(a,b,a+seg),(b,b+seg,a+seg)]
        o+=K*seg
    W=np.zeros((len(P),nb));W[:,bone_i]=1;return np.array(P),np.array(F),np.array(N),W

def onskin(A,P,off=.003):
    """pull points onto the clay surface, then lift them by off"""
    P=np.array(P,float)
    for _ in range(12): n,_a=grad(A,P,.002); P-=n*np.clip(evalp(A,P),-.01,.01)[:,None]
    n,_a=grad(A,P,.004); return P+n*off
def curve(P,n=24):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return CubicSpline(t,P)(np.linspace(0,t[-1],n))
def line(paths,r,bone_i,nb,seg=6):
    """soft dark lip line: round tubes thin at both ends"""
    P=[];F=[];N=[];o=0
    for path in paths:
        K=len(path);T_=np.gradient(path,axis=0);T_/=np.linalg.norm(T_,axis=1,keepdims=True);S=np.cross(T_,[0,0,1.]);S/=np.linalg.norm(S,axis=1,keepdims=True);U=np.cross(S,T_)
        for j in range(K):
            rr=r*(.25+.75*math.sin(math.pi*min(1,.12+.88*j/(K-1)))**.6)
            for i in range(seg): q=2*math.pi*i/seg;d=S[j]*math.cos(q)+U[j]*math.sin(q);P.append(path[j]+d*rr);N.append(d)
        for j in range(K-1):
            for i in range(seg): a=o+j*seg+i;b=o+j*seg+(i+1)%seg;F+=[(a,b,a+seg),(b,b+seg,a+seg)]
        o+=K*seg
    W=np.zeros((len(P),nb));W[:,bone_i]=1;return np.array(P),np.array(F),np.array(N),W
