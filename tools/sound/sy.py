# 소리 합성 도구 (44.1kHz)
import numpy as np, scipy.signal as ss
from numba import njit
SR=44100
def rg(s): return np.random.default_rng(s)
def T(d): return np.arange(int(d*SR))/SR
def bp(x,a,b,o=2): return ss.sosfilt(ss.butter(o,[max(a,10)/(SR/2),min(b,SR*.49)/(SR/2)],'band',output='sos'),x,axis=0)
def lp(x,f,o=2): return ss.sosfilt(ss.butter(o,min(f,SR*.49)/(SR/2),output='sos'),x,axis=0)
def hp(x,f,o=2): return ss.sosfilt(ss.butter(o,f/(SR/2),'high',output='sos'),x,axis=0)
def noise(n,r): return r.normal(size=n)
def brown(n,r): x=np.cumsum(r.normal(size=n)); x=hp(x,18); return x/np.abs(x).max()
def slow(n,hz,r,lo=0,hi=1):       # 느리게 떠도는 값
    k=int(n/SR*hz)+4; p=r.random(k); t=np.linspace(1,k-2.001,n); i=t.astype(int); f=t-i; f=f*f*(3-2*f); return lo+(hi-lo)*(p[i]*(1-f)+p[i+1]*f)
def slowl(n,hz,r,lo=0,hi=1):      # 이어지는(반복용) 떠도는 값
    k=max(3,int(round(n/SR*hz))); p=r.random(k); t=np.arange(n)/n*k; i=t.astype(int)%k; f=t-np.floor(t); f=f*f*(3-2*f); return lo+(hi-lo)*(p[i]*(1-f)+p[(i+1)%k]*f)
def env(n,a,d,p=3.): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-5))*np.exp(-np.maximum(t-a,0)/d*p)
def fade(x,a=.005,b=.02):
    x=x.copy(); i,j=int(a*SR),int(b*SR); w=np.linspace(0,1,i); v=np.linspace(1,0,j)
    if x.ndim==2: w=w[:,None];v=v[:,None]
    x[:i]*=w; x[-j:]*=v; return x
def modes(d,fs,am,dec,r=None,jit=0):  # 두드린 물체의 울림
    t=T(d); o=np.zeros(len(t))
    for f,a,q in zip(fs,am,dec):
        if jit: f=f*(1+r.normal()*jit)
        o+=a*np.sin(2*np.pi*f*t+(r.random()*6.28 if r is not None else 0))*np.exp(-t/q)
    return o
def ir(d,r,damp=3500,pre=.012,early=9,size=1.):   # 울림
    n=int(d*SR); t=np.arange(n)/SR; o=np.zeros((n,2))
    for c in(0,1):
        x=r.normal(size=n)*np.exp(-t*6.9/d); b=lp(x,damp,1); b2=lp(x,damp*.35,1); w=np.clip(t/d*2.5,0,1); y=b*(1-w)+b2*w; y[:int(pre*SR)]=0
        for k in range(early): i=int((pre+r.random()*.055*size)*SR); y[i]+=r.choice([-1,1])*4.5*np.exp(-i/SR/.05)
        o[:,c]=y
    return o/np.sqrt((o**2).sum(0).mean())
def conv(x,h,wet=.4,dry=1.,tail=True):
    x=x if x.ndim==2 else np.c_[x,x]; w=np.stack([ss.fftconvolve(x[:,c],h[:,c]) for c in(0,1)],1); o=w*wet; o[:len(x)]+=x*dry; return o if tail else o[:len(x)]
def convl(x,h,wet=.4,dry=1.):     # 이어지는 울림
    x=x if x.ndim==2 else np.c_[x,x]; n=len(x); H=np.zeros((n,2)); m=min(n,len(h)); H[:m]=h[:m]; return dry*x+wet*np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(H,axis=0),n,axis=0)
@njit(cache=True)
def reson(x,f,q,sr):              # 시간에 따라 변하는 공명 (사람 목소리 모양)
    y=np.zeros(len(x)); a=0.;b=0.
    for i in range(len(x)):
        w=2*np.pi*f[i]/sr; r=np.exp(-np.pi*f[i]/q[i]/sr); g=(1-r)*np.sqrt(1-2*r*np.cos(2*w)+r*r); v=g*x[i]+2*r*np.cos(w)*a-r*r*b; b=a; a=v; y[i]=v
    return y
def glot(f0,r,jit=.012,shim=.12,rough=0.,op=.62):     # 성대 소리
    n=len(f0); j=1+jit*(slow(n,38,r,-1,1)+.6*slow(n,130,r,-1,1)); ph=np.cumsum(f0*j)/SR; p=ph%1.; k=np.floor(ph).astype(int); am=1+shim*r.normal(size=k.max()+2)[k]
    if rough: am*=1-rough*((k%2)==0)*slow(n,7,r,.3,1)
    y=np.where(p<op,np.sin(np.pi*p/op)**2*(1-.0*p),0.)*am; y=np.diff(y,prepend=0)*SR/900; return y
def voice(f0,form,r,breath=.15,**k):       # form: [(주파수 배열, q, 세기)]
    n=len(f0); g=glot(f0,r,**k); b=hp(r.normal(size=n),700,1)*.35; s=g*(1-breath)+b*breath*(1.0+.6*np.maximum(g,0)); o=np.zeros(n)
    for f,q,a in form: f=np.broadcast_to(np.asarray(f,float),(n,)).copy(); o+=a*reson(s,f,np.full(n,float(q)),SR)
    return o
def curve(n,pts): p=np.array(pts,float); return np.interp(np.arange(n)/n,p[:,0],p[:,1])
def norm(x,pk=.9): return x/(np.abs(x).max()+1e-9)*pk
def rms(x,db): x=x/(np.sqrt((x**2).mean())+1e-9)*10**(db/20); return np.tanh(x*1.05)/1.05 if np.abs(x).max()>.95 else x
def loopx(x,xf):                  # 앞뒤를 겹쳐 이어지게
    m=int(xf*SR); w=np.linspace(0,np.pi/2,m)[:,None] if x.ndim==2 else np.linspace(0,np.pi/2,m); o=x[:-m].copy(); o[:m]=x[:m]*np.sin(w)+x[-m:]*np.cos(w); return o
def add(o,x,at,g=1.,pan=0.):
    i=int(at*SR)%len(o); x=x if x.ndim==2 else np.c_[x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)]*1.2; n=len(x); k=np.arange(i,i+n)%len(o); np.add.at(o,k,x*g)
