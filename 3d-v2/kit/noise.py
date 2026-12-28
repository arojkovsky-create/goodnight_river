import numpy as np, math
from numba import njit, prange
@njit(inline='always')
def _h(x,y,z,s):
    n=(x*374761393+y*668265263+z*2147483647+s*1274126177)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffffff)/0xffffff*2-1
@njit(parallel=True)
def noise(P,s=0):
    r=np.empty(len(P))
    for i in prange(len(P)):
        x,y,z=P[i]; X=int(math.floor(x));Y=int(math.floor(y));Z=int(math.floor(z));fx=x-X;fy=y-Y;fz=z-Z
        u=fx*fx*fx*(fx*(fx*6-15)+10);v=fy*fy*fy*(fy*(fy*6-15)+10);w=fz*fz*fz*(fz*(fz*6-15)+10);t=0.
        for a in range(2):
            for b in range(2):
                for c in range(2): t+=_h(X+a,Y+b,Z+c,s)*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
        r[i]=t
    return r
def fbm(P,o=4,s=0,g=.5,ridge=False):
    P=np.asarray(P,float);r=0;a=1;t=0
    for i in range(o):
        n=noise(P*2**i+17.3*i,s+i); 
        if ridge: n=1-2*np.abs(n)
        r=r+a*n;t+=a;a*=g
    return r/t
