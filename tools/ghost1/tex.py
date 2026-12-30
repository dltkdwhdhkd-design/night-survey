import numpy as np,cv2,pickle,sys
from numba import njit,prange
from scipy.spatial import cKDTree as KD
from body import *
import builtins
D=pickle.load(open('parts.pkl','rb')); PT=D['parts']; [p.__setitem__('P',p['P0']) for p in PT.values() if 'P0' in p]; rng=np.random.default_rng(5); nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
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
@njit(cache=True)
def raster(U,A,n,wrap):
    C=A.shape[2]; O=np.zeros((n,n,C),np.float32); M=np.zeros((n,n),np.uint8); Z=np.full((n,n),-1e9,np.float32)
    for t in range(len(U)):
        u=U[t,:,0]*n-.5; v=U[t,:,1]*n-.5; d=(u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0])
        if abs(d)<1e-9: continue
        for y in range(int(np.floor(v.min())),int(np.ceil(v.max()))+1):
            if y<0 or y>=n: continue
            for x in range(int(np.floor(u.min())),int(np.ceil(u.max()))+1):
                w1=((x-u[0])*(v[2]-v[0])-(u[2]-u[0])*(y-v[0]))/d; w2=((u[1]-u[0])*(y-v[0])-(x-u[0])*(v[1]-v[0]))/d; w0=1-w1-w2
                if w0<-.02 or w1<-.02 or w2<-.02: continue
                X=x%n if wrap else x
                if X<0 or X>=n: continue
                z=w0*A[t,0,C-1]+w1*A[t,1,C-1]+w2*A[t,2,C-1]
                if z>Z[y,X]:
                    Z[y,X]=z;M[y,X]=1
                    for c in range(C): O[y,X,c]=w0*A[t,0,c]+w1*A[t,1,c]+w2*A[t,2,c]
    return O,M
def vn(p):
    P,F=p['P'],np.array(p['F']); N=np.zeros_like(P); n=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]); [np.add.at(N,F[:,k],n) for k in range(4)]; return nrm(N)
HC=D['HC']; eL,eR=D['eye']['L'],D['eye']['R']
def maps(name,n,wrap=False,rad=None):
    p=PT[name]; F=np.array(p['F']); N=vn(p); z=np.linalg.norm(p['P'][:,[0,2]]-[0,HC[2]-.2],axis=1) if rad else np.zeros(len(N))
    cv_=p['cav']/np.percentile(abs(p['cav']),90,axis=0); A=np.c_[p['P'],N,cv_,z].astype(np.float64); T=np.r_[F[:,[0,1,2]],F[:,[0,2,3]]]; U=np.r_[p['UV'][:,[0,1,2]],p['UV'][:,[0,2,3]]].copy(); U[...,1]=1-U[...,1]
    O,M=raster(U,A[T],n,wrap); return O[...,:3],nrm(O[...,3:6]),M>0,O[...,6:8]
def finish(n,Pm,Nm,M,h,col,rough,name,strength=1.):
    # 높이 → 노멀 (실제 길이 기준 기울기)
    def fill(a):
        a=a.copy(); m=M.astype(np.uint8)
        for _ in range(12):
            k=cv2.blur(m.astype(np.float32),(3,3)); b=cv2.blur(a*(m[...,None] if a.ndim==3 else m).astype(np.float32),(3,3)); q=(m==0)&(k>0)
            a[q]=(b[q].T/k[q]).T; m[q]=1
        return a
    Hm=fill(h.astype(np.float32)); Pf=fill(Pm.astype(np.float32)); 
    du=(np.roll(Hm,-1,1)-np.roll(Hm,1,1)); dv=(np.roll(Hm,-1,0)-np.roll(Hm,1,0)); lu=np.linalg.norm(np.roll(Pf,-1,1)-np.roll(Pf,1,1),axis=2); lv=np.linalg.norm(np.roll(Pf,-1,0)-np.roll(Pf,1,0),axis=2); ok=(lu>1e-6)&(lu<.05)&(lv>1e-6)&(lv<.05)
    gx=np.where(ok,du/np.maximum(lu,1e-5),0)*strength; gy=np.where(ok,dv/np.maximum(lv,1e-5),0)*strength; gx=np.clip(gx,-2.2,2.2);gy=np.clip(gy,-2.2,2.2)
    nm=nrm(np.dstack([-gx,gy,np.ones_like(gx)])); C=fill(np.clip(col,0,1).astype(np.float32)); Ro=fill(np.clip(rough,0.04,1).astype(np.float32))
    cv2.imwrite(f'out/{name}_c.webp',(C[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite(f'out/{name}_n.webp',((nm[...,::-1]*.5+.5)*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93])
    cv2.imwrite(f'out/{name}_r.webp',(np.dstack([np.zeros_like(Ro),Ro,np.ones_like(Ro)])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
# ── 핏줄 : 살갗 위를 기어가며 갈라지는 선
SP=np.concatenate([PT[k]['P'] for k in('head','limbs','torso')]); SN=np.concatenate([vn(PT[k]) for k in('head','limbs','torso')]); skd=KD(SP)
def vein(p,dirv,ln,w,depth=0,out=None):
    p=np.array(p,float); v=np.array(dirv,float); st=.02; n=int(ln/st); f=rng.random()*9
    for i in range(n):
        v=v+rng.normal(size=3)*.30+np.array([np.sin(i*.21+f),np.cos(i*.17+f),np.sin(i*.13)])*.10; _,ix=skd.query(p,k=4); nn=nrm(SN[ix].mean(0)); v=nrm(v-nn*(v@nn)); p=p+v*st; p=p-nn*((p-SP[ix].mean(0))@nn)
        ww=w*(1-.75*i/n); out.append((*p,ww))
        if depth<4 and rng.random()<.055: a=rng.uniform(.5,1.1)*rng.choice([-1,1]); vein(p,v*np.cos(a)+np.cross(nn,v)*np.sin(a),ln*rng.uniform(.35,.65)*(1-i/n*.5),ww*.72,depth+1,out)
VN=[]
for e,s in((eL,1),(eR,-1)):
    for a in np.linspace(0,2*np.pi,13)[:-1]:
        d=np.array([np.cos(a),np.sin(a),0]); 
        if d[1]>.8 and rng.random()<.5: continue
        vein(e+d*.24+[0,0,.12],d,rng.uniform(.5,1.05),rng.uniform(.010,.018),0,VN)
    for k in range(3): vein([s*.62,e[1]+rng.uniform(.0,.5),1.15],[0,1,-.5],1.0,.016,0,VN)
    for k in range(5): vein([s*rng.uniform(.1,.55),8.4+rng.random()*.4,1.1],[s*rng.uniform(-.2,.6),1,-.2],1.5,.020,0,VN)
    for k in range(4): vein([s*rng.uniform(.2,.9),8.3,1.],[s*1,rng.uniform(-.6,.2),0],1.0,.02,0,VN)
for k in range(8): x=rng.uniform(-.3,.3); vein([x,eL[1]-.95,1.75],[x*2,-1,0],.6,.012,0,VN)
Bn={b['name']:b for b in D['bones']}
for sd in 'LR':
    w,el=Bn[f'wrist.{sd}']['pos'],Bn[f'lowerarm01.{sd}']['pos']
    for f in range(2,6): m=Bn[f'finger{f}-1.{sd}']['pos']; vein(m+[0,.12,0],w-m,1.6,.020,0,VN); vein(w+rng.normal(size=3)*.12+[0,.1,0],el-w,2.4,.024,0,VN)
    ft=Bn[f'foot.{sd}']['pos']
    for f in range(5): vein(ft+[rng.uniform(-.3,.3),-.3,.4],[rng.uniform(-.4,.4),-.3,1],1.6,.022,0,VN); vein(ft+[rng.uniform(-.3,.3),.4,.2],[rng.uniform(-.3,.3),1,0],3.0,.024,0,VN)
_v=np.array(VN); _d=np.linalg.norm(np.diff(_v[:,:3],axis=0),axis=1)<.03; _o=[_v]
for _k in(.25,.5,.75): _o.append((_v[:-1]*(1-_k)+_v[1:]*_k)[_d])
VN=np.concatenate(_o); vkd=KD(VN[:,:3]); print('vein pts',len(VN))
def lerp(a,b,t): t=np.clip(t,0,1)[:,None]; return a*(1-t)+np.asarray(b)*t
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gd(P,c,s): return np.exp(-(((P-c)/s)**2).sum(1))
import json
CAM=json.load(open('/home/claude/night-survey/art/guide/cameras.json')); IMG={k:cv2.imread(f'paint/{k}_paint.png')[...,::-1].astype(np.float32)/255. for k in CAM}
def bil(im,u,v):
    h,w=im.shape[:2]; m=cv2.remap(im,(u*w-.5).astype(np.float32).reshape(1,-1) if len(u)<32000 else (u*w-.5).astype(np.float32).reshape(-1,1)[:0].reshape(0,1),(v*h-.5).astype(np.float32).reshape(1,-1) if len(u)<32000 else np.zeros((0,1),np.float32),cv2.INTER_LINEAR) if len(u)<32000 else None
    if m is not None: return m.reshape(len(u),-1)
    o=[]
    for i in range(0,len(u),30000): o.append(bil(im,u[i:i+30000],v[i:i+30000]))
    return np.concatenate(o)
def depthmap(cam,parts,flip,n=1024):
    c,r_,u_=(np.array(cam[k],float) for k in('c','right','up')); fw=np.cross(r_,u_); T=[];A=[]
    for k in parts:
        P=PT[k]['P']*([-1,1,1] if flip else [1,1,1]); F=np.array(PT[k]['F']); q=np.c_[(P-c)@r_/cam['half']*.5+.5,.5-(P-c)@u_/cam['half']*.5]; d=(P-c)@fw; 
        for t in([0,1,2],[0,2,3]): T.append(q[F[:,t]]); A.append(d[F[:,t]][...,None])
    O,M_=raster(np.concatenate(T),np.concatenate(A).astype(np.float64),n,False); D_=np.where(M_>0,O[...,0],-9.); return D_
def project(P,N,name,flip,parts,k=3.,lo=.12,tol=.09):
    cam=CAM[name]; f=np.array([-1,1,1.]) if flip else np.ones(3); p=P*f; n=N*f; c,r_,u_=(np.array(cam[x],float) for x in('c','right','up')); fw=np.cross(r_,u_); u=(p-c)@r_/cam['half']*.5+.5; v=.5-(p-c)@u_/cam['half']*.5; ins=(u>.004)&(u<.996)&(v>.004)&(v<.996); D_=depthmap(cam,parts,flip); d=(p-c)@fw; dd=bil(cv2.erode(D_,np.ones((3,3)))[...,None],np.clip(u,0,1),np.clip(v,0,1))[:,0]; vis=1-sst(tol*.5,tol,dd-d)
    im=IMG[name]; col=bil(im,np.clip(u,0,1),np.clip(v,0,1)); bg=1-sst(.01,.05,np.abs(col-.502).max(1)); mk=(np.abs(im-.502).max(2)<.02).astype(np.uint8); mk=cv2.morphologyEx(mk,cv2.MORPH_OPEN,np.ones((9,9))); edge=bil(cv2.GaussianBlur(cv2.dilate(mk,np.ones((7,7))).astype(np.float32),(0,0),3)[...,None],np.clip(u,0,1),np.clip(v,0,1))[:,0]
    w=sst(lo,.75,n@fw)**1.*np.clip(n@fw,0,1)**k*vis*ins*(1-sst(.05,.5,edge)); lum=im.mean(2); det=lum-cv2.GaussianBlur(lum,(0,0),7); return col,w,bil(det[...,None],np.clip(u,0,1),np.clip(v,0,1))[:,0]
def paint(P,N,col,h,views,parts):
    C=np.zeros_like(col);S=np.zeros(len(P));D_=np.zeros(len(P))
    for nm,fl,sel in views: c,w,d=project(P,N,nm,fl,parts); w=w*sel; C+=c*w[:,None];S+=w;D_+=d*w
    ok=S>1e-4; C[ok]/=S[ok,None];D_[ok]/=S[ok]; a=sst(.002,.05,S); g=ok&(a>.9)
    lo=lambda x:x.mean(0); m0,s0=col[g].mean(0),col[g].std(0); m1,s1=C[g].mean(0),C[g].std(0); base=np.clip((col-m0)/s0*np.minimum(s1,s0)*.55+m1,.02,1)          # 그림이 닿지 않는 곳도 같은 색조로
    print('  그림이 덮은 비율',round(float(a.mean()),2)); return base*(1-a[:,None])+C*a[:,None],h*(1-.72*a)+D_*.022*a,a,(m0,s0,m1,s1)
STAT={}
def skin(name,n,wrap=False,rad=None):
    Pm,Nm,M,Cv=maps(name,n,wrap,rad); cva,cvb=Cv[M].T; P=Pm[M].astype(np.float64); Nn=Nm[M]; print(name,len(P),flush=True); L=len(P)
    big=fbm(P,1.3,4,1); mid=fbm(P,4.5,4,2); fine=fbm(P,16,4,3); mic=vnoise(P*62,4); mott=fbm(P+fbm(P,2,3,9)[:,None]*.6,2.6,4,5)
    col=np.tile(np.array([.625,.605,.545]),(L,1)); col=lerp(col,[.53,.535,.50],sst(.46,.70,big)); col=lerp(col,[.69,.675,.625],sst(.50,.72,mid)*.55)
    col=lerp(col,[.33,.27,.32],sst(.52,.70,mott)*.62); col=lerp(col,[.31,.32,.27],sst(.60,.78,fbm(P,3.1,4,21))*.34)       # 시반, 푸른 이끼빛
    col*=(1+(fine-.5)*.34+(mic-.5)*.10)[:,None]
    ro=.60+.16*(fine-.5)-.10*sst(.45,.7,mid); h=(fine-.5)*.0030+(mid-.5)*.0065
    v1=voro(P*np.array([30,30,30.]),40); pore=np.exp(-(v1[:,0]/.20)**2); h-=pore*.0036; col*=(1-.16*pore)[:,None]
    v2=voro(P*13+fbm(P,9,2,60)[:,None]*1.0,50); wr=1-sst(0,.10,v2[:,1]-v2[:,0]); h-=wr*.0026                               # 잔주름 그물
    # 말라 갈라진 살
    face=lambda c,s:gd(P,c,s)
    dry=np.zeros(L)
    if name=='head':
        m=np.array([0,eL[1]-.78,1.85])
        for e in(eL,eR): dry=np.maximum(dry,.75*sst(.25,.9,gd(P,e+[0,-.05,.1],(.34,.32,.7))))
        dry=np.maximum(dry,sst(.2,.9,gd(P,m,(.42,.26,.8)))); dry=np.maximum(dry,.35*sst(.56,.72,mott))
    else: dry=.55*sst(.50,.66,mott)
    q=P*5.2+np.stack([fbm(P,5,3,70+k) for k in range(3)],1)*1.3; v3=voro(q,80); edge=v3[:,1]-v3[:,0]; ck=(1-sst(.0,.075,edge))*dry; ck2=(1-sst(0,.05,(lambda v:v[:,1]-v[:,0])(voro(q*2.6,90))))*dry*.6; crack=np.maximum(ck,ck2)
    h-=crack*.020; h+=dry*(v3[:,2]-.5)*.012*sst(0,.2,edge); col=lerp(col,[.075,.045,.045],crack*.88); ro+=crack*.2
    # 핏줄
    dd,ii=vkd.query(P,distance_upper_bound=.09); ok=np.isfinite(dd); vv=np.zeros(L); vs=np.zeros(L); w=VN[np.minimum(ii,len(VN)-1),3]; vv[ok]=np.exp(-(dd[ok]/w[ok])**2); vs[ok]=np.exp(-(dd[ok]/(w[ok]*2.6))**2)
    col=lerp(col,[.17,.13,.21],vv*.74); col=lerp(col,[.30,.25,.33],vs*.30); h+=vv*w*.55
    if name=='head':
        for e,s in((eL,1),(eR,-1)):
            r=np.linalg.norm((P-e)*[.88,1.12,.35],axis=1); an=np.arctan2(P[:,1]-e[1],(P[:,0]-e[0])*s); r2=r+.07*(fbm(P,7,3,30)-.5)
            col=lerp(col,[.20,.135,.155],(1-sst(.17,.42,r2))*.66); col=lerp(col,[.045,.018,.020],(1-sst(.15,.215,r2))*.90); ro-=(1-sst(.15,.26,r))*.32
            rw=np.sin(an*23+fbm(P,6,3,33)*7)*sst(.18,.28,r)*(1-sst(.30,.62,r)); h+=rw*.0016; col*=(1-.12*np.clip(-rw,0,1))[:,None]
            # 눈에서 흘러 마른 검은 자국
            for k in range(4):
                x0=e[0]+rng.uniform(-.12,.13); ln=rng.choice([.28,.45,.8,1.5])*rng.uniform(.8,1.2); y=e[1]-.12-P[:,1]; xx=x0+.035*np.sin(P[:,1]*7+k*2)+.03*(vnoise(P*[0,9,0]+k*31,3)-.5); ww=rng.uniform(.007,.017)*(1-.5*np.clip(y/ln,0,1))
                dr=np.exp(-((P[:,0]-xx)/ww)**2)*sst(0,.05,y)*(1-sst(ln*.75,ln,y))*(P[:,2]>.9); col=lerp(col,[.030,.012,.013],dr*(.60+.4*fine)); ro-=dr*.28; h+=dr*.004
        dm=(P-m)*[.92,1.35,.5]; r=np.linalg.norm(dm,axis=1)+.05*(fbm(P,8,3,35)-.5)
        lip=(1-sst(.15,.29,r)); col=lerp(col,[.16,.095,.12],lip*.80); lc=np.sin(P[:,0]*88+fbm(P,9,3,36)*5)*np.exp(-((P[:,1]-m[1])/.13)**2)*(abs(P[:,0])<.42); h+=lc*.0085*lip; col*=(1-.35*np.clip(-lc,0,1)*lip)[:,None]; ro-=lip*.12
        for k in range(6):
            x0=rng.uniform(-.30,.30); ln=rng.uniform(.2,1.1); y=m[1]-.07-P[:,1]; xx=x0+.03*np.sin(P[:,1]*6+k); ww=rng.uniform(.008,.019); dr=np.exp(-((P[:,0]-xx)/ww)**2)*sst(0,.05,y)*(1-sst(ln*.7,ln,y))*(P[:,2]>.85); col=lerp(col,[.028,.012,.012],dr*(.55+.4*fine)); ro-=dr*.26
        pass
        q_=P-HC; ph=np.abs(np.arctan2(q_[:,0],q_[:,2])); ln_=np.interp(ph,[0,.35,.7,1.1,1.55,1.9,2.4,3.15],[.95,.90,.74,.30,.08,-.05,-.58,-.84])+(eL[1]+eR[1])/2; ear=(abs(P[:,0])>.70)&(P[:,1]<eL[1]+.15)&(P[:,2]>.35); sca=sst(-.10,.10,P[:,1]-ln_+(fine-.5)*.35)*(~ear); col=lerp(col,[.035,.030,.030],sca*.93); ro+=sca*.1
    if name=='limbs':
        tip=np.zeros(L)
        for sd in 'LR':
            for f in range(1,6):
                a=Bn[f'finger{f}-1.{sd}']['pos'];b=Bn[f'finger{f}-3.{sd}']['tail']; ax=b-a; t=((P-a)@ax)/(ax@ax); dl=np.linalg.norm(P-a-np.clip(t,0,1.1)[:,None]*ax,axis=1); k=(dl<.16); tip=np.maximum(tip,k*sst(.12,1.0,t+.35*(mid-.5)))
                for j in(2,3): c=Bn[f'finger{f}-{j}.{sd}']['pos']; r=np.linalg.norm(P-c,axis=1); axn=nrm(ax); al=(P-c)@axn; cr=np.sin(al*115)*np.exp(-(r/.12)**2); h+=cr*.009; col*=(1-.22*np.clip(-cr,0,1))[:,None]; col=lerp(col,[.36,.20,.20],np.exp(-(r/.10)**2)*.25)
        hand=P[:,1]>-1; col=lerp(col,[.060,.045,.050],tip*.93*hand); ro-=tip*.10*hand
        foot=~hand; mud=foot*sst(.38,.62,fbm(P,3.2,5,44)+.42*sst(-6.6,-8.15,P[:,1])-.10); col=lerp(col,[.085,.060,.040],mud*.90); h+=mud*(.012+.03*(fbm(P,22,3,45)-.5)); ro+=mud*.18-.3*mud*sst(.55,.7,mid); toe=foot*sst(1.2,1.9,P[:,2]); col=lerp(col,[.10,.07,.08],toe*.6)
    if name=='torso':
        mud=sst(.40,.66,fbm(P,2.4,5,44)+.35*sst(-4,-7,P[:,1])-.12)*(P[:,1]<0); col=lerp(col,[.10,.075,.05],mud*.75); ro+=mud*.12
    if name=='head': col,h,cov,STAT['h']=paint(P,Nn,col,h,[('face_front',0,1.),('face_side',0,(P[:,0]<.25)*1.),('face_side',1,(P[:,0]>-.25)*1.)],['head','torso']); k_=(1-cov)*np.maximum(sst(eL[1]+.75,eL[1]+1.0,P[:,1]),sst(.55,.30,P[:,2])*sst(eL[1]-.9,eL[1]-.6,P[:,1])); col=lerp(col,np.array([.265,.225,.230])*(.72+.56*mott)[:,None],k_)
    if name=='limbs':
        hd=(P[:,1]>-1)*1.; col2,h2,cov,STAT['l']=paint(P,Nn,col,h,[('hand_back',0,hd*(P[:,0]>0)),('hand_palm',0,hd*(P[:,0]>0)),('hand_back',1,hd*(P[:,0]<0)),('hand_palm',1,hd*(P[:,0]<0))],['limbs','torso']); m0,s0,m1,s1=STAT['l']; m0h,s0h,m1h,s1h=STAT['h']; ft=np.clip((col-m0)/s0*s0*.8+m1h*.93,.02,1); mudk=np.clip((.34-col.mean(1))/.2,0,1)[:,None]; ft=ft*(1-mudk)+col*mudk; k=hd[:,None]; col=col2*k+ft*(1-k); h=h2*hd+h*(1-hd)
    if name=='torso':
        m0h,s0h,m1h,s1h=STAT['h']; c1,h1,cov,_=paint(P,Nn,col,h,[('face_front',0,(P[:,1]>8.6)*1.),('face_side',0,((P[:,0]<.25)&(P[:,1]>8.6))*1.),('face_side',1,((P[:,0]>-.25)&(P[:,1]>8.6))*1.),('hand_back',0,(P[:,0]>3)*1.),('hand_palm',0,(P[:,0]>3)*1.),('hand_back',1,(P[:,0]<-3)*1.),('hand_palm',1,(P[:,0]<-3)*1.)],['head','torso','limbs']); base=np.clip((col-m0h)*.8+m1h*.95,.02,1); mudk=np.clip((.32-col.mean(1))/.2,0,1)[:,None]; base=base*(1-mudk)+col*mudk; k=(cov*sst(8.55,9.1,np.where(P[:,1]>7,P[:,1],99)))[:,None]; col=base*(1-k)+c1*k; h=h*(1-k[:,0]*.7)+h1*k[:,0]*.7
    # 잔주름 : 큰 주름과 나란히 흐르는 가는 금 수백 줄
    fl=FL[name] if name in FL else None
    if fl is not None:
        d,sd,at,ok=fl.q(P,.035); e,dp,w=at[:,0],at[:,1],at[:,2]; pr=ok*e*np.exp(-np.abs(d/w)**1.5); h+=-dp*pr+ok*e*dp*.45*np.exp(-((d/w-1.8)/.8)**2); col*=(1-.30*pr*sst(0,.006,dp))[:,None]; ro+=.06*pr
    # 패인 곳은 어둡고 붉게, 뼈가 받치는 곳은 희고 마르게
    dk=sst(.25,1.9,cva*.75+cvb*.25); dk2=sst(.3,2.2,cvb); hi=sst(.3,1.9,-cva*.6-cvb*.4); col=col*(1-dk[:,None]*np.array([.46,.56,.50]))*(1-dk2[:,None]*np.array([.20,.27,.22])); col=col*(1+.16*hi[:,None]*np.array([1,.98,.92])); ro+=.05*dk-.06*hi
    # 물기 : 젖어 번들거리는 얼룩
    wet=sst(.50,.60,fbm(P,3.6,4,66)); ro-=wet*.17; col*=(1-.10*wet)[:,None]
    H=np.zeros(M.shape,np.float32);H[M]=h; C=np.zeros((*M.shape,3),np.float32);C[M]=col; Rg=np.full(M.shape,.6,np.float32);Rg[M]=ro; finish(n,Pm,Nm,M,H,C,Rg,name)
import sculpt2 as sk
FL={}
def fine_lines():
    r=np.random.default_rng(77); E=(eL[1]+eR[1])/2; hp=PT['head']; S=sk.Surf(hp['P'],vn(hp)); L=sk.Lines()
    def add(xy,dp,w): 
        if np.linalg.norm(np.diff(np.array(xy),axis=0),axis=1).sum()<.03: return
        c,n=S.front(sk.cr(np.array(xy,float)+[0,E])); L.add(c,n,dp*r.uniform(.6,1.3),w,taper=.6)
    for s in(1,-1):
        ex=.316
        for k in range(70):            # 눈가 : 눈을 따라 도는 주름
            rr=r.uniform(.20,.42); a0=r.uniform(-3.4,.9); a=np.linspace(a0,a0+r.uniform(.35,1.1),6); add(np.c_[s*(ex+np.cos(a)*rr*1.12+r.normal()*.004),np.sin(a)*rr*.86-.01],.0042,.0062)
        for k in range(26):            # 눈꼬리에서 퍼지는 금
            a=r.uniform(-.75,.55); r0=r.uniform(.22,.30); q=np.linspace(r0,r0+r.uniform(.08,.22),5); add(np.c_[s*(ex+np.cos(a)*q*1.1),np.sin(a)*q*.8-.01+r.normal()*.003],.005,.0058)
        for k in range(46):            # 볼 : 아래로 처지는 금
            x0=r.uniform(.20,.62); y0=r.uniform(-.75,-.28); q=np.linspace(0,r.uniform(.10,.30),6); add(np.c_[s*(x0-.22*q+.010*np.sin(q*20+k)),y0-q],.0038,.0060)
        for k in range(16): x0=r.uniform(.03,.10); y0=r.uniform(-.20,.05); q=np.linspace(0,1,5); add(np.c_[s*(x0+q*.05),y0+q*.05],.0036,.0055)      # 콧등 찡그림
    for k in range(26): y0=r.uniform(.33,.98); x0=r.uniform(-.55,.45); q=np.linspace(0,r.uniform(.12,.40),7); X=x0+q; add(np.c_[X,y0+.055*np.exp(-((abs(X)-.22)/.13)**2)-.10*np.abs(X)**1.5+.006*np.sin(X*25+k)],.0038,.0066)    # 이마
    for k in range(46): x0=r.uniform(-.235,.235); u=r.random()<.55; y0=(-.655 if u else -.745)-.25*x0*x0*(1 if u else -1); q=np.linspace(0,r.uniform(.05,.10),5); add(np.c_[x0*(1+q*(1.2 if u else .6)),(-.695+q) if u and r.random()<.5 else y0-q*(1 if not u else -.9)],.0075,.0062)     # 입술 세로 금
    for k in range(30): x0=r.uniform(-.17,.17); y0=r.uniform(-1.04,-.90); q=np.linspace(-.5,.5,5); add(np.c_[x0+q*.09,y0+.02*np.cos(q*3)+r.normal(size=5)*.004],.0040,.0070)
    for k in range(80):              # 목 : 가로로 도는 금
        y0=r.uniform(-1.95,-1.12); x0=r.uniform(-.45,.35); q=np.linspace(0,r.uniform(.12,.42),7); add(np.c_[x0+q,y0+.02*np.sin(q*9+k)+.10*(x0+q)**2],.0042,.0066)
    FL['head']=FL['torso']=L
    lp=PT['limbs']; S2=sk.Surf(lp['P'],vn(lp)); L2=sk.Lines()
    for sd in 'LR':
        w=Bn[f'wrist.{sd}']['pos']; kn=[Bn[f'finger{f}-1.{sd}']['pos'] for f in range(1,6)]; up=nrm(np.cross(nrm(kn[2]-w),kn[4]-kn[1])); up=up if up[1]>0 else -up
        for f in range(1,6):
            j=[Bn[f'finger{f}-{q}.{sd}']['pos'] for q in(1,2,3)]+[Bn[f'finger{f}-3.{sd}']['tail']]
            for q in range(3):
                a,b=j[q],j[q+1]; fa=nrm(b-a); fu=nrm(up-fa*(up@fa)); sv=np.cross(fa,fu)
                for k in range(26): t_=r.random() if k>12 else abs(r.normal())*.10*r.choice([-1,1]); th=r.uniform(-1.5,.7); g_=np.linspace(th,th+r.uniform(.5,1.5),7); sgn=1 if r.random()<.7 else -1; c,n=S2.snap(np.array([a+(b-a)*t_+fa*.006*np.sin(k+z*3)+sgn*fu*.10*np.cos(z)+sv*.10*np.sin(z) for z in g_])); L2.add(c,n,.0060*r.uniform(.5,1.3),.0062,taper=.6)
        for k in range(170):           # 손등과 손바닥의 잔금
            sgn=1 if k%2 else -1; u,v=r.random(),r.uniform(-.40,.40); ld=kn[2]-w; la=nrm(np.cross(ld,up)); c0=w+ld*u+la*v+sgn*up*.18; di=nrm(la+ld*r.normal()*.8); q=np.linspace(0,r.uniform(.08,.22),6)[:,None]; c,n=S2.snap(c0+di*q+nrm(ld)*.008*np.sin(q*40+k)); L2.add(c,n,.0040*r.uniform(.6,1.3),.0066,taper=.6)
    FL['limbs']=L2
fine_lines()
if 'cloth' in sys.argv: sys.argv.append('only')
q=float(sys.argv[1]) if len(sys.argv)>1 else 1
if 'only' not in sys.argv: skin('head',int(2048*q),True,True); skin('limbs',int(2048*q)); skin('torso',int(2048*q))
# ── 삼베
n=1024; y,x=np.mgrid[0:n,0:n].astype(np.float32); T=128
def per(f,s,ax=None):
    r=np.random.default_rng(s); a=r.normal(size=(n,n)).astype(np.float32); F=np.fft.fft2(a); ky=np.fft.fftfreq(n)[:,None]*n;kx=np.fft.fftfreq(n)[None]*n; k=np.exp(-((kx/f[0])**2+(ky/f[1])**2)); o=np.real(np.fft.ifft2(F*k)); return ((o-o.mean())/o.std()).astype(np.float32)
wx=per((5,26),1)*1.1; wy=per((26,5),2)*1.1; tx=(x+wx)/n*T; ty=(y+wy)/n*T; r=np.random.default_rng(9); wa=r.uniform(.55,1.1,T);we=r.uniform(.55,1.1,T); tone1=r.normal(size=T);tone2=r.normal(size=T)
ix=np.floor(tx).astype(int)%T; iy=np.floor(ty).astype(int)%T; fx=tx-np.floor(tx)-.5; fy=ty-np.floor(ty)-.5; slub=per((3,14),3)*.10; slub2=per((14,3),4)*.10
pa=np.clip(1-(abs(fx)/(.46*(wa[ix]+slub)))**2,0,1)**.5; pb=np.clip(1-(abs(fy)/(.46*(we[iy]+slub2)))**2,0,1)**.5; ov=((ix+iy)%2)*2-1; ha=pa*(.62+.38*ov*np.cos(fy*np.pi)); hb=pb*(.62-.38*ov*np.cos(fx*np.pi)); ha=np.where(pa>0,ha,0);hb=np.where(pb>0,hb,0); H=np.maximum(ha,hb); fib=np.where(ha>hb,per((90,8),5),per((8,90),6)); H=H+fib*.05*(H>0)
base=np.array([.50,.45,.345]); hp=cv2.imread('paint/hemp_tile.png')[...,::-1].astype(np.float32)/255.; L0=hp.shape[0]; sm=np.abs(hp[0]-hp[-1]).mean(),np.abs(hp[1]-hp[0]).mean(); print('삼베 이음매',sm)
def heal(a,ax,w=48):
    a=np.moveaxis(a,ax,0).copy(); b=np.roll(a,L0//2,0); r_=np.clip((np.minimum(np.arange(L0),L0-1-np.arange(L0)))/w,0,1); r_=(r_*r_*(3-2*r_))[:,None,None]; return np.moveaxis(a*r_+np.roll(a,L0//2+37,0)*(1-r_),0,ax)
if sm[0]>sm[1]*1.6: hp=heal(heal(hp,0),1)
lm=hp.mean(2); H=cv2.GaussianBlur(lm,(0,0),1.); H=H-cv2.GaussianBlur(H,(0,0),24); C=cv2.resize(hp,(1024,1024),interpolation=cv2.INTER_AREA); C=C-cv2.GaussianBlur(C,(0,0),90)+C.mean((0,1)); H=cv2.resize(H,(1024,1024),interpolation=cv2.INTER_AREA)*9.
gx=(np.roll(H,-1,1)-np.roll(H,1,1)); gy=(np.roll(H,-1,0)-np.roll(H,1,0)); N=nrm(np.dstack([-gx,gy,np.ones_like(gx)])); cv2.imwrite('out/cloth_c.webp',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); cv2.imwrite('out/cloth_n.webp',((N[...,::-1]*.5+.5)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# 올풀림
S=1024; a=np.zeros((512,S),np.float32);c=np.zeros((512,S),np.float32); r=np.random.default_rng(3)
for k in range(520):
    x0=r.uniform(0,S); ln=512*(r.random()**1.8*.95+.05); X=x0; pts=[]; v=0
    for q_ in range(40): v=v*.85+r.normal()*.55; X+=v*(q_/20); pts.append([X,q_/39*ln])
    for off in(-S,0,S): pp=np.array(pts)+[off,0]; cv2.polylines(a,[pp.astype(np.int32)],False,1.,int(r.choice([1,2,2,3])),cv2.LINE_AA); cv2.polylines(c,[pp.astype(np.int32)],False,float(r.uniform(.4,1)),2,cv2.LINE_AA)
a=np.maximum(a,(np.mgrid[0:512,0:S][0]<14)*1.); c=np.maximum(c,.55); cv2.imwrite('out/fringe_c.webp',np.dstack([(c[...,None]*base*1.0*255)[...,::-1],a*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
# ── 눈 : 뿌옇게 흐린 눈동자
n=1024; y,x=np.mgrid[0:n,0:n]; X=(x/n-.5)/.62;Y=(y/n-.5)/.62; e=np.hypot(X,Y); an=np.arctan2(Y,X); P=np.stack([X*6,Y*6,np.zeros_like(X)],-1).reshape(-1,3); f=lambda F,s,o=4:fbm(P,F,o,s).reshape(n,n)
sc=np.array([.70,.67,.58]); C=np.ones((n,n,3))*sc; C*=(1-.35*sst(.30,.62,e))[...,None]; C=C*(1-(sst(.45,.7,f(1.2,2))*.35)[...,None])+np.array([.55,.42,.22])*(sst(.45,.7,f(1.2,2))*.35)[...,None]
vm=np.zeros((n,n),np.float32); r=np.random.default_rng(7)
def ev(a,rr,w,dep=0):
    p=[];va=0.
    for k in range(70):
        va=va*.86+r.normal()*.010; a+=va; rr-=.0060*(1+.5*r.random()); 
        if rr<.215+.03*r.random(): break
        p.append([(np.cos(a)*rr*.62+.5)*n,(np.sin(a)*rr*.62+.5)*n]); 
        if dep<2 and r.random()<.028: ev(a+r.choice([-1,1])*.07,rr,w*.7,dep+1)
    for i in range(len(p)-1): cv2.line(vm,tuple(np.int32(p[i])),tuple(np.int32(p[i+1])),1.,max(1,int(round(w*(1-i/len(p))))),cv2.LINE_AA)
for k in range(30): ev(r.uniform(0,6.283),r.uniform(.55,.8),r.uniform(1.2,3.6))
vb=cv2.GaussianBlur(vm,(0,0),5); C=C*(1-.55*vb[...,None])+np.array([.45,.07,.05])*.55*vb[...,None]; C=C*(1-.8*vm[...,None])+np.array([.28,.02,.02])*.8*vm[...,None]
ir=1-sst(.185,.200,e); fi=.5+.5*np.sin(an*70+f(3,5)*14); ic=np.array([.50,.53,.50])*(.72+.35*fi*sst(.03,.14,e))[...,None]; ic*=(1-.62*sst(.15,.198,e))[...,None]; C=C*(1-ir[...,None])+ic*ir[...,None]; C=C*(1-(.30*np.exp(-((e-.205)/.02)**2))[...,None]); pu=1-sst(.030,.040,e+.0012*np.sin(an*3)); C=C*(1-pu[...,None])+np.array([.004,.003,.003])*pu[...,None]; cl=.24*sst(.4,.7,f(1.6,8))*ir*(1-pu); C=C*(1-cl[...,None])+np.array([.72,.73,.70])*cl[...,None]
ep=cv2.resize(cv2.imread('paint/eye_paint.png'),(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]/255.; C=ep*(1-.55*sst(.26,.60,e))[...,None]
cv2.imwrite('out/nail_c.webp',cv2.resize(cv2.imread('paint/hand_back_paint.png'),(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88])
cv2.imwrite('out/eye_c.webp',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
# ── 이 · 살
n=512; y,x=np.mgrid[0:n,0:n]/n; P=np.stack([x*8,y*6,0*x],-1).reshape(-1,3); a=fbm(P,2,4,3).reshape(n,n); b=fbm(P*[6,1,1],2,3,8).reshape(n,n); C=np.ones((n,n,3))*[.60,.53,.36]; 
def mx(C,c,t): t=np.clip(t,0,1)[...,None]; return C*(1-t)+np.array(c)*t
C=mx(C,[.36,.24,.09],sst(.4,.7,a)*.8); C=mx(C,[.09,.05,.03],(1-sst(.0,.42,y+.25*(a-.5)))*.95); C=mx(C,[.06,.03,.02],sst(.60,.70,b)*.8); C=mx(C,[.10,.02,.02],sst(.60,.74,fbm(P,3,4,12).reshape(n,n))*.7); cv2.imwrite('out/teeth_c.webp',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8))
a=per((9,9),31)[:n,:n];C=np.ones((n,n,3))*[.125,.028,.030]*(1+a*.35)[...,None]; b=per((40,40),32)[:n,:n]; C=C*(1+b*.12)[...,None]; cv2.imwrite('out/flesh_c.webp',(np.clip(C,0,1)[...,::-1]*255).astype(np.uint8))
import shutil; h=cv2.imread('t_hair.png',-1); cv2.imwrite('out/hair_c.webp',h,[cv2.IMWRITE_WEBP_QUALITY,88])
