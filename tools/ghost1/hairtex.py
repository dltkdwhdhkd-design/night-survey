import numpy as np, cv2
rng=np.random.default_rng(2); H,W=2048,1024; SS=2
a=np.zeros((H*SS,W*SS),np.float32); col=np.zeros((H*SS,W*SS),np.float32)+.5; dep=np.zeros((H*SS,W*SS),np.float32)
def strand(x,y0,y1,amp,ph,w,shade,curl=0,x0=0,x1=1):
    t=np.linspace(0,1,60); xx=x+amp*np.sin(t*rng.uniform(2,5)+ph)*t+curl*t**3; xx=np.clip(xx,x0,x1); yy=y0+(y1-y0)*t
    p=np.stack([xx*W*SS,yy*H*SS],1).astype(np.int32)
    for k in range(59):
        ww=max(1,int(round(w*(1-.6*(k/59)**3)))); cv2.line(a,tuple(p[k].tolist()),tuple(p[k+1].tolist()),1.,ww,cv2.LINE_AA); cv2.line(col,tuple(p[k].tolist()),tuple(p[k+1].tolist()),float(shade),ww,cv2.LINE_AA)
for c in range(8):   # 젖어 뭉친 가닥 8종
    x0,x1=c/8+.006,(c+1)/8-.006; m=(x0+x1)/2; hw=(x1-x0)/2
    nc=rng.integers(3,6); cl=rng.uniform(-.75,.75,nc)
    for i in range(150):
        k=cl[rng.integers(nc)]; r=rng.normal()*.16; conv=k*.55; X=m+(rng.uniform(-.95,.95))*hw
        t=np.linspace(0,1,70); goal=m+(conv+r*.5)*hw; s=t**.8*(3-2*t**.8)*t**.8; xx=X*(1-s)+goal*s+hw*.10*np.sin(t*rng.uniform(4,9)+rng.random()*6)*t; xx=np.clip(xx,x0,x1); end=rng.uniform(.66,.745) if rng.random()<.75 else rng.uniform(.4,.7); yy=t*end
        p=np.stack([xx*W*SS,yy*H*SS],1).astype(np.int32); sh=rng.uniform(.15,1.); w=rng.choice([1,2,2,3])
        cv2.polylines(a,[p],False,1.,int(w),cv2.LINE_AA); cv2.polylines(col,[p],False,float(sh),int(w),cv2.LINE_AA)
for c in range(4):
    x0,x1=c/4+.02,(c+1)/4-.02
    for i in range([3,4,2,6][c]): strand(rng.uniform(x0,x1),.752,rng.uniform(.93,.998),.06,rng.random()*6,rng.choice([4,6,8]),rng.uniform(.3,1),rng.uniform(-.08,.08),x0,x1)
a=cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA); col=cv2.resize(col,(W,H),interpolation=cv2.INTER_AREA)
rgb=np.stack([col*34+8,col*30+8,col*30+9],-1); cv2.imwrite('t_hair.png',np.dstack([rgb[...,::-1],np.clip(a*1.25,0,1)*255]).astype(np.uint8))
