"""The rainbow fish of the grotto."""
from aqua_fish import *
E_=np.array([.138,.050,.292]);M_=np.array([0,-.085,.470])
def clay(b):
    b.ell((0,.0,.06),(.190,.285,.33),k=.10,bone='mid',fur=1)
    b.ell((0,.0,.235),(.185,.250,.235),k=.10,bone='head',fur=.0)
    b.ell((0,.012,-.20),(.120,.190,.25),k=.12,bone='t1',fur=1)
    b.ell((0,.03,-.42),(.052,.088,.17),k=.10,bone='tail',fur=.8)
    b.ell((.092,-.012,.190),(.108,.185,.135),k=.012,bone='head',m=True,fur=.0)      # gill covers
    b.ell((.098,-.075,.335),(.075,.066,.075),k=.06,bone='head',m=True,fur=0)         # cheeks
    b.cone((0,-.060,.34),(0,-.074,.455),.105,.044,k=.08,bone='head',fur=0)           # snout
    b.ell((0,.135,.30),(.10,.08,.12),k=.10,bone='head',fur=0)                        # brow dome
    b.ell(E_+[.012,0,.012],(.098,.095,.095),k=.030,m=True,op=1)                      # sockets
    b.ell(M_+[0,-.004,-.045],(.058,.024,.075),k=.014,op=1)                           # mouth cavity
    b.ell(M_+[0,.020,.012],(.050,.017,.029),k=.018,bone='head',fur=0,rx=-10)         # upper lip
    b.ell(M_+[.044,.013,-.012],(.024,.012,.022),k=.018,bone='head',fur=0,m=True,rz=24)
    b.ell(M_+[0,-.036,-.050],(.060,.030,.085),k=.030,bone='jaw',fur=0)
    b.ell(M_+[0,-.024,.004],(.046,.017,.029),k=.014,bone='jaw',fur=0,rx=10)
    b.ell(M_+[0,-.005,.005],(.085,.0085,.062),k=.005,op=1)
    b.paint(M_+[0,.024,.026],(.075,.024,.046),col='#f77a72',soft=.35)
    b.paint(M_+[0,-.024,.020],(.056,.022,.042),col='#ee6a68',soft=.35)
    b.paint(M_+[0,-.004,-.045],(.044,.020,.070),col='#5a1826',soft=.25)
    b.paint((.158,-.075,.345),(.060,.050,.060),col='#ff6f86',soft=.9,m=True,amt=.7)
    b.paint(E_+[0,0,0],(.120,.115,.11),col='#ff9a80',soft=.25,m=True,amt=.7)
def paint(v,n,uv):
    # rainbow runs from a peach face through gold, green and turquoise to violet
    t=(.40-v[:,2])/.92+ .10*np.sin(v[:,1]*9)+.05*np.sin(v[:,2]*17+v[:,1]*11)
    R=ramp(['#ff7a5c','#ff8a4a','#ffae2a','#c8d02a','#3cc45a','#12b0a8','#2a86e0','#6a52e0','#b040d8'],np.clip(t,0,1))
    belly=sm((-v[:,1]-.06)/.20)[:,None];R=R*(1-belly*.38)+srgb('#ffd9b8')*belly*.38
    back=sm((v[:,1]-.14)/.16)[:,None];R=R*(1-back*.18)
    return R
build(dict(name='fish',eye=E_,er=.090,mouth=M_,tail_z=-.545,tail_y=.032,chain=[.02,.17,-.13,-.33],pec=(.176,-.075,.085),pec_len=.33,pec_w=.085,tail_len=.62,fan=62,fork=.52,ped=.075,
  clay=clay,h=.0072,paint=paint,lo=(-.30,-.40,-.66),hi=(.30,.40,.60),ruffle=.030,tail_rays=24,
  dorsal=dict(z0=.20,z1=-.36,h=.20,lean=.15,rays=17,shape=lambda s:np.sin(np.clip(s*.92+.10,0,1)*math.pi)**.55*(1-.35*s)+.02),
  anal=dict(z0=-.14,z1=-.38,h=.15,lean=.12,rays=9,shape=lambda s:np.sin(np.clip(s*.9+.12,0,1)*math.pi)**.6*(1-.4*s)+.02),
  pelv=dict(z=.06,x=.05,L=.17),cT=['#8a6bea','#4fb0f0','#58e0b8','#ffe070','#ff9ac0'],cD=['#ff8a5c','#ffb04a','#ff7f9c'],cP=['#ffc45a','#ffd98a','#ff9d8a']))
