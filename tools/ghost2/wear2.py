# 귀신 여섯 모습의 옷과 소품 : 씌운 천, 교복, 누더기, 갓 (단위 dm, 뼈대는 ghost1 과 같다)
import bpy,sys,numpy as np,pickle
from body import *
from clay import mesh
from mathutils.bvhtree import BVHTree
from mathutils import Vector
S=.1; Z=np.load('slim.npz'); rng=np.random.default_rng(11); names_=list(Z['names'])
V,VT,G=build(); V=sculpt(V,13380); B,names,M=bindings(V); BF,_=faces(G,'body'); V=V[:13380].copy()
def tri(F): return [q for f in F for q in ([f] if len(f)==3 else [[f[0],f[1],f[2]],[f[0],f[2],f[3]]])]
def vn(P,F):
    T=np.array(tri(F)); n=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,T[:,k],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def nb(F,n):
    E=set()
    for f in F:
        for a,b in zip(f,list(f[1:])+[f[0]]): E.add((min(a,b),max(a,b)))
    E=np.array(sorted(E)); return E
def smooth(P,E,it,lam=.5,fix=None):
    P=P.copy(); d=np.zeros(len(P)); np.add.at(d,E[:,0],1); np.add.at(d,E[:,1],1)
    for _ in range(it):
        A=np.zeros_like(P); np.add.at(A,E[:,0],P[E[:,1]]); np.add.at(A,E[:,1],P[E[:,0]]); Q=P+lam*(A/np.maximum(d,1)[:,None]-P)
        if fix is not None: Q[fix]=P[fix]
        P=Q
    return P
def sub(P,F,keep):
    ix=-np.ones(len(P),int); u=sorted({a for i,f in enumerate(F) if keep[i] for a in f}); ix[u]=range(len(u)); return P[u],[[int(ix[a]) for a in f] for i,f in enumerate(F) if keep[i]],np.array(u)
def divide(P,F):      # 칸을 네 배로
    P=list(map(np.array,P)); mid={}; out=[]
    def m(a,b):
        k=(min(a,b),max(a,b))
        if k not in mid: mid[k]=len(P); P.append((P[a]+P[b])/2)
        return mid[k]
    for f in F:
        c=len(P); P.append(sum(P[a] for a in f)/len(f)); n=len(f)
        for i in range(n): out.append([f[i],m(f[i],f[(i+1)%n]),c,m(f[i-1],f[i])])
    return np.array(P),out
def sim(P,F,pin=None,frames=60,mass=.2,ten=18,bend=.05,shrink=0,coll=V,cf=BF,dist=.006,q=7):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; bo=mesh('b',coll*S,cf); c=bo.modifiers.new('c','COLLISION'); bo.collision.thickness_outer=dist; bo.collision.cloth_friction=14; bo.collision.damping=.6
    ro=mesh('r',P*S,F); m=ro.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=q; s.mass=mass; s.tension_stiffness=s.compression_stiffness=ten; s.shear_stiffness=ten*.3; s.bending_stiffness=bend; s.tension_damping=s.compression_damping=s.shear_damping=8; s.bending_damping=.3; s.air_damping=1.5
    if pin is not None:
        g=ro.vertex_groups.new(name='p'); 
        for i in np.where(pin)[0]: g.add([int(i)],1.,'ADD')
        s.vertex_group_mass='p'
    s.use_dynamic_mesh=False
    if shrink: s.shrink_min=shrink
    m.collision_settings.collision_quality=3; m.collision_settings.distance_min=dist; m.collision_settings.use_self_collision=False; m.point_cache.frame_end=frames; sc.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
    ev=ro.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/S; return np.c_[co[:,0],co[:,2],-co[:,1]]
# ── 비중 : 가까운 옷과 살에서 옮겨 오고 고르게 편다
hd=names_.index('head'); src={}
for k in('robe','limbs','torso','head','collar'):
    P,i,w=Z[k+'_P'],Z[k+'_i'].copy(),Z[k+'_w'].copy()
    if k=='head': 
        up=P[:,1]>9.6; i[up]=hd; w[up]=[1,0,0,0]
    src[k]=(P,i,w)
from scipy.spatial import cKDTree
def weights(P,F,use,it=6,k=6):
    A=np.concatenate([src[u][0] for u in use]); I=np.concatenate([src[u][1] for u in use]); Wt=np.concatenate([src[u][2] for u in use]); d,j=cKDTree(A).query(P,k); d=1/(d+.05)**2; d/=d.sum(1,keepdims=True); W=np.zeros((len(P),len(names_)))
    for a in range(k):
        for b in range(4): np.add.at(W,(np.arange(len(P)),I[j[:,a],b]),d[:,a]*Wt[j[:,a],b])
    return smooth(W,nb(F,len(P)),it)
def ring(rows,n):      # 고리를 쌓은 띠 : rows=[P(n,3)...]
    P=np.concatenate(rows); F=[[r*n+i,(r+1)*n+i,(r+1)*n+(i+1)%n,r*n+(i+1)%n] for r in range(len(rows)-1) for i in range(n)]; return P,F
OUT={}
def put(n,P,F,C,UV,W): 
    i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); w/=w.sum(1,keepdims=True); OUT[n]=dict(P=P,F=F,C=np.clip(C,0,1),UV=UV,i=i,w=w); print(n,len(P),len(tri(F)),P.min(0).round(1),P.max(0).round(1),flush=True)
def cav(P,F,it=5,g=5.): E=nb(F,len(P)); N=vn(P,F); d=((smooth(P,E,it)-P)*N).sum(1); return np.clip(1-g*np.maximum(d,0),.25,1)     # 주름 골은 어둡게
from tex_noise import fbm,sst
def dirt(P,lo,hi,s=1.2,a=.5): n=fbm(P,s,4,5); return 1-a*sst(.5,.72,n)[:,None]*np.array([.75,.9,1.])*1., sst(hi,lo,P[:,1]+(fbm(P,.6,4,3)-.5)*4)[:,None]
which=sys.argv[1:] or ['veil','uni','rag','gat']
# ── 1. 뒤집어쓴 흰 천
if 'veil' in which:
    n=168; th=np.arange(n)/n*2*np.pi; cs,sn=np.cos(th),np.sin(th); m=84; I_=np.interp
    Y=[12.02,11.95,11.7,11.2,10.6,10.0,9.3,8.7,8.1,7.4,6,3,0,-6.6]; Ax=[.02,.45,.80,1.0,1.06,1.10,1.28,1.62,1.98,2.12,2.18,2.30,2.50,3.0]; Zf=[.80,1.15,1.45,1.78,1.98,2.02,2.03,2.02,2.02,2.03,2.06,2.16,2.30,2.72]; Zb=[.78,.42,.10,-.14,-.20,-.18,-.24,-.50,-.74,-.84,-.92,-1.05,-1.25,-1.85]
    Y,Ax,Zf,Zb=(np.array(q)[::-1] for q in(Y,Ax,Zf,Zb)); hem=-6.3+.35*np.sin(th*3+1)+.22*np.sin(th*8)+.16*np.sin(th*19+2); v=np.r_[np.linspace(0,1,14)**1.4*.10,np.linspace(.10,1,m-13)[1:]]; rows=[]; fb=BVHTree.FromPolygons([Vector(x) for x in V],BF)
    warp=th+.18*np.sin(th*2+.6)+.10*np.sin(th*5+2)
    for q in v:
        y=12.02+(hem-12.02)*q; a=I_(y,Y,Ax); zf=I_(y,Y,Zf); zb=I_(y,Y,Zb); zc=np.where(y>9.5,.80,.80-.25*np.clip((9.5-y)/2,0,1)); b=np.where(sn>0,zf-zc,zc-zb); k=np.clip((9.9-y)/9,0,1); w1=1-abs(np.sin(warp*6.5+.25*np.sin(y*.35)))**.7*1.; w2=np.sin(warp*21+y*.25+2*np.sin(th*3)); r=1+k**.8*(.30*(w1-.35))*np.clip(.55+k,0,1)+.028*w2*np.clip((9.4-y)/3,0,1)+.018*np.sin(th*4+y*2.1)*np.clip((10.6-y),0,1); rows.append(np.c_[a*cs*r,y,zc+b*sn*r])
    P,F=ring(rows,n); F=[f_[::-1] for f_ in F]; N=vn(P,F); F=F if ((P-P.mean(0))*[1,0,1]*N).sum()>0 else [f_[::-1] for f_ in F]
    eL,eR=B['eye.L']['head'],B['eye.R']['head']; my=B['oris05']['head'][1]-.10       # 천에 배어 나온 얼굴 : 눈구멍, 콧등, 벌린 입
    face=lambda c,sx,sy:np.exp(-(((P[:,0]-c[0])/sx)**2+((P[:,1]-c[1])/sy)**2))*(P[:,2]>1.2)
    fw=np.clip(1.25*np.exp(-((P[:,0]/.62)**4+((P[:,1]-10.45)/.95)**4)),0,1)*(P[:,2]>1.1)
    for q in np.where(fw>.01)[0]:
        h=fb.ray_cast(Vector((P[q,0],P[q,1],5)),Vector((0,0,-1)),9)
        if h[0]: P[q,2]=P[q,2]*(1-fw[q])+fw[q]*(h[0][2]+.10)
    P[:,2]-=.16*face(eL,.17,.14)+.16*face(eR,.17,.14)+.20*face((0,my-.10),.17,.24); P=np.where((P[:,2]>1.1)[:,None]&(P[:,1:2]>9.3),smooth(P,nb(F,len(P)),3,.4),P)
    a,b=dirt(P,-7,2); E=nb(F,len(P)); C=cav(P,F,6,4)[:,None]*np.array([.86,.85,.80])*a*(1-.65*b*np.array([.65,.82,1.])); fold=((smooth(P,E,25)-P)*vn(P,F)).sum(1); C*=np.clip(1-2.2*np.maximum(fold,0),.35,1)[:,None]
    C*=1-(.90*np.clip(1.3*face(eL,.16,.13),0,1)+.90*np.clip(1.3*face(eR,.16,.13),0,1))[:,None]; C*=1-(.93*np.clip(1.35*face((0,my-.12),.15,.24),0,1))[:,None]
    for c in(eL,eR): run=(P[:,2]>1.0)*np.exp(-((P[:,0]-c[0]-.03*np.sin(P[:,1]*5))/.055)**2)*sst(c[1]-2.6,c[1]-.3,P[:,1])*(P[:,1]<c[1]); C*=1-(.62*run)[:,None]*np.array([.8,.95,1.])
    wear_=B['neck01']['head'][1]; W=weights(P,F,('robe',),10); mat=lambda n_:names_.index(n_); up=sst(9.0,9.9,P[:,1])[:,None]; H=np.zeros_like(W); H[:,hd]=1; ch=sst(6.2,7.6,P[:,1])[:,None]*(1-up); S1=np.zeros_like(W); S1[:,mat('spine01')]=1; arm=[i_ for i_,q in enumerate(names_) if q.startswith(('upperarm','lowerarm','wrist','clav','shoulder')) or '.L' in q and q.startswith('sleeve') or q.startswith('sleeve')]; W[:,arm]*=0; W[:,mat('spine02')]+=1e-3; W/=W.sum(1,keepdims=True); W=(W*(1-ch)+S1*ch)*(1-up)+H*up; W=smooth(W,E,8)
    put('veil',P,F,C,P[:,:2]*.1,W)

Wb=M[:13380]@np.eye(M.shape[1]); jn=list(names); armw=sum(Wb[:,jn.index(n)] for n in jn if n.startswith(('upperarm','lowerarm','wrist','finger','metacarpal')))
def shell(lo,hi,armmax,off,it=10,sub_=1,puff=0):      # 몸 겉면을 떠서 옷감으로 삼는다
    ax=abs(V[:,0]); hand=np.zeros(len(V),bool)
    ok=(V[:,1]>lo)&(V[:,1]<hi)|(armw>.5); ok&=~((armw>.5)&(ax>armmax)); ok&=V[:,1]<hi+.0*ax; P,F,u=sub(V,BF,[all(ok[a] for a in f) for f in BF]); aw=armw[u]
    # 떨어진 조각은 버린다
    par=list(range(len(P)))
    def fi(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for f in F:
        for a in f[1:]: par[fi(a)]=fi(f[0])
    r=np.array([fi(a) for a in range(len(P))]); b=np.bincount(r).argmax(); P,F,k=sub(P,F,[r[f[0]]==b for f in F]); aw=aw[k]
    for _ in range(sub_): P,F=divide(P,F); aw=np.r_[aw,np.zeros(len(P)-len(aw))]
    E=nb(F,len(P)); Q=smooth(P,E,it,.6); N=vn(Q,F); Q=Q+N*off
    bt=BVHTree.FromPolygons([Vector(x) for x in V],BF)
    for _ in range(3):
        for q in range(len(Q)):
            h,n,_i,_d=bt.find_nearest(Vector(Q[q])); d=(Q[q]-np.array(h))@np.array(n)
            if d<off*.6: Q[q]=np.array(h)+np.array(n)*off*.6
        Q=smooth(Q,E,1,.4)
    return Q,F
def strip(L,R): P=np.concatenate([L,R]); n=len(L); return P,[[i,i+1,n+i+1,n+i] for i in range(n-1)]
def boxy(y0,y1,wid,dep,slv,seed=0,cuff=.50):       # 몸을 본뜨지 않는 각진 윗옷 : 품이 일자로 떨어진다. slv 소매 길이(0~2, 1 팔꿈치)
    n=72; th=np.arange(n)/n*2*np.pi; cs,sn=np.cos(th),np.sin(th); se=lambda a,b,e=2.5:np.c_[a*np.sign(cs)*abs(cs)**(2/e),b*np.sign(sn)*abs(sn)**(2/e)]
    rows=[]; f=lambda y:.055*np.sin(th*9+seed+y*.35)+.04*np.sin(th*17+y*.8+seed*2)+.03*np.sin(th*5-y*.6)
    for y in np.linspace(y0,7.25,15): u=(7.25-y)/(7.25-y0); q=se(wid*(1+.03*u),dep*(1+.07*u)); q*=1+(f(y)*(.25+.75*u))[:,None]; rows.append(np.c_[q[:,0],np.full(n,y)+.03*np.sin(th*7+seed),.36+q[:,1]])
    for k in np.linspace(.16,1,7): a_=wid*(1-k)+.66*k; b_=dep*(1-k**1.3)+.60*k**1.3; q=se(a_,b_,2.5-.5*k); rows.append(np.c_[q[:,0],7.25+(y1-7.25)*np.sin(k*np.pi/2)**1.1+0*q[:,0],.36+.05*k+q[:,1]])
    P,F=ring(rows,n); N=vn(P,F); F=F if ((P-P.mean(0))*[1,0,1]*N).sum()>0 else [f_[::-1] for f_ in F]; parts=[(P,F)]
    for sd,L in((1,'L'),(-1,'R')):
        A_,E_,H_=(B[k+L]['head'] for k in('upperarm01.','lowerarm01.','wrist.')); A_=A_+[-sd*.35,.10,0]; m=24; ph=np.arange(m)/m*2*np.pi; rows=[]
        for k in np.linspace(0,slv,9+int(10*slv)):
            c=A_+(E_-A_)*k if k<1 else E_+(H_-E_)*(k-1); w=np.clip((k-.75)/.5,0,1); d=(E_-A_)/np.linalg.norm(E_-A_)*(1-w)+(H_-E_)/np.linalg.norm(H_-E_)*w; d/=np.linalg.norm(d); u_=np.cross(d,[0,0,1]); u_/=np.linalg.norm(u_); v_=np.cross(d,u_); r=(.86*(1-k/2)+cuff*k/2)*(1+.05*np.sin(ph*4+k*9+seed)+.035*np.sin(ph*7-k*14)); r=r*(1+.10*np.exp(-((k-1)/.12)**2)); rows.append(c+np.outer(r*np.cos(ph),u_)+np.outer(r*np.sin(ph),v_))
        P,F=ring(rows,m); c=np.mean([P[f_[0]] for f_ in F[:m]],0); N=vn(P,F); F=F if ((P-P.mean(0))*N).sum()>0 else [f_[::-1] for f_ in F]; parts.append((P,F))
    bt=BVHTree.FromPolygons([Vector(x) for x in V],BF); o=0; PP=[];FF=[]
    for P,F in parts:
        for _ in range(2):
            for q in range(len(P)):
                h,nn_,_i,_d=bt.find_nearest(Vector(P[q])); d=(P[q]-np.array(h))@np.array(nn_)
                if d<.07: P[q]=np.array(h)+np.array(nn_)*.07
            P=smooth(P,nb(F,len(P)),1,.3)
        P,F=divide(P,F); PP.append(P); FF+=[[a+o for a in f_] for f_ in F]; o+=len(P)
    return np.concatenate(PP),FF
WHITE=np.array([.80,.79,.74]); NAVY=np.array([.030,.040,.085]); RED=np.array([.36,.03,.03])
if 'uni' in which:
    parts=[]
    P,F=boxy(2.95,8.72,1.86,1.22,1.93,1); a,b=dirt(P,3,5); C=cav(P,F,5,6)[:,None]*WHITE*a*(1-.35*b*np.array([.7,.9,1])); lo=np.array([(np.linalg.norm(p-B['wrist.'+('L' if p[0]>0 else 'R')]['head'])<.78) for p in P])&(abs(P[:,0])>4.2); C[lo]=NAVY*1.25; parts.append((P,F,C,P[:,:2]*.1,weights(P,F,('torso','limbs'),6))); bl=BVHTree.FromPolygons([Vector(x) for x in P],F)
    # 주름치마
    n=192; K=24; th=np.arange(n)/n*2*np.pi; hipc=np.array([0,.0]); rows=[]; bodyb=BVHTree.FromPolygons([Vector(x) for x in V],BF)
    def rad(y):
        o=[]; 
        for t in th[::4]:
            d=Vector((np.cos(t),0,np.sin(t))); far=Vector((0,y,.15))+d*6; h=bodyb.ray_cast(far,-d,6); r=(np.array(h[0])-[0,y,.15]) if h[0] else np.array([1.2,0,0]); r=min(np.hypot(r[0],r[2]),1.9); o.append(r)
        o=np.array(o); 
        for _ in range(4): o=(np.roll(o,1)+o+np.roll(o,-1))/3
        return np.interp(np.arange(n),np.arange(len(o)+1)*4,np.r_[o,o[0]])
    ys=np.r_[3.75,3.45,np.linspace(3.1,-4.3,20)]; mx=np.zeros(n)
    for q,y in enumerate(ys):
        mx=np.maximum(mx,rad(y)+.14); mx=np.maximum(mx,1.55-.35*abs(np.sin(th))) if y<3.2 else mx; u=max(0,(3.45-y)/7.7); tooth=((th*K/2/np.pi)%1); pl=(np.where(tooth<.8,tooth/.8,(1-tooth)/.2)-.5)*(.05+.26*u); r=mx+.10+.95*u**.9+pl; rows.append(np.c_[r*np.cos(th),np.full(n,y)-.05*np.sin(th*5)*u,.15+r*np.sin(th)*.92])
    P,F=ring(rows,n); pin=np.arange(len(P))<n*3; P=sim(P,F,pin,30,.2,16,.04,dist=.007); C=cav(P,F,3,9)[:,None]*NAVY*(1+.6*sst(-3.2,-4.3,P[:,1])[:,None])*dirt(P,-3,1)[0]; f0=np.array([f[::-1] for f in F]); parts.append((P,[list(map(int,f)) for f in F],C,np.c_[np.tile(th*1.6/6.28*2,len(ys)),P[:,1]*.1],weights(P,F,('robe',),4)))
    # 세일러 깃 : 뒤는 네모, 앞은 두 줄로 내려와 만난다
    def on(x,y,z,d):       # 윗옷에 얹는다
        o=Vector((x,y,z)); h=bl.ray_cast(o,Vector(d),9); 
        if not h[0]: h=bl.find_nearest(o)
        return np.array(h[0])-np.array(d)*.075
    nn=17; G_=[]; 
    for j in range(10):
        for i in range(nn): x=(i/(nn-1)-.5)*2*1.42; y=8.15-j/9*1.95; G_.append(on(x,y+.18*(abs(x)/1.42)**2*(j<2),-4,(0,0,1)))
    P=np.array(G_); F=[[j*nn+i,(j+1)*nn+i,(j+1)*nn+i+1,j*nn+i+1] for j in range(9) for i in range(nn-1)]; C=np.repeat(NAVY[None]*1.25,len(P),0); jj,ii=np.divmod(np.arange(len(P)),nn); C[(jj==8)|(ii==1)|(ii==nn-2)]=WHITE*.8; parts.append((P,F,C,P[:,:2]*.1,weights(P,F,('torso',),4)))
    for s in(1,-1):
        L=[];R=[]
        for k in np.linspace(0,1,15): y=8.45-k*2.35; c=s*(.62*(1-k)**.8+.03); w=.72*np.sin(min(1,k*1.15+.25)*np.pi/2)*(1-k*.72)+.12; L.append(on(c,y,5,(0,0,-1))); R.append(on(c+s*w,y+.22*k,5,(0,0,-1)))
        L,R=np.array(L),np.array(R); mid=(L+R)/2+[0,0,.03]; n=len(L); P=np.concatenate([L,mid,R]); F=[]
        for q in(0,1): F+=[[q*n+i,q*n+i+1,(q+1)*n+i+1,(q+1)*n+i][::s] for i in range(n-1)]
        C=np.repeat(NAVY[None]*1.25,len(P),0); C[2*n:]=WHITE*.75; parts.append((P,F,C,P[:,:2]*.1,weights(P,F,('torso',),4)))
    # 붉은 스카프
    k0=on(0,6.05,5,(0,0,-1))
    for s in(1,-1):
        n=9; q=np.linspace(0,1,n); c=np.c_[s*(.05+.42*q),k0[1]-1.75*q,np.full(n,k0[2]+.10)]; c[:,2]=[max(on(x,y,5,(0,0,-1))[2]+.05,k0[2]-.1) for x,y,_ in c]; w=(.10+.26*q)[:,None]; P,F=strip(c-w*[1,.2,0],c+w*[1,.2,0]); P[:,2]+=np.r_[np.zeros(n),.05*np.ones(n)]; parts.append((P,F,np.repeat(RED[None],len(P),0)*dirt(P,4,6)[0],P[:,:2]*.1,weights(P,F,('torso',),2)))
    n=10; m_=7; ph=np.arange(n)/n*2*np.pi; rows=[k0+np.c_[.17*np.sin(t)*np.cos(ph),np.full(n,.17*np.cos(t)),.12+.12*np.sin(t)*np.sin(ph)] for t in np.linspace(.05,np.pi-.05,m_)]; P,F=ring(rows,n); parts.append((P,F,np.repeat(RED[None]*.8,len(P),0),P[:,:2]*.1,weights(P,F,('torso',),2)))
    # 앞머리 : 이마를 가리는 일자 머리
    off=0; A=[[],[],[],[],[]]; 
    for q,(P,F,C,U,W) in enumerate(parts): A[0].append(P);A[1]+=[[a+off for a in f] for f in F];A[2].append(C);A[3].append(U);A[4].append(W);off+=len(P)
    put('uni',np.concatenate(A[0]),A[1],np.concatenate(A[2]),np.concatenate(A[3]),np.concatenate(A[4]))
if 'rag' in which:
    parts=[]
    def tear(P,F,cut):
        c=P[[f[0] for f in F]]; nz=fbm(c*[1,.25,1],2.2,3,9)-.5; P,F,_=sub(P,F,cut(c,nz)); par=list(range(len(P)))
        def fi(a):
            while par[a]!=a: par[a]=par[par[a]]; a=par[a]
            return a
        for f in F:
            for a in f[1:]: par[fi(a)]=fi(f[0])
        r=np.array([fi(a) for a in range(len(P))]); b=np.bincount(r).argmax(); return sub(P,F,[r[f[0]]==b for f in F])
    P,F=boxy(3.0,8.45,1.80,1.15,.62,5,.7); P,F,_=tear(P,F,lambda c,z:(c[:,1]>3.5+z*3.8)&(fbm(c,1.5,3,12)<.69)&~((abs(c[:,0])>2.45+z*1.6))); a,b=dirt(P,3,7,a=.75); parts.append((P,F,cav(P,F,4,7)[:,None]*np.array([.50,.47,.41])*a*(1-.6*b*np.array([.7,.85,1.])),P[:,:2]*.1,weights(P,F,('torso','limbs'),6)))
    legw=sum(Wb[:,jn.index(n)] for n in jn if n.startswith(('upperleg','lowerleg','foot','toe'))); P,F=shell(-4.2,4.0,-1,.15,14,1); P,F,_=tear(P,F,lambda c,z:c[:,1]>-2.6+z*5.2+.8*np.sign(c[:,0])); pin=P[:,1]>2.9; P=sim(P,F,pin,24,.18,9,.02,dist=.006); a,b=dirt(P,-4,2,a=.7); parts.append((P,F,cav(P,F,4,7)[:,None]*np.array([.15,.135,.12])*a*(1-.5*b),P[:,:2]*.1,weights(P,F,('torso','limbs'),4)))
    off=0; A=[[],[],[],[],[]]; 
    for q,(P,F,C,U,W) in enumerate(parts): A[0].append(P);A[1]+=[[a+off for a in f] for f in F];A[2].append(C);A[3].append(U);A[4].append(W);off+=len(P)
    put('rag',np.concatenate(A[0]),A[1],np.concatenate(A[2]),np.concatenate(A[3]),np.concatenate(A[4]))
if 'gat' in which:      # 갓 : 넓은 양태와 좁은 대우, 턱끈
    n=56; th=np.arange(n)/n*2*np.pi; c=np.cos(th); s=np.sin(th); y0=11.18; prof=[(2.95,-.16),(2.93,-.10),(2.4,.02),(1.8,.10),(1.25,.14),(.93,.15),(.90,.35),(.86,.9),(.82,1.42),(.79,1.50),(.40,1.53),(.02,1.54)]; warp=.05*np.sin(th*3+1)
    rows=[np.c_[r*c,y0+h+warp*(r/2.9)**2,.62+r*s*.99] for r,h in prof]; P,F=ring(rows,n); C=np.repeat(np.array([[.018,.017,.019]]),len(P),0); C*=.7+.8*(.5+.5*np.sin(np.arange(len(P))*1.9))[:,None]; C[n*5:n*7]*=2.2; t=-.10; q=P-[0,y0,.62]; P=np.c_[q[:,0],q[:,1]*np.cos(t)-q[:,2]*np.sin(t),q[:,1]*np.sin(t)+q[:,2]*np.cos(t)]+[0,y0,.62]
    P=list(P); F=list(F); C=list(C)
    for sd in(1,-1):       # 구슬 끈
        a=np.array([sd*.86,11.2,.7]); b=np.array([sd*.10,9.15,1.62]); m=np.array([sd*.98,9.9,.95]); 
        for k in np.linspace(0,1,24):
            p=(1-k)**2*a+2*k*(1-k)*m+k*k*b; o=len(P); r=.055 if int(k*23)%4 else .085; P+=[p+np.array(d)*r for d in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]; F+=[[o+x for x in f] for f in((0,2,4),(4,2,1),(1,2,5),(5,2,0),(4,3,0),(1,3,4),(5,3,1),(0,3,5))]; C+=[np.array([.05,.03,.022])]*6
    P=np.array(P); W=np.zeros((len(P),len(names_))); W[:,hd]=1; put('gat',P,F,np.array(C),P[:,:2]*.1,W)
pickle.dump(OUT,open('wear_'+'_'.join(which)+'.pkl','wb'))
