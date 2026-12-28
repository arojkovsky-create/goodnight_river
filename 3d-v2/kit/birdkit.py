"""Extra clay helper for birds: one smooth tube through many points (necks), split into short cones so no joint shows."""
from sculpt import *
from scipy.interpolate import PchipInterpolator,CubicSpline
def neck(b,pts,rad,bones_at,n=18,k=.035,flow=(0,-1,-.15),fur=None):
    P=np.array(pts,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t/=t[-1];c=CubicSpline(t,P);r=PchipInterpolator(t,rad);s=np.linspace(0,1,n+1)
    for i in range(n):
        m=(s[i]+s[i+1])/2; nm=[x for x in bones_at if x[1]<=m+1e-6][-1][0]
        b.cone(c(s[i]),c(s[i+1]),float(r(s[i])),float(r(s[i+1])),k=k,bone=nm,flow=flow,fur=fur)
