import numpy as np, cv2
from scipy.spatial import cKDTree as KD
_c={}
def per(h,w,sx,sy,seed):       # 이어지는 부드러운 잡음 (표준편차 1)
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.normal(size=(h,w)).astype(np.float32)); ky=np.fft.fftfreq(h)[:,None]*h; kx=np.fft.rfftfreq(w)[None]*w; o=np.fft.irfft2(f*np.exp(-((kx*sx/w)**2+(ky*sy/h)**2)*9.),s=(h,w)); return ((o-o.mean())/o.std()).astype(np.float32)
def fbm(h,w,s,seed,oc=6,g=.62,ax=(1,1)):
    o=0;a=1;t=0
    for k in range(oc): o=o+a*per(h,w,max(s*ax[0]/2**k,.6),max(s*ax[1]/2**k,.6),seed*31+k); t+=a*a; a*=g
    return (o/np.sqrt(t)).astype(np.float32)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cells(h,w,n,seed,warp=0,wn=None):
    r=np.random.default_rng(seed); p=r.random((n,2))*[w,h]; q=np.concatenate([p+[dx*w,dy*h] for dx in(-1,0,1) for dy in(-1,0,1)]); idx=np.tile(np.arange(n),9); y,x=np.mgrid[0:h,0:w].astype(np.float32)
    if warp: x=x+per(h,w,wn,wn,seed+5)*warp; y=y+per(h,w,wn,wn,seed+6)*warp
    d,i=KD(q).query(np.stack([x.ravel(),y.ravel()],1),k=2,workers=-1); return (d[:,1]-d[:,0]).reshape(h,w).astype(np.float32),idx[i[:,0]].reshape(h,w)
def mix(C,c,t): t=np.clip(t,0,1)[...,None]; return C*(1-t)+np.asarray(c,np.float32)*t
def save(name,C,H,Ro,mpp,n=1.,q=88,A=None,AO=None):   # H: 높이(m), mpp: 픽셀당 m
    gx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*mpp)*n; gy=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*mpp)*n; l=np.sqrt(gx*gx+gy*gy+1); N=np.dstack([-gx/l,gy/l,1/l]); C=np.clip(C,0,1); im=(C[...,::-1]*255).round().astype(np.uint8)
    if A is not None: im=np.dstack([im,(np.clip(A,0,1)*255).astype(np.uint8)])
    cv2.imwrite(f'out/{name}_c.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q]); cv2.imwrite(f'out/{name}_n.webp',((N[...,::-1]*.5+.5)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q]); cv2.imwrite(f'out/{name}_r.webp',(np.dstack([np.zeros_like(Ro),np.clip(Ro,.03,1),np.ones_like(Ro) if AO is None else AO])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,80])
