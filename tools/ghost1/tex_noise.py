import numpy as np
from numba import njit,prange
@njit(cache=True)
def _h(x,y,z,s): 
    n=(x*374761393+y*668265263+z*1274126177+s*982451653)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; n=(n^(n>>16))&0xffffffff; return n/4294967295.
@njit(parallel=True,cache=True)
def vnoise(P,s):
    o=np.empty(len(P),np.float32)
    for i in prange(len(P)):
        x,y,z=P[i]; a=int(np.floor(x));b=int(np.floor(y));c=int(np.floor(z)); u=x-a;v=y-b;w=z-c; u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);w=w*w*w*(w*(w*6-15)+10); r=0.
        for dx in(0,1):
            for dy in(0,1):
                for dz in(0,1): r+=_h(a+dx,b+dy,c+dz,s)*(u if dx else 1-u)*(v if dy else 1-v)*(w if dz else 1-w)
        o[i]=r
    return o
@njit(parallel=True,cache=True)
def voro(P,s):
    o=np.empty((len(P),3),np.float32)
    for i in prange(len(P)):
        x,y,z=P[i]; a=int(np.floor(x));b=int(np.floor(y));c=int(np.floor(z)); f1=9.;f2=9.;idv=0.
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                for dz in(-1,0,1):
                    q=(a+dx,b+dy,c+dz); X=q[0]+_h(*q,s)-x;Y=q[1]+_h(*q,s+1)-y;Z=q[2]+_h(*q,s+2)-z; d=X*X+Y*Y+Z*Z
                    if d<f1: f2=f1;f1=d;idv=_h(*q,s+3)
                    elif d<f2: f2=d
        o[i,0]=np.sqrt(f1);o[i,1]=np.sqrt(f2);o[i,2]=idv
    return o
def fbm(P,f,oc=4,s=0,g=.5):
    r=0;a=1;t=0
    for k in range(oc): r=r+a*vnoise((P*f*2**k).astype(np.float64),s+k*7);t+=a;a*=g
    return r/t

def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
