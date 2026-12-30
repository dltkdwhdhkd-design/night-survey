# 산골 폐교 복도 : 26m x 2.7m x 2.75m. x- 는 창, x+ 는 교실
import numpy as np, json, struct, pickle, sys
R=np.random.default_rng(19); I3=np.eye(3)
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
M={}      # 재질 → 목록
import os; LB=bool(os.environ.get('LITE'))
DS=1.   # 조각 해상도 배율
PATCH=[]  # 조명 지도 조각 (가로 m, 세로 m)
def mt(m): return M.setdefault(m,dict(P=[],N=[],U=[],U2=[],C=[],F=[],n=0))
def add(m,P,N,U,F,col=(1,1,1),lm=None,uv2=None):
    """lm: 조각 번호, uv2: 조각 안 위치 0~1"""
    g=mt(m); n=len(P); g['P'].append(np.asarray(P,float)); g['N'].append(np.asarray(N,float)); g['U'].append(np.asarray(U,float)); g['C'].append(np.broadcast_to(np.asarray(col,float),(n,3))); g['U2'].append(np.c_[np.full(n,-1. if lm is None else lm) if np.isscalar(lm) or lm is None else lm,np.zeros((n,2)) if uv2 is None else uv2]); g['F']+= [[a+g['n'] for a in f] for f in F]; g['n']+=n
UVS={'trim':1.,'metal':.5,'plaster':1.5}
def box(m,size,c,rot=I3,bev=.004,col=(1,1,1),uv=None,skip='',lmap=True,grain=None,off=None):
    s=np.array(size,float)/2; bev=0. if LB and m!='floor' else min(bev,s.min()*.45); c=np.array(c,float); sc=UVS.get(m,1.); off=R.random(2) if off is None else np.array(off); g=int(np.argmax(size)) if grain is None else grain; ids={}; P=[];N=[];U=[];L=[];U2=[];F=[]
    for ax in range(3):
        for sg in(1,-1):
            nm='xyz'[ax]+('+' if sg>0 else '-'); 
            if nm in skip: continue
            u,v=[a for a in range(3) if a!=ax]
            if g==u: u,v=v,u
            n=np.zeros(3); n[ax]=sg; w_,h_=2*s[u],2*s[v]; 
            if lmap: pid=len(PATCH); PATCH.append((w_*DS,h_*DS))
            b=len(P)
            for i,(a,d) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):
                q=np.zeros(3); q[ax]=sg*s[ax]; q[u]=a*(s[u]-bev); q[v]=d*(s[v]-bev); P.append(q); N.append(n); U.append(uv(ax,sg,q,s) if uv else [q[u]/sc+off[0],q[v]/sc+off[1]]); L.append(pid if lmap else -1); U2.append([(a+1)/2,(d+1)/2]); ids[(ax,sg,int(np.sign(q[0]) if ax!=0 else sg),int(np.sign(q[1]) if ax!=1 else sg),int(np.sign(q[2]) if ax!=2 else sg))]=b+i
            f=[b,b+1,b+2,b+3]; e=np.cross(P[b+1]-P[b],P[b+2]-P[b]); F.append(f if e@n>0 else f[::-1])
    if bev>.0008:
        def dup(k,base): 
            i=ids[k]; j=ids[base]; P.append(P[i]);N.append(N[i]);U.append(U[i]);L.append(L[j]);U2.append(U2[j]); return len(P)-1
        for a in range(3):
            for b in range(a+1,3):
                o=3-a-b
                for sa in(1,-1):
                    for sb in(1,-1):
                        ks=[]
                        for so in(1,-1): t=[0,0,0]; t[a]=sa;t[b]=sb;t[o]=so; ks.append(((a,sa,*t),(b,sb,*t)))
                        if not all(k in ids for p in ks for k in p): continue
                        q=[dup(ks[0][0],ks[0][0]),dup(ks[1][0],ks[1][0]),dup(ks[1][1],ks[1][0]),dup(ks[0][1],ks[0][0])]; n=np.zeros(3); n[a]=sa;n[b]=sb; e=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]); F.append(q if e@n>0 else q[::-1])
        for sx in(1,-1):
            for sy in(1,-1):
                for sz in(1,-1):
                    k=[(0,sx,sx,sy,sz),(1,sy,sx,sy,sz),(2,sz,sx,sy,sz)]
                    if all(x in ids for x in k): q=[dup(x,k[0]) for x in k]; e=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]); F.append(q if e@np.array([sx,sy,sz])>0 else q[::-1])
    P=np.array(P)@rot.T+c; add(m,P,np.array(N)@rot.T,U,F,col,np.array(L,float),np.array(U2,float))
def quad(m,p,n,uvs,col=(1,1,1),lm=True,div=1):
    p=np.array(p,float); uvs=np.array(uvs,float); n=np.array(n,float); d=div+1; P=[];U=[];U2=[]
    for j in range(d):
        for i in range(d): a,b=i/div,j/div; w=np.array([(1-a)*(1-b),a*(1-b),a*b,(1-a)*b]); P.append(w@p);U.append(w@uvs);U2.append([a,b])
    F=[[j*d+i,j*d+i+1,(j+1)*d+i+1,(j+1)*d+i] for j in range(div) for i in range(div)]; e=np.cross(p[1]-p[0],p[2]-p[0]); F=F if e@n>0 else [f[::-1] for f in F]; pid=None
    if lm: pid=len(PATCH); PATCH.append((np.linalg.norm(p[1]-p[0])*DS,np.linalg.norm(p[3]-p[0])*DS))
    add(m,P,np.tile(n,(len(P),1)),U,F,col,pid,U2)
def tube(m,pts,r,seg=8,col=(1,1,1),cap=True):
    seg=max(4,int(seg*.6)) if LB and seg>4 else seg; pts=np.array(pts,float); rr=np.array(np.broadcast_to(r,(len(pts),)),float); keep=np.r_[True,np.linalg.norm(np.diff(pts,axis=0),axis=1)>1e-6]; pts=pts[keep]; rr=rr[keep]
    if len(pts)<2: return
    T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; P=[];N=[];U=[]; L=0; a=np.cross(T[0],[0,1.,0] if abs(T[0][1])<.9 else [1.,0,0]); q=np.arange(seg+1)/seg*2*np.pi
    for i,(p,t) in enumerate(zip(pts,T)):
        a=a-t*(a@t); a=a/(np.linalg.norm(a)+1e-12); b=np.cross(t,a); L+=0 if i==0 else np.linalg.norm(p-pts[i-1]); n=np.outer(np.cos(q),a)+np.outer(np.sin(q),b); P.append(p+n*rr[i]); N.append(n); U.append(np.c_[q*max(rr[0],.02)*(1 if rr[0]<.1 else 1),np.full(seg+1,L)])
    s=seg+1; P=np.concatenate(P);N=np.concatenate(N); i,j=np.mgrid[0:len(pts)-1,0:seg]; i=i.ravel();j=j.ravel(); F=np.c_[i*s+j,i*s+j+1,(i+1)*s+j+1,(i+1)*s+j]; f=F[0]
    if np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])@N[f[0]]<0: F=F[:,::-1]
    add(m,P,N,np.concatenate(U),F.tolist(),col)
def lathe(m,prof,c,col=(1,1,1),seg=20,rot=I3):
    prof=np.array(prof,float); d=np.gradient(prof,axis=0); P=[];N=[];U=[]
    for i,(r,y) in enumerate(prof):
        for k in range(seg+1): a=k/seg*2*np.pi; n=np.array([np.cos(a)*d[i][1],-d[i][0],np.sin(a)*d[i][1]]); n/=np.linalg.norm(n)+1e-9; P.append([r*np.cos(a),y,r*np.sin(a)]);N.append(n);U.append([k/seg*.6,y*2])
    s=seg+1; F=[[i*s+k,(i+1)*s+k,(i+1)*s+k+1,i*s+k+1] for i in range(len(prof)-1) for k in range(seg)]; add(m,np.array(P)@rot.T+np.array(c),np.array(N)@rot.T,U,F,col)
def cell(i,n=4): return i%n/n,i//n/n
def card(m,i,c,w,h,rot,curl=0.,col=(1,1,1),div=1,sub=None,flip=1,seed=0):   # 얇은 종이·낙엽·얼룩. rot 의 y축이 앞면
    u0,v0=cell(i); a,b,cc,dd=sub or (.012,.012,.988,.988); d=div+1; P=[];U=[];q=np.random.default_rng(seed); k1,k2=q.normal(size=2)*curl
    for j in range(d):
        for l in range(d): s,t=l/div-.5,j/div-.5; y=k1*(s*s*4)*w*.35+k2*(t*t*4)*h*.35+curl*.18*w*max(0,s*q.choice([1.])+t-.35)**1.5*4; P.append([s*w,y,t*h]); U.append([u0+(a+(cc-a)*(s*flip+.5))/4,v0+(b+(dd-b)*(t+.5))/4])
    P=np.array(P); N=np.zeros_like(P); F=[]
    for j in range(div):
        for l in range(div): f=[j*d+l,(j+1)*d+l,(j+1)*d+l+1,j*d+l+1]; F.append(f); n=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]]); N[f]+=n
    N/=np.linalg.norm(N,axis=1,keepdims=True); add(m,P@rot.T+np.array(c),N@rot.T,U,F,col)
def shard(x,y,z,w,h):     # 깨진 유리 : 진짜로 구멍 난 판. 가장자리를 따라 삐죽한 조각
    r=np.random.default_rng(int(abs(x*977+y*331+z*7919)*10)%99991); n=34; a=np.sort(r.uniform(0,2*np.pi,n)); c=np.array([r.normal()*.10,r.normal()*.10]); hole=[]; 
    for q in a:
        d=np.array([np.cos(q),np.sin(q)]); e=min((.5-np.sign(d[0])*c[0])/max(abs(d[0]),1e-6),(.5-np.sign(d[1])*c[1])/max(abs(d[1]),1e-6)); f=r.uniform(.30,.99)**.8 if r.random()<.8 else 1.; hole.append((c+d*e*f,c+d*e))
    P=[];F=[];U=[]
    for i in range(n):
        (h0,o0),(h1,o1)=hole[i],hole[(i+1)%n]; 
        if np.linalg.norm(o1-o0)>.45: 
            cr=np.sign(o0+o1)*.5; b=len(P); P+= [h0,o0,cr,o1,h1]; F+=[[b,b+1,b+2],[b,b+2,b+3],[b,b+3,b+4]]
        else: b=len(P); P+=[h0,o0,o1,h1]; F.append([b,b+1,b+2,b+3])
    P=np.array(P); Q=np.c_[np.full(len(P),x),y+P[:,1]*h,z+P[:,0]*w]; G=[]
    for f in F:
        e=np.cross(Q[f[1]]-Q[f[0]],Q[f[2]]-Q[f[0]]); G.append(f if e[0]>0 else f[::-1])
    add('glass',Q,np.tile([1.,0,0],(len(Q),1)),np.c_[P[:,0]*.45+.3,P[:,1]*.45+.3],G,(1,1,1))
PU=lambda ax,sg,q,s,o=None:None
def plank(size,c,rot=I3,bev=.002,col=(1,1,1)):      # 헌 판자. 긴 쪽이 결
    g=int(np.argmax(size)); w=int(np.argsort(size)[1]); b=int(R.integers(0,4)); o=R.random(); box('plank',size,c,rot,bev,col,uv=lambda ax,sg,q,s:[(b+.5+np.clip((q[w] if ax!=w else q[3-w-g])/max(2*s[w],.19),-.47,.47))/4,q[g]/2+o])
def finish(name):
    global OUT
    A=np.array(PATCH); N_=2048; pad=2
    def pack(d):
        wh=np.maximum(np.ceil(A*d),1).astype(int)+pad*2; o=np.argsort(-np.maximum(wh[:,0],wh[:,1])*0-wh.max(1)); rot=wh[:,0]<wh[:,1]; ww_=np.where(rot,wh[:,1],wh[:,0]); hh_=np.where(rot,wh[:,0],wh[:,1]); o=np.lexsort((-ww_,-hh_)); pos=np.zeros((len(A),2),int); x=y=sh=0
        for i in o:
            if ww_[i]>N_: return None
            if x+ww_[i]>N_: x=0;y+=sh;sh=0
            if sh==0: sh=hh_[i]
            if y+hh_[i]>N_: return None
            pos[i]=(x,y); x+=ww_[i]
        return pos,rot,wh-pad*2
    lo,hi=20.,400.
    for _ in range(16): m=(lo+hi)/2; lo,hi=(m,hi) if pack(m) else (lo,m)
    pos,rot,wh=pack(lo); print('조각',len(A),'면적',(A.prod(1)).sum().round(),'해상도 px/m',round(lo,1))
    OUT={}; tot=0
    for m,g in M.items():
        P,N,U,U2,C=(np.concatenate(g[k]) for k in('P','N','U','U2','C')); uv2=np.zeros((len(P),2)); k=U2[:,0]>=0; i=U2[k,0].astype(int); a,b=U2[k,1],U2[k,2]; r_=rot[i]; s,t=np.where(r_,b,a),np.where(r_,a,b); w_=np.where(r_,wh[i,1],wh[i,0]); h_=np.where(r_,wh[i,0],wh[i,1]); uv2[k]=np.c_[(pos[i,0]+pad+.5+s*np.maximum(w_-1,0))/N_,(pos[i,1]+pad+.5+t*np.maximum(h_-1,0))/N_]
        T=[]; [T.append([f[0],f[j],f[j+1]]) for f in g['F'] for j in range(1,len(f)-1)]; OUT[m]=dict(P=P,N=N,U=U,U2=uv2,C=C,F=np.array(T),lm=bool(k.any())); tot+=len(T); print(m,len(P),len(T))
    print('면',tot); pickle.dump(OUT,open(name+('_lite' if LB else '')+'.pkl','wb'))
