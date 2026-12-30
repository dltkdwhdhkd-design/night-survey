# 가닥 질감 16칸 : 0~5 빽빽한 속머리, 6~11 성근 겉머리, 12~15 한두 올 잔머리. 색(명암)+투명도와 결 노멀을 만든다
import numpy as np, cv2
rng=np.random.default_rng(12); W=H=2048; SX=4; SY=2; N=16; cw=W*SX//N; hh=H*SY
A=np.zeros((hh,W*SX),np.float32); Cc=np.zeros_like(A); Hh=np.zeros_like(A)
ty=np.linspace(0,1,220)
for c in range(N):
    n=(84,40,3)[0 if c<6 else 1 if c<12 else 2]; a=np.zeros((hh,cw),np.float32); s_=np.zeros_like(a); h_=np.zeros_like(a); nl=rng.integers(3,6) if c<12 else 1; lock=np.sort(rng.uniform(.14,.86,nl)); lw=rng.uniform(.10,.2,nl)
    for i in range(n):
        x0=rng.uniform(.05,.95) if c<12 else rng.uniform(.2,.8); j=abs(lock-x0).argmin(); go=lock[j]+rng.normal()*lw[j]*.42; k=rng.uniform(.35,1.) if c<12 else rng.uniform(0,.3); st=rng.uniform(.0,.35); s=np.clip((ty-st)/(1-st),0,1); s=s*s*(3-2*s)*k
        x=x0*(1-s)+go*s+rng.uniform(.004,.022)*np.sin(ty*rng.uniform(5,16)+rng.random()*6)*ty+rng.uniform(.0,.01)*np.sin(ty*rng.uniform(20,45)+rng.random()*6); x=np.clip(x,.03,.97)
        end=1. if rng.random()<.25 else rng.uniform(.45,1.); b0=0. if c<6 or rng.random()<.8 else rng.uniform(0,.1); w=rng.uniform(1.0,2.5)*SX/2.2; sh=np.clip(rng.normal(.58,.27),.12,1.); m=(ty<=end)&(ty>=b0); p=np.stack([x[m]*cw,ty[m]*(hh-1)],1); z=rng.random()
        L=len(p); 
        for q in range(0,L-1,6):
            f=1-.65*(p[q,1]/hh/end)**4; ww=max(1,int(round(w*f))); seg=np.round(p[q:q+8]*8).astype(np.int32)
            cv2.polylines(a,[seg],False,1.,ww,cv2.LINE_AA,3); cv2.polylines(s_,[seg],False,float(sh*(.85+.3*np.sin(q*.05+z*6))),ww,cv2.LINE_AA,3); cv2.polylines(h_,[seg],False,float(z),ww,cv2.LINE_AA,3)
    A[:,c*cw:(c+1)*cw]=a; Cc[:,c*cw:(c+1)*cw]=s_; Hh[:,c*cw:(c+1)*cw]=h_
rs=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA); al=rs(A); co=rs(Cc)/np.maximum(al,.02); hm=rs(Hh)/np.maximum(al,.02)*np.minimum(1,al*1.2)
# 투명한 곳에도 색을 채워 가장자리가 하얘지지 않게
m=al>.05; bl=cv2.blur(np.where(m,co,0),(9,9))/np.maximum(cv2.blur(m.astype(np.float32),(9,9)),1e-3); co=np.where(m,co,np.where(bl>0,bl,.5)); co=np.clip(co,.1,1)
rgb=np.stack([co*co*44+3,co*co*37+3,co*co*35+3.5],-1); cv2.imwrite('t_hair.png',np.dstack([rgb[...,::-1],np.clip(al*1.25,0,1)*255]).round().astype(np.uint8))
gx=(np.roll(hm,-1,1)-np.roll(hm,1,1))*1.5; nn=np.dstack([-gx,np.zeros_like(gx),np.ones_like(gx)]); nn/=np.linalg.norm(nn,axis=2,keepdims=True); cv2.imwrite('out/hair_n.webp',((nn[...,::-1]*.5+.5)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,82]); cv2.imwrite('out/hair_c.webp',cv2.imread('t_hair.png',-1),[cv2.IMWRITE_WEBP_QUALITY,86])
