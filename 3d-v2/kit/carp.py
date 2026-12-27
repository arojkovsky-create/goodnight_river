"""The old golden carp who lives in the porcelain jug: long body, big scales, whiskers."""
from aqua_fish import *
E_=np.array([.108,.050,.375]);M_=np.array([0,-.078,.560])
def clay(b):
    b.ell((0,.012,.06),(.165,.245,.37),k=.10,bone='mid',fur=1)
    b.ell((0,.075,.02),(.115,.205,.30),k=.10,bone='mid',fur=1)                       # the carp's high back
    b.ell((0,-.010,.30),(.155,.190,.235),k=.10,bone='head',fur=0)
    b.ell((0,.018,-.24),(.108,.165,.27),k=.12,bone='t1',fur=1)
    b.ell((0,.030,-.47),(.050,.083,.17),k=.10,bone='tail',fur=.9)
    b.ell((.075,-.018,.235),(.098,.150,.145),k=.012,bone='head',m=True,fur=0)
    b.ell((.080,-.070,.420),(.060,.055,.080),k=.06,bone='head',m=True,fur=0)
    b.cone((0,-.040,.42),(0,-.062,.545),.092,.050,k=.08,bone='head',fur=0)
    b.ell((.080,.118,.365),(.055,.024,.070),k=.06,bone='head',m=True,fur=0)           # kind heavy brows
    b.ell(E_+[.012,0,.010],(.077,.073,.075),k=.026,m=True,op=1)
    b.ell(M_+[0,-.010,-.045],(.050,.026,.085),k=.014,op=1)
    b.ell(M_+[0,.018,.008],(.048,.016,.028),k=.018,bone='head',fur=0,rx=-6)
    b.ell(M_+[.040,.012,-.012],(.024,.013,.022),k=.018,bone='head',fur=0,m=True,rz=20)
    b.ell(M_+[0,-.040,-.050],(.058,.028,.085),k=.030,bone='jaw',fur=0)
    b.ell(M_+[0,-.030,.000],(.044,.018,.030),k=.014,bone='jaw',fur=0,rx=10)
    b.ell(M_+[0,-.005,.005],(.085,.0085,.062),k=.005,op=1)
    b.paint(M_+[0,.022,.022],(.076,.024,.046),col='#f2a07a',soft=.4)
    b.paint(M_+[0,-.030,.016],(.056,.022,.042),col='#e88c6a',soft=.4)
    b.paint(M_+[0,-.010,-.045],(.044,.020,.070),col='#5a2414',soft=.25)
    b.paint((.132,-.075,.420),(.052,.042,.060),col='#ff8a5a',soft=.8,m=True,amt=.6)
def paint(v,n,uv):
    t=sm((v[:,1]+.20)/.46)
    R=ramp(['#ffd88a','#ffb43a','#fb8f10','#e86604','#a03c04'],t);tail=sm((-v[:,2]-.25)/.35)[:,None];R=R*(1-tail*.35)+srgb('#f07818')*tail*.35
    return R
def whiskers(g,bones,v,f,W):
    V=[];F=[];Wt=[];C=[];o=0;names=[b['name'] for b in bones]
    for s in(1,-1):
        for p0,d,L,r in(((.050,-.080,.548),(.62,-.62,.10),.17,.0085),((.040,-.045,.565),(.55,-.05,.30),.085,.0065)):
            t=np.linspace(0,1,20);d=np.array(d);path=np.array(p0)+d*L*t[:,None]+np.c_[np.sin(t*2.6)*.03,-.05*t**2,-.05*t**1.6]*(L/.17);T=np.gradient(path,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
            S=np.cross(T,[0,1,0]);S/=np.linalg.norm(S,axis=1,keepdims=True);N=np.cross(S,T);q=np.linspace(0,2*math.pi,11);rr=r*(1-.72*t)*np.where(t>.97,.5,1)
            vv=np.concatenate([path+(S*math.cos(a)+N*math.sin(a))*rr[:,None] for a in q])*[s,1,1];ff=gridf(10,19);n=vn(vv,ff);c0=np.tile(path*[s,1,1],(11,1))
            if (n*(vv-c0)).sum()<0:ff=ff[:,::-1]
            V.append(vv);F.append(ff+o);o+=len(vv);C.append(np.tile(srgb('#ffc46a')*1,(len(vv),1))*(1-.35*np.tile(t,11))[:,None]);Wt.append(np.tile(np.eye(len(names))[names.index('head')],(len(vv),1)))
    v_=np.concatenate(V);f_=np.concatenate(F);x=np.zeros((len(v_),4));x[:,0]=np.tile(np.tile(np.linspace(0,1,20),11),4)*.6;x[:,3]=6
    g.add('whisk',v_,f_,vn(v_,f_),W=np.concatenate(Wt),C=np.concatenate(C),extra=x)
build(dict(name='carp',eye=E_,er=.070,mouth=M_,tail_z=-.605,tail_y=.032,chain=[.04,.23,-.14,-.37],pec=(.150,-.095,.125),pec_len=.27,pec_w=.075,tail_len=.42,fan=52,fork=.55,forkp=1.0,ped=.074,
  clay=clay,h=.0072,paint=paint,lo=(-.27,-.34,-.72),hi=(.27,.36,.68),ruffle=.016,tail_rays=18,extra=whiskers,
  dorsal=dict(z0=.20,z1=-.40,h=.17,lean=.10,rays=18,shape=lambda s:np.sin(np.clip(s*.80+.20,0,1)*math.pi)**.5*(1-.45*s)+.02),
  anal=dict(z0=-.22,z1=-.42,h=.12,lean=.09,rays=7,shape=lambda s:np.sin(np.clip(s*.9+.14,0,1)*math.pi)**.6*(1-.4*s)+.02),
  pelv=dict(z=.02,x=.045,L=.14),cT=['#ff9a1e','#ffb84a','#ffd890'],cD=['#f58a14','#ffb03a','#ffd488'],cP=['#ff9a24','#ffbe5a','#ffe0a0']))
