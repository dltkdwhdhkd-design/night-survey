# 형체 1 「긴머리」 : 모든 부품과 뼈대를 만든다 (단위 dm, 앞=+z, 위=+y)
from body import *; from cc import *
from scipy.spatial import cKDTree as KD
rng=np.random.default_rng(11)
V,VT,G=build(); V=sculpt(V,13380); B,names,M=bindings(V); nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
d=np.load('robe.npz'); assert np.allclose(d['V'][:13380][V[:13380,1]<8],V[:13380][V[:13380,1]<8],atol=1e-6),'robe 다시 계산 필요'
F,FT=faces(G,'body')
# 입안을 좁혀 꺼진 볼 밖으로 나오지 않게 한다
_c=np.array([np.mean([VT[t] for t in q],0) for q in FT]); _y=np.array([V[f][:,1].mean() for f in F]); _m=(_c[:,0]>.755)&(_c[:,1]<.145)&(_y>8); _in=sorted({a for f,q in zip(F,_m) if q for a in f}-{a for f,q in zip(F,_m) if not q for a in f})
_ring=np.array(sorted({a for f,q in zip(F,_m) if q for a in f}&{a for f,q in zip(F,_m) if not q for a in f})); _dr=np.linalg.norm(V[_in][:,None]-V[_ring][None],axis=2).min(1); _k=1-.56*np.clip(_dr/.10,0,1); V[_in,0]*=_k; print('입안 점',len(_in),abs(V[_in,0]).max())
def vnorm(P,F):
    N=np.zeros_like(P); 
    A=np.array([[f[0],f[1],f[2],f[3] if len(f)>3 else f[0]] for f in F]); n=np.cross(P[A[:,2]]-P[A[:,0]],P[A[:,3]]-P[A[:,1]])
    t=np.array([len(f)==3 for f in F]); 
    if t.any(): n[t]=np.cross(P[A[t,1]]-P[A[t,0]],P[A[t,2]]-P[A[t,0]])
    for k in range(4): np.add.at(N,A[:,k],n*(1 if k<3 else (~t)[:,None]))
    return nrm(N)
BN=vnorm(V[:13380],F); eye={s:V[14598:14670].mean(0) if s=='L' else V[14670:14742].mean(0) for s in 'LR'}
eyeY=(eye['L'][1]+eye['R'][1])/2
bones=[dict(name=n,parent=B[n]['parent'],pos=B[n]['head'],tail=B[n]['tail']) for n in names]; bi={n:i for i,n in enumerate(names)}
chains=[]
def add_chain(kind,name,pts,parent):
    ids=[]
    for k,p in enumerate(pts):
        n=f'{name}_{k}'; bi[n]=len(bones); bones.append(dict(name=n,parent=parent if k==0 else f'{name}_{k-1}',pos=np.array(p),tail=np.array(pts[min(k+1,len(pts)-1)]))); ids.append(bi[n])
    chains.append(dict(kind=kind,ids=ids,parent=parent)); return ids
parts={}
def put(name,P,UV,Q,W,mat,N=None,morph=None): parts[name]=dict(P=np.array(P,float),UV=np.array(UV,float),F=Q,W=W,mat=mat,N=N,morph=morph)
# ───────── 옷 : 허리 조이기
R=d['P'].copy(); RF=[[x for x in f if x>=0] for f in d['F'].tolist()]; RUV=d['UV']; P0=d['P0']; torso=abs(RUV[:,0]*10)<2.45+.06
bodykd=KD(V[:13380])
def cinch(R,y0,s,w,tilt=0):
    y=R[:,1]-y0-tilt*R[:,0]; c=np.array([0,0,.25]); q=R-c; q[:,1]=0; k=1-s*np.exp(-(y/w)**2); u=abs(RUV[:,0]*10); k=1+(k-1)*np.where(torso,1,np.exp(-((u-2.45)/.55)**2)); Q=R.copy(); Q[:,0]=q[:,0]*k; Q[:,2]=c[2]+q[:,2]*k; return Q
Y1,Y2=4.55,6.25
R=cinch(R,Y1,.36,.62,.05); R=cinch(R,Y2,.13,.35,-.06)
for _ in range(3):
    dd,ii=bodykd.query(R); sg=((R-V[ii])*BN[ii]).sum(1); k=torso&(R[:,1]>2)&(R[:,1]<6.7)&(sg<.10); R[k]+=BN[ii[k]]*(.10-sg[k])[:,None]
RN=vnorm(R,RF)
# ───────── 치마 자락 뼈 18줄 x 6마디
armw=M[:13380][:,[bi[f'{q}.{t}'] for q in('upperarm01','upperarm02','lowerarm01','lowerarm02','wrist') for t in 'LR']].sum(1); ux=abs(RUV[:,0]*10)
def near(sel,cand):
    c=np.where(cand)[0]; dd,ii=KD(V[c]).query(R[sel],k=6); w=1/(dd+.05)**2; w/=w.sum(1,keepdims=True); return np.einsum('ij,ijk->ik',w,M[c[ii]])
RW=near(np.ones(len(R),bool),np.ones(13380,bool)); q=(ux<=2.5)&(P0[:,1]<P0[:,1].max()-1.2); RW[q]=near(q,armw<.25); q=(ux>3.0); RW[q]=near(q,armw>.6)
import scipy.sparse as sp
_e=np.array(sorted({tuple(sorted(e)) for f in RF for e in zip(f,f[1:]+f[:1])})); _A=sp.coo_matrix((np.ones(len(_e)*2),(np.r_[_e[:,0],_e[:,1]],np.r_[_e[:,1],_e[:,0]])),(len(R),)*2).tocsr(); _A=sp.diags(1/np.maximum(np.asarray(_A.sum(1)).ravel(),1))@_A
for _ in range(36): RW=.35*RW+.65*(_A@RW)
def extend(W): return np.pad(W,((0,0),(0,len(bones)-W.shape[1])))
NS=18; ang=np.arctan2(R[:,0],R[:,2]-.25); ysk=np.linspace(2.2,-5.4,7); sk=[]
for a in range(NS):
    t=(a+.5)/NS*2*np.pi-np.pi; pts=[]
    for y in ysk:
        da=np.abs((ang-t+np.pi)%(2*np.pi)-np.pi); k=torso&(abs(R[:,1]-y)<.35)&(da<.30); p=R[k].mean(0) if k.any() else pts[-1]-[0,1.2,0]; p=p.copy(); p[1]=y; pts.append(p)
    sk.append(add_chain('skirt',f'skirt{a:02d}',pts,'root'))
RW=extend(RW); low=np.clip((2.5-R[:,1])/1.1,0,1)*torso; low=low*low*(3-2*low); fa=(ang+np.pi)/(2*np.pi)*NS-.5; a0=np.floor(fa).astype(int); fa-=a0
fy=np.clip((ysk[0]-R[:,1])/(ysk[0]-ysk[1]),0,5.999); j0=np.floor(fy).astype(int)
RW*=(1-low)[:,None]; idv=np.arange(len(R)); sk=np.array(sk)
# 뼈 k 는 k~k+1 마디를 움직인다. 이음매를 부드럽게 나눈다
fb=np.clip(fy-.5,0,5); b0=np.floor(fb).astype(int); fb-=b0
for da,wa in((0,1-fa),(1,fa)):
    c=(a0+da)%NS
    for db,wb in((0,1-fb),(1,fb)): np.add.at(RW,(idv,sk[c,np.minimum(b0+db,5)]),low*wa*wb)
# ───────── 소매 늘어진 자락
for s,sg in(('L',1),('R',-1)):
    a=B[f'lowerarm01.{s}']['head']; sh=B[f'upperarm01.{s}']['head']; wr=B[f'wrist.{s}']['head']
    slv=(~torso)&(R[:,0]*sg>0)
    for q,(c0,par) in enumerate(((sh*.35+a*.65,f'upperarm02.{s}'),(a*.80+wr*.2,f'lowerarm01.{s}'))):
        near=slv&(np.linalg.norm((R-c0)[:,[0,2]],axis=1)<1.0); yb=R[near,1].min() if near.any() else c0[1]-1.5
        pts=[c0+[0,-.25,0]]+[np.array([c0[0],c0[1]-.25+(yb-c0[1]+.25)*k/3,c0[2]-.05*k]) for k in(1,2,3)]
        ch=add_chain('sleeve',f'sleeve{s}{q}',pts,par); RW=extend(RW)
        drop=np.clip((c0[1]-.35-R[:,1])/1.2,0,1)*slv*np.exp(-(np.linalg.norm((R-c0)[:,[0,2]],axis=1)/1.1)**2); drop=np.minimum(drop,.92-RW[:,ch].sum(1))
        fk=np.clip((c0[1]-.25-R[:,1])/max(.3,(c0[1]-.25-yb)/3),0,2.99); k0=fk.astype(int); RW*=(1-drop)[:,None]; np.add.at(RW,(idv,np.array(ch)[k0]),drop)
put('robe',R,np.array([[RUV[f_i] for f_i in f] for f in RF],dtype=object) if 0 else RUV,RF,RW,'cloth')
parts['robe']['hem']=d['P0'][:,1]
# ───────── 깃 : 목둘레를 따라 한 겹 덧댄 천
from collections import Counter,defaultdict
E=Counter(tuple(sorted(e)) for f in RF for e in zip(f,f[1:]+f[:1])); adj=defaultdict(list)
for (a,b),c in E.items():
    if c==1: adj[a].append(b);adj[b].append(a)
st=[v for v in adj if abs(P0[v,0])<.95 and P0[v,1]>P0[:,1].max()-2.0]; loop=[min(st,key=lambda v:R[v,1]+(0 if R[v,2]>0 else 9))]
while True:
    n=[x for x in adj[loop[-1]] if x not in loop[-3:]]; 
    if not n or n[0]==loop[0] or len(loop)>400: break
    loop.append(n[0])
L=R[loop]; 
for _ in range(10): L=(np.roll(L,1,0)+2*L+np.roll(L,-1,0))/4
cen=L.mean(0); rk=KD(R); CP=[];CU=[];CF=[];nl=len(L); cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.r_[L,L[:1]],axis=0),axis=1))]
wd=[-.05,.12,.30,.48,.56]
Cn=np.array([nrm(RN[rk.query(p,k=20)[1]].mean(0)) for p in L]); Ct=nrm(np.roll(L,-1,0)-np.roll(L,1,0)); Co=nrm(np.cross(Cn,Ct)); Co*=np.sign((Co*(L-cen)).sum(1))[:,None]
for _ in range(14): Cn=nrm(np.roll(Cn,1,0)+2*Cn+np.roll(Cn,-1,0)); Co=nrm(np.roll(Co,1,0)+2*Co+np.roll(Co,-1,0))
for i in range(nl+1):
    p=L[i%nl]; n=Cn[i%nl]; o=Co[i%nl]
    for k,wk in enumerate(wd):
        q=p+o*wk; di,ix=rk.query(q,k=14); nn=nrm(RN[ix].mean(0)+n); base=(R[ix]*(1/(di+.02))[:,None]).sum(0)/(1/(di+.02)).sum(); lift=[.03,.075,.085,.075,.01][k]; q=q+nn*((base-q)@nn+lift)
        CP.append(q); CU.append([cum[i]*.1,wk*.1+3])
for i in range(nl):
    for k in range(4): a=i*5+k; CF.append([a,a+5,a+6,a+1])
CP=np.array(CP); 
if (vnorm(CP,CF)*nrm(CP-[0,7.5,.3])).sum(1).mean()<0: CF=[f[::-1] for f in CF]
di,ix=rk.query(CP,k=4); w=1/(di+.03); w/=w.sum(1,keepdims=True); put('collar',CP,CU,CF,np.einsum('ij,ijk->ik',w,RW[ix]),'cloth')
# ───────── 올 풀린 가장자리
bp=[];bu=[];bf=[];bw=[]; fr2=np.random.default_rng(8)
opp={}
for f in RF:
    for a_,b_ in zip(f,f[1:]+f[:1]):
        if E[tuple(sorted((a_,b_)))]==1: opp[(a_,b_)]=R[f].mean(0)
ls=set(loop)
for (a_,b_),cf in opp.items():
    if a_ in ls and b_ in ls: continue
    m_=(R[a_]+R[b_])/2; o_=nrm(m_-cf); o_=nrm(o_+np.array([0,-.55,0])); L_=fr2.uniform(.22,.55); u0=fr2.integers(0,16)/16; b0=len(bp)
    for q_,(p_,u_) in enumerate(((a_,u0),(b_,u0+1/16))):
        for r_ in(0,.5,1.): bp.append(R[p_]+o_*L_*r_-o_*.05*(r_==0)+RN[p_]*.02*(1-2*(r_==1)*fr2.random())); bu.append([u_,r_]); bw.append(RW[p_])
    bf+=[[b0,b0+3,b0+4,b0+1],[b0+1,b0+4,b0+5,b0+2]]
put('fringe',bp,bu,bf,np.array(bw),'fringe')
# ───────── 염습 끈 : 두 줄 + 매듭 + 늘어진 끝
from scipy.spatial import ConvexHull
def band(name,y0,tilt,wid,turns=1,seed=0):
    r2=np.random.default_rng(seed); PP=[];UU=[];FF=[]
    for tn in range(turns):
        k=torso&(abs(R[:,1]-y0-tilt*R[:,0])<.22); h=R[k][:,[0,2]]; hu=h[ConvexHull(h).vertices]; c=hu.mean(0); th=np.arctan2(hu[:,0]-c[0],hu[:,1]-c[1]); rr=np.linalg.norm(hu-c,axis=1); o=np.argsort(th); n=72; t=np.linspace(-np.pi,np.pi,n+1); rad=np.interp(t,th[o],rr[o],period=2*np.pi); rad[-1]=rad[0]
        for _ in range(2): x=rad[:-1]; x=(np.roll(x,1)+2*x+np.roll(x,-1))/4; rad=np.r_[x,x[0]]
        b=len(PP); off=.05+.03*tn; ph=r2.random()*6; yy=y0+(tn-.5*(turns-1))*wid*.7
        for i in range(n+1):
            a=t[i]; dirv=np.array([np.sin(a),0,np.cos(a)]); y=yy+tilt*(c[0]+rad[i]*np.sin(a))+.06*np.sin(a*2+ph)*(1 if tn else .4)
            tw=.5*np.sin(a*3+ph)
            for q,(v,l) in enumerate(((-.5,0),(-.25,.035),(.25,.035),(.5,0))):
                PP.append(np.array([c[0],y,c[1]])+dirv*(rad[i]+off+l+.03*tw*v)+[0,v*wid*(1+.12*np.sin(a*7+ph)),0]); UU.append([a*rad.mean()*.1,v*wid*.1+5+tn*.2+y0*.1])
        for i in range(n):
            for q in range(3): e=b+i*4+q; FF.append([e,e+4,e+5,e+1])
    PP=np.array(PP); 
    if (vnorm(PP,FF)*nrm((PP-PP.mean(0))*[1,0,1])).sum(1).mean()<0: FF=[f[::-1] for f in FF]
    di,ix=rk.query(PP,k=6); w=1/(di+.05); w/=w.sum(1,keepdims=True); put(name,PP,UU,FF,np.einsum('ij,ijk->ik',w,RW[ix]),'cloth'); return PP
def tail(name,p0,dirs,ln,wid,parent,nj=6,seed=0):
    r2=np.random.default_rng(seed); pts=[np.array(p0,float)]; v=np.array(dirs,float)
    for k in range(nj):
        v=nrm(v*.5+np.array([0,-1,0])*.5+r2.normal(size=3)*.06); q=pts[-1]+v*ln/nj
        di,ix=rk.query(q,k=8); nn=nrm(RN[ix].mean(0)); s=(q-R[ix].mean(0))@nn
        if s<.12 and di[0]<.8: q=q+nn*(.12-s)
        pts.append(q)
    pts=np.array(pts); ch=add_chain('strip',name,pts,parent); n=nj*4; t=np.linspace(0,nj,n+1); C=np.c_[[np.interp(t,range(nj+1),pts[:,k]) for k in range(3)]].T; PP=[];UU=[];W=[]
    for i,c in enumerate(C):
        di,ix=rk.query(c,k=8); nn=nrm(RN[ix].mean(0)); tg=nrm(C[min(i+1,n)]-C[max(i-1,0)]); sd=nrm(np.cross(tg,nn)); tw=np.radians(35*np.sin(i*.35+seed)); sd=sd*np.cos(tw)+nn*np.sin(tw)
        for q,vq in enumerate((-.5,0,.5)):
            PP.append(c+sd*vq*wid*(1-.25*i/n)+nn*(.02 if q==1 else 0)); UU.append([t[i]*ln/nj*.1,vq*wid*.1+7+seed*.1]); W.append((min(t[i],nj-.001),ch))
    FF=[[i*3+q,i*3+3+q,i*3+4+q,i*3+1+q] for i in range(n) for q in range(2)]; WW=np.zeros((len(PP),len(bones)))
    for i,(tt,ch_) in enumerate(W):
        f=np.clip(tt-.5,0,nj-1); a=int(f); WW[i,ch_[a]]+=1-(f-a); WW[i,ch_[min(a+1,nj-1)]]+=f-a
    put(name,PP,UU,FF,WW,'cloth')
def knot(name,c,r,W1,seed):
    n=90;m=7; t=np.linspace(0,2*np.pi,n,endpoint=False); r2=np.random.default_rng(seed)
    C=np.c_[(np.sin(t)+1.6*np.sin(2*t)),(np.cos(t)-1.6*np.cos(2*t))*.75,-np.sin(3*t)*.7]*r/2.4+c; T=nrm(np.roll(C,-1,0)-np.roll(C,1,0)); N=nrm(np.cross(T,[.1,.2,1.])); Bn=np.cross(T,N); PP=[];UU=[]
    for i in range(n):
        for k in range(m): a=k/m*2*np.pi; PP.append(C[i]+(N[i]*np.cos(a)*1.25+Bn[i]*np.sin(a)*.8)*r*.30); UU.append([i/n*.5,k/m*.1+9])
    FF=[[i*m+k,((i+1)%n)*m+k,((i+1)%n)*m+(k+1)%m,i*m+(k+1)%m] for i in range(n) for k in range(m)]
    PP=np.array(PP); 
    if np.mean([(vnorm(PP,FF)[i*m+k]@(PP[i*m+k]-C[i])) for i in range(0,n,9) for k in range(m)])<0: FF=[f[::-1] for f in FF]
    put(name,PP,UU,FF,np.repeat(W1[None],len(PP),0),'cloth')
b1=band('bandWaist',Y1,.05,.42,2,1); b2=band('bandChest',Y2,-.06,.34,1,2)
def front(P,x): k=(abs(P[:,0]-x)<.25)&(P[:,2]>0); return P[k][P[k][:,2].argmax()]
for nm,bp,x,s in(('Waist',b1,.42,3),('Chest',b2,-.30,4)):
    c=front(bp,x)+[0,0,.10]; W1=extend(parts['band'+nm]['W'])[KD(bp).query(c)[1]]; knot('knot'+nm,c,.24 if nm=='Waist' else .17,W1,s)
    par='spine04' if nm=='Waist' else 'spine02'
    tail(f'tail{nm}A',c+[.05,-.10,.06],[.3,-1,.25],4.6 if nm=='Waist' else 2.3,.34,par,7,s); tail(f'tail{nm}B',c+[-.05,-.10,.05],[-.35,-1,.2],3.3 if nm=='Waist' else 3.0,.30,par,6,s+5)
# ───────── 머리카락 : 매끈한 두피에서 가는 가닥을 촘촘히 심고, 젖은 결로 뭉친다
import tex_noise as tn; sst=tn.sst
hrng=np.random.default_rng(23); HC=np.array([0,eyeY+.42,.62]); hbones=[bi[n] for n in names if n=='head']
_hf=[f for f in F if M[f][:,hbones].sum(1).mean()>.4 or V[f][:,1].mean()>eyeY-.7]; _us=sorted({a for f in _hf for a in f}); _mp={a:i for i,a in enumerate(_us)}; _hf=[[_mp[a] for a in f] for f in _hf]
_S1,_f1,_=catmull(len(_us),_hf); _S2,_f2,_=catmull(_S1.shape[0],_f1); hv=_S2@(_S1@V[_us]); hn=vnorm(hv,_f2)           # 두피를 두 번 잘게 나눠 매끈하게
def hairline(P):
    q=P-HC; ph=np.abs(np.arctan2(q[:,0],q[:,2])); return np.interp(ph,[0,.35,.7,1.1,1.55,1.9,2.4,3.15],[.95,.90,.74,.30,.08,-.05,-.58,-.84])+eyeY
def onscalp(P,m=0.): return (P[:,1]>hairline(P)+m+.05*np.sin(P[:,0]*23+P[:,2]*17))&~((abs(P[:,0])>.66)&(P[:,1]<eyeY+.15)&(P[:,2]>.35))
_ff=np.array(_f2); _fc=hv[_ff].mean(1); _ok=onscalp(_fc); _ff=_ff[_ok]; _ar=np.linalg.norm(np.cross(hv[_ff[:,2]]-hv[_ff[:,0]],hv[_ff[:,3]]-hv[_ff[:,1]]),axis=1)/2
def sample(n,over=6,w=None):
    p=_ar*(1 if w is None else w(hv[_ff].mean(1))); i=hrng.choice(len(_ff),n*over,p=p/p.sum()); uv=hrng.random((n*over,2)); a,b,c,d_=(_ff[i,k] for k in range(4)); L=lambda A:(A[a]*(1-uv[:,:1])*(1-uv[:,1:])+A[b]*uv[:,:1]*(1-uv[:,1:])+A[c]*uv[:,:1]*uv[:,1:]+A[d_]*(1-uv[:,:1])*uv[:,1:]); P=L(hv);N=nrm(L(hn))
    k=[0]; dm=np.linalg.norm(P-P[0],axis=1)                      # 고르게 퍼지도록 골라낸다
    for _ in range(n-1): j=int(dm.argmax()); k.append(j); dm=np.minimum(dm,np.linalg.norm(P-P[j],axis=1))
    return P[k],N[k]
ALL=np.r_[V[:13380],R]; ALN=np.r_[BN,RN]; colk=KD(ALL); hk=KD(hv)
def surf(kd,P,N,q,k):
    d0,ix=kd.query(q,k=k,workers=-1); w=1/(d0+.03)**2; w/=w.sum(1,keepdims=True); nn=nrm((N[ix]*w[...,None]).sum(1)); return ((q-(P[ix]*w[...,None]).sum(1))*nn).sum(1),nn,d0[:,0]
RNG_=30
def grow(P0_,N0,ln,layer,stray,curl,curt_p=.68):
    n=len(P0_); part=-.12+.05*np.sin(P0_[:,2]*3); side=np.where(P0_[:,0]>part,1.,-1.); ph=np.arctan2(P0_[:,0],P0_[:,2]-HC[2]); aph=abs(ph); sm=lambda f,s:tn.fbm(P0_,f,2,s).astype(float)
    front=(aph<1.2)&(P0_[:,1]>eyeY+.45); curtain=front&(hrng.random(n)<curt_p*sst(1.25,.75,aph)); hang=hrng.uniform(.04,.34,n); sb=sst(1.35,2.3,aph)
    v=np.c_[side*(1.0-.62*sb)*(.8+.5*sm(2.2,1)),-.30-.5*sb,-.15*(aph>1.0)-1.0*sb]; cv=np.c_[side*(.02+.5*sm(2.5,2)),np.full(n,-.12),np.ones(n)]; v=nrm(np.where(curtain[:,None],cv,v)); v=nrm(v-N0*(v*N0).sum(1,keepdims=True))
    f1=hrng.random((n,3))*6.3; fr=hrng.uniform(.6,1.3,n); sub=4; ts=np.linspace(0,1,RNG_)**1.12; q=P0_-N0*.02; pts=[q.copy()]
    for k in range(1,RNG_):
        st=(ts[k]-ts[k-1])*ln/sub
        for s in range(sub):
            t=ts[k-1]+(ts[k]-ts[k-1])*s/sub; L=t*ln; g=np.minimum(1,.04+L*.55); nz=np.c_[np.sin(L*fr*1.7+f1[:,0]),0*L,np.cos(L*fr*1.4+f1[:,2])]*(stray*.05)[:,None]
            v=nrm(v*(1-.16*g)[:,None]+np.array([0,-1.,0])*(.17*g)[:,None]+nz*g[:,None]); q=q+v*st[:,None]
            sk=q[:,1]>np.where(curtain,eyeY+.52,np.where(aph<2,eyeY-.30,eyeY-1.0)); s1,n1,_=surf(hk,hv,hn,q,8); s2,n2,d2=surf(colk,ALL,ALN,q,6)
            tgt=layer*np.minimum(1,L/.5+.12); e=tgt-s1; a=np.where(e>0,1.,.30*sst(1.4,.3,L)+.10); q=q+n1*(e*a*sk)[:,None]; vt=v-n1*(v*n1).sum(1,keepdims=True)*.8; v=nrm(np.where(sk[:,None],vt,v))
            ps=(~sk)&(s2<layer)&(d2<1.); q=q+n2*((layer-s2)*ps)[:,None]; ps1=(~sk)&(s1<layer)&(s1>-.8)&(q[:,1]>eyeY-1.); q=q+n1*((layer-s1)*ps1)[:,None]
            zt=HC[2]+.98+hang; c=curtain&~sk&(q[:,1]>eyeY-1.7)&(q[:,2]<zt); q[c,2]+=((zt-q[:,2])*.16)[c]
        pts.append(q.copy())
    return np.stack(pts,1),curtain
def smooth(G,it=2,keep=2):
    for _ in range(it): m=G.copy(); m[:,1:-1]=(G[:,:-2]+2*G[:,1:-1]+G[:,2:])/4; m[:,:keep]=G[:,:keep]; G=m
    return G
def gap(G,amt=1.,wd=1.):          # 앞머리를 가르마에서 양옆으로 갈라 두 눈·코·입이 드러나게 한다
    y=G[...,1]; c=-.02+.035*np.sin(y*2.3+.6); hw=wd*np.interp(y,[eyeY-2.6,eyeY-1.75,eyeY-1.25,eyeY-.75,eyeY-.2,eyeY+.10,eyeY+.35,eyeY+.60,eyeY+.80],[.0,.26,.42,.51,.565,.53,.36,.14,0.]); z=G[...,2]>.45; band=z&(y<eyeY+.75)&(y>eyeY-1.5); d0=G[...,0]-c
    m=np.where(band.any(1),(d0*band).sum(1)/np.maximum(band.sum(1),1),1.); sd=np.where(m>0,1.,-1.)[:,None]; e=d0*sd; h=hw*amt; lim=hw+.34; ne=h+np.maximum(e+hw,0)*(lim-h)/np.maximum(hw+lim,1e-6); G=G.copy(); use=z&(hw>1e-3)&(e<lim); G[...,0]=np.where(use,c+sd*np.maximum(ne,h*.97),G[...,0]); return G
def pushout(G,lay,hug=None):
    q=G.reshape(-1,3).copy(); l=np.repeat(lay,G.shape[1])*np.tile(np.minimum(1,np.arange(G.shape[1])/3+.02),len(G))
    for kd,A,Nn,k in((hk,hv,hn,8),(colk,ALL,ALN,6)): s,n_,d_=surf(kd,A,Nn,q,k); m=(s<l)&(d_<.9)&(s>-1.); q+=n_*((l-s)*m)[:,None]
    if hug is not None:      # 두개골 위에서 뜬 가닥을 다시 눕힌다
        s,n_,d_=surf(hk,hv,hn,q,8); cu_=np.repeat(hug,G.shape[1]); m=(q[:,1]>np.where(cu_,eyeY+.55,eyeY-.35))&(s>l*1.3+.01)&(s<.8); q-=n_*((s-l*1.3-.01)*m*.9)[:,None]
    return q.reshape(G.shape)
# 속머리(빽빽한 바탕) · 겉머리 · 잔머리
def layerset(n,lr,lay,st,w,curt=.68,wf=None,over=6):
    p,nn=sample(n,over,wf); ln=hrng.uniform(*lr,n)*(.82+.36*tn.fbm(p,1.8,2,7)); la=hrng.uniform(*lay,n); g_,cu=grow(p,nn,ln,la,hrng.uniform(*st,n),0,curt); return g_,la,hrng.uniform(*w,n),cu
S1=layerset(700,(6.0,8.2),(.015,.06),(.2,.6),(.10,.165),.36); S2_=layerset(700,(5.2,8.9),(.05,.13),(.3,1.1),(.065,.12)); S3=layerset(330,(3.0,8.8),(.08,.15),(1.0,2.2),(.028,.055))
near_line=lambda P:np.exp(-((P[:,1]-hairline(P)-.05)/.10)**2)+.002
S4=layerset(260,(.7,2.2),(.012,.05),(1.5,3.),(.030,.055),.45,near_line,8)
guides=np.concatenate([S1[0],S2_[0],S3[0],S4[0]]); lay=np.concatenate([S1[1],S2_[1],S3[1],S4[1]]); wid=np.concatenate([S1[2],S2_[2],S3[2],S4[2]]); cur=np.concatenate([S1[3],S2_[3],S3[3],S4[3]]); kind=np.repeat([0,1,2,3],[len(S1[0]),len(S2_[0]),len(S3[0]),len(S4[0])])
# 젖은 머리 : 가까운 가닥끼리 끝으로 갈수록 모인다
NCL=120; big=np.where(kind<2)[0]; fe=np.c_[guides[:,0]*.8,guides[:,12]*1.1,cur[:,None]*.7]
def far(P,n): 
    o=[0]; dm=np.linalg.norm(P-P[0],axis=1)
    for _ in range(n-1): j=int(dm.argmax()); o.append(j); dm=np.minimum(dm,np.linalg.norm(P-P[j],axis=1))
    return o
ce=fe[big][far(fe[big],NCL)]
for _ in range(20): lb=np.linalg.norm(fe[big][:,None]-ce[None],axis=2).argmin(1); ce=np.array([fe[big][lb==k].mean(0) if (lb==k).any() else ce[k] for k in range(NCL)])
cl=np.linalg.norm(fe[:,None]-ce[None],axis=2).argmin(1); cl[big]=lb; CL=np.array([guides[big][lb==k].mean(0) if (lb==k).any() else guides[big][0] for k in range(NCL)]); t=np.linspace(0,1,RNG_); am=hrng.uniform(.25,.80,NCL); wa=hrng.uniform(.03,.13,NCL); wf_=hrng.uniform(1.2,2.8,NCL); wp=hrng.random((NCL,2))*6.3
CLW=CL.copy(); CLW[...,0]+=wa[:,None]*np.sin(t[None]*wf_[:,None]*6.3+wp[:,:1])*sst(.2,.8,t)[None]; CLW[...,2]+=wa[:,None]*.6*np.cos(t[None]*wf_[:,None]*5.1+wp[:,1:])*sst(.2,.8,t)[None]
c_=(am[cl]*np.array([.95,1.,.45,0.])[kind]*hrng.uniform(.5,1.15,len(guides)))[:,None]*sst(.16,.95,t)[None]; c_=np.clip(c_,0,.9)
guides=guides*(1-c_[...,None])+(CLW[cl]+(guides-CL[cl])*.0)*c_[...,None]+((CLW-CL)[cl])*(1-c_[...,None])*np.array([1,1,.6,0.])[kind][:,None,None]
guides=smooth(guides,3); guides=smooth(gap(guides,1.),2); thin=(kind==2)&(hrng.random(len(guides))<.035); guides=pushout(guides,lay,cur); guides=smooth(guides,2,1); guides=pushout(guides,lay*.9,cur); g0=guides; g1=pushout(smooth(gap(guides,.97),1),lay*.8); g1=gap(g1,.97); guides=np.where(thin[:,None,None],g0,g1)
for _ in range(4):      # 옷과 어깨에서 꺾인 마디만 골라 편다
    a_=nrm(np.diff(guides,axis=1)); kk=(a_[:,1:]*a_[:,:-1]).sum(-1)<.80; kk=np.pad(kk,((0,0),(1,1))); kk=kk|np.roll(kk,1,1)|np.roll(kk,-1,1); kk[:,:2]=False; guides=np.where(kk[...,None],smooth(guides,3,2),guides)
_q=guides.reshape(-1,3); _s,_,_=surf(hk,hv,hn,_q,8); _bad=((_s>.27)&(_q[:,1]>eyeY-.25)&(_q[:,2]<1.25)).reshape(len(guides),-1).any(1); _k=~_bad; guides,lay,wid,cur,kind,cl=guides[_k],lay[_k],wid[_k],cur[_k],kind[_k],cl[_k]; big=np.where(kind<2)[0]; print('들뜬 가닥 제거',_bad.sum())
# ───── 뼈 48줄 : 덩어리째 흔들린다
NH=48;NJ=10; feat=np.c_[guides[:,0]*.9,guides[:,11],guides[:,20]]; bg=feat[big]; ce=bg[far(bg,NH)]
for _ in range(25): lab=np.linalg.norm(bg[:,None]-ce[None],axis=2).argmin(1); ce=np.array([bg[lab==k].mean(0) if (lab==k).any() else ce[k] for k in range(NH)])
seg=np.linspace(0,1,NJ+1); HB=[]; ts=np.linspace(0,1,RNG_)**1.12
for k in range(NH):
    m=guides[big][lab==k].mean(0) if (lab==k).any() else guides[big][k]; HB.append(add_chain('hair',f'hair{k:02d}',np.c_[[np.interp(seg,ts,m[:,q]) for q in range(3)]].T,'head'))
HB=np.array(HB); Lg=np.linalg.norm(np.diff(guides,axis=1),axis=2).sum(1); Lc=np.array([np.linalg.norm(np.diff(np.array([bones[i]['pos'] for i in h]),axis=0),axis=1).sum() for h in HB])*NJ/(NJ-1)
dist=np.linalg.norm(feat[:,None]-ce[None],axis=2); nea=np.argsort(dist,1)[:,:2]
def cards(sel,name,ws=1.):
    PP=[];UU=[];FF=[];NN=[];CC=[];JJ=[]
    for g in sel:
        C=guides[g]; b=len(PP)*0+sum(len(x) for x in PP); kd=kind[g]; T=nrm(np.gradient(C,axis=0)); _,n2,_=surf(colk,ALL,ALN,C,6); O=nrm(n2*.7+nrm((C-[0,0,.35])*[1,.08,1])*.8); 
        for _ in range(4): O=nrm(np.r_[O[:1],(O[:-2]+2*O[1:-1]+O[2:])/4,O[-1:]])
        O=nrm(O-T*(O*T).sum(1,keepdims=True)); Sd=nrm(np.cross(T,O)); tw=np.radians(hrng.normal()*(10 if kd<2 else 40)+(hrng.normal()*25)*t); s=Sd*np.cos(tw)[:,None]+O*np.sin(tw)[:,None]
        w=wid[g]*ws*np.interp(t,[0,.05,.25,.65,1],[.55,.85,1.,.86,.34]) if kd<2 else wid[g]*np.interp(t,[0,.3,1],[1,1,.5]); 
        X=np.stack([C-s*w[:,None]*.5,C+s*w[:,None]*.5],1); N_=np.stack([nrm(O-s*.38),nrm(O+s*.38)],1); PP.append(X.reshape(-1,3)); NN.append(N_.reshape(-1,3))
        if kd==0: u0,uw=hrng.integers(0,6)/16,1/16; 
        elif kd==1: u0,uw=(6+hrng.integers(0,6))/16,1/16
        else: u0,uw=(12+hrng.integers(0,4))/16,1/16
        fl=hrng.random()<.5; U=np.zeros((RNG_,2,2)); U[:,0,0]=u0+uw*(.97 if fl else .03); U[:,1,0]=u0+uw*(.03 if fl else .97); U[...,1]=(.004+.992*np.interp(ts,[0,1],[hrng.uniform(0,.10),1.]))[:,None]; UU.append(U.reshape(-1,2))
        sh=(hrng.uniform(.62,1.18)*(.70 if kd==0 else 1.))*np.interp(ts,[0,.06,.3,1],[.42,.62,.95,1.08]); CC.append(np.repeat(sh[:,None],2,1).reshape(-1)); JJ.append((g,))
        for i in range(RNG_-1): e=b+i*2; FF.append([e,e+1,e+3,e+2])
    P=np.concatenate(PP); WW=np.zeros((len(P),len(bones))); i0=0
    for (g,) in JJ:
        d0,d1=dist[g,nea[g]]; w1=np.clip(.5*(d0/(d1+1e-6))**1.5,0,.5)
        for i in range(RNG_):
            for c,wc in((0,1-w1),(1,w1)):
                h=nea[g][c]; f=np.clip(ts[i]*Lg[g]/Lc[h]*NJ-.5,0,NJ-1); a=int(f); f-=a
                WW[i0:i0+2,HB[h][a]]+=wc*(1-f); WW[i0:i0+2,HB[h][min(a+1,NJ-1)]]+=wc*f
            i0+=2
    put(name,P,np.concatenate(UU),FF,WW,'hair',N=np.concatenate(NN)); parts[name]['C']=np.concatenate(CC); parts[name]['ring']=RNG_
import os; _lt=1.22 if os.environ.get('LITE') else 1.
isA=(hrng.random(len(guides))<np.array([.95,.62,.45,.8])[kind]); cards(np.where(isA)[0],'hairA',_lt); cards(np.where(~isA)[0],'hairB'); print('가닥 띠',len(guides),np.bincount(kind))
import json; rng.bit_generator.state=json.load(open('rng_after_hair.json'))   # 손톱·이 모양이 바뀌지 않게
# ───────── 이 · 잇몸 · 혀
def grid(fn,nu,nv,wrapu=True):
    PP=[];UU=[]
    for j in range(nv+1):
        for i in range(nu+(0 if wrapu else 1)): PP.append(fn(i/nu,j/nv)); UU.append([i/nu,j/nv])
    c=nu if wrapu else nu+1; FF=[[j*c+i,j*c+(i+1)%c,(j+1)*c+(i+1)%c,(j+1)*c+i] for j in range(nv) for i in range(nu)]; return np.array(PP),np.array(UU),FF
ub=V[15060:15128]; lb=V[14992:15060]; TP=[];TU=[];TF=[];TW=[]
def arch(bb,th,sc):
    hw=(bb[:,0].max()-bb[:,0].min())/2*.60*sc; z1=bb[:,2].max()-.035; z0=bb[:,2].min()+.02; return np.array([hw*np.sin(th),0,z0+(z1-z0)*max(np.cos(th),0)**.62])
for up,bb,bn in((1,ub,'head'),(0,lb,'jaw')):
    ys=(bb[:,1].min()+.02) if up else (bb[:,1].max()-.02); W1=np.zeros(len(bones)); W1[bi[bn]]=1; n=14
    ths=np.linspace(-1.42,1.42,n)
    for i,th in enumerate(ths):
        if (up and i==4) or (not up and i==9): continue
        k=abs(i-(n-1)/2); w=[.088,.070,.074,.068,.074,.085,.09][int(k)]*(1 if up else .84); h=[.150,.128,.165,.12,.11,.10,.09][int(k)]*rng.uniform(.88,1.12); dp=[.05,.05,.062,.075,.085,.10,.10][int(k)]
        c=arch(bb,th,1.0); c[1]=ys; a=th*1.02; Rr=ry(np.degrees(a)+rng.normal()*7)@rz(rng.normal()*7)@rx(rng.normal()*5); s=-1 if up else 1
        def f(u,v):
            t=u*2*np.pi; e=.62; x=np.sign(np.cos(t))*abs(np.cos(t))**e; z=np.sign(np.sin(t))*abs(np.sin(t))**e
            r=np.interp(v,[0,.15,.6,.88,.97,1],[.62,.82,1.,.96,.72,.0]); rz_=np.interp(v,[0,.3,.7,.95,1],[1.,1.,.72,.34,.0]); y=min(v,.97)*h*(1-(.12*x*x if k in(2,) else 0)); return Rr@np.array([x*w/2*r,s*(y-.03),z*dp/2*rz_])+c
        p,u,ff=grid(f,12,9); b=len(TP); TP+=list(p); TU+=list(u*[.25,1]+[rng.integers(4)/4,0]); q=[[b+x for x in f_] for f_ in ff]; n0=vnorm(p,ff); 
        if (n0*(p-p.mean(0))).sum()<0: q=[x[::-1] for x in q]
        TF+=q; TW+=[W1]*len(p)
    def gf(u,v):
        th=-1.55+3.1*u; c=arch(bb,th,1.0); a=v*2*np.pi; o=nrm(np.array([np.sin(th),0,np.cos(th)])); s=1 if up else -1; bump=.012*abs(np.sin(u*n*np.pi)); return c+o*(np.cos(a)*.062)+np.array([0,s*(.07+np.sin(a)*.075+bump)+ys,0])*[0,1,0]
    p,u,ff=grid(gf,60,10,False); n0=vnorm(p,ff); cen=np.array([gf(x,0)*.5+gf(x,.5)*.5 for x in u[:,0]])
    if (n0*(p-cen)).sum()<0: ff=[x[::-1] for x in ff]
    put('gumU' if up else 'gumL',p,u*[3,1],ff,np.repeat(W1[None],len(p),0),'flesh')
put('teeth',TP,TU,TF,np.array(TW),'teeth')
tf,_=faces(G,'helper-tongue'); ti=sorted({a for f in tf for a in f}); mp={a:i for i,a in enumerate(ti)}; tp=V[ti]; tp=(tp-tp.mean(0))*[.88,.9,1.0]+tp.mean(0)-[0,.03,.02]; tf=[[mp[a] for a in f] for f in tf]; S,tf2,_=catmull(len(tp),tf); P2=S@tp; Wt=extend(M)[ti]; Wt[Wt.sum(1)==0,bi['jaw']]=1; put('tongue',P2,P2[:,[0,2]]*1.5,tf2,S@Wt,'flesh')
# ───────── 눈
for s,r0 in(('L',(14598,14670)),('R',(14670,14742))):
    q=V[r0[0]:r0[1]]; c=q.mean(0); c=(q.min(0)+q.max(0))/2; r=np.ptp(q[:,0])/2*.985
    def f(u,v):
        a=u*2*np.pi; e=v*np.pi*.80; z=np.cos(e); rr=np.sin(e); bul=.055*np.exp(-(e/.42)**4); return np.array([rr*np.cos(a),rr*np.sin(a),z+bul])*r+c
    p,u,ff=grid(f,40,26); e=u[:,1]*.80; uv=np.c_[.5+e*.62*np.cos(u[:,0]*2*np.pi),.5+e*.62*np.sin(u[:,0]*2*np.pi)]; 
    if (vnorm(p,ff)*(p-c)).sum()<0: ff=[x[::-1] for x in ff]
    W1=np.zeros((len(p),len(bones))); W1[:,bi[f'eye.{s}']]=1; put('eye'+s,p,uv,ff,W1,'eye'); bones[bi[f'eye.{s}']]['pos']=c
# ───────── 손톱 · 발톱
NP=[];NU=[];NF=[];NW=[]
for s in 'LR':
    hp=[B[f'finger{f}-1.{s}']['head'] for f in(2,5)]; hd=nrm(B[f'finger3-1.{s}']['head']-B[f'wrist.{s}']['head']); up0=nrm(np.cross(hd,hp[1]-hp[0])); up0=up0 if up0[1]>0 else -up0
    for kind_,fs in(('finger',range(1,6)),('toe',range(1,6))):
        for f in fs:
            bn=f'{kind_}{f}-{3 if not(kind_=="toe" and f==1) else 2}.{s}'; b=B[bn]; ax=nrm(b['tail']-b['head']); up=up0 if kind_=='finger' else np.array([0,1.,0])
            if kind_=='finger' and f==1: up=nrm(up0*.35+nrm(np.cross(ax,up0))*(1 if s=='L' else -1)*-.9)
            up=nrm(up-ax*(up@ax)); sd=np.cross(up,ax); k=np.where(M[:,bi[bn]][:13380]>.35)[0]; q=V[k]; al=(q-b['head'])@ax; tip=al.max(); ctr=b['head']+ax*(tip-.12)
            sel=abs((q-ctr)@ax)<.09; loc=q[sel] if sel.sum()>3 else q; hw=np.ptp(loc@sd)/2*.80; cx=((loc@sd).max()+(loc@sd).min())/2-ctr@sd; top=((loc-ctr)@up).max()
            ext=(rng.uniform(.13,.24) if kind_=='finger' else rng.uniform(.0,.05)); ln=.17+ext if kind_=='finger' else .11+ext; jag=rng.normal(size=9)*.018
            def fn(u,v):
                x=(u-.5)*2; w=hw*(1-.30*max(0,v-.45)/.55*(1 if kind_=='finger' else .2)); y=top*(1-.42*x*x)+.012-(.20*max(0,v-.45)**2 if kind_=='finger' else .03*v*v); return ctr+sd*(cx+x*w)+up*y+ax*(-.05+v*ln+(jag[int(u*8)] if v>.99 else 0)-.02*x*x*(v>.8))
            p,u,ff=grid(fn,8,9,False); b0=len(NP); 
            if (vnorm(p,ff)@up).mean()<0: ff=[x[::-1] for x in ff]
            NP+=list(p);NU+=list(u);NF+=[[b0+x for x in q_] for q_ in ff]; W1=np.zeros(len(bones)); W1[bi[bn]]=1; NW+=[W1]*len(p)
put('nails',NP,NU,NF,np.array(NW),'nail')
# ───────── 몸 : 옷에 가려지는 면을 빼고 한 번 더 잘게 나눈다 + 표정
P=V[:13380]; fc=np.array([P[f].mean(0) for f in F]); 
arm=np.array([M[f][:,[bi[f'{b}.{s}'] for b in('upperarm01','upperarm02','shoulder01') for s in 'LR']].sum(1).mean() for f in F]); 
hide=((fc[:,1]>1.2)&(fc[:,1]<6.3)&(abs(fc[:,0])<1.9)&(arm<.5)&(fc[:,2]<2.2))
lowarm=np.array([M[f][:,[bi[f'{b}.{s}'] for b in('lowerarm01','lowerarm02','wrist') for s in 'LR']].sum(1).mean() for f in F]); hide&=~(lowarm>.5)
keep=[i for i in range(len(F)) if not hide[i]]; F1=[F[i] for i in keep]; T1=[[VT[t] for t in FT[i]] for i in keep]
import body as _b; g=_b.g
def morph(fn): U=V.copy(); fn(U); return (U-V)[:13380]
def m_scream(U):
    t=lambda n,w:target(U,n,w); t('expression/units/asian/mouth-open',.8); t('expression/units/asian/eyebrows-left-inner-up',.7);t('expression/units/asian/eyebrows-right-inner-up',.9)
    for e in('left','right'): t(f'expression/units/asian/eye-{e}-opened-up',.8)
    Q=U[:13380]; m=(B['oris01']['head']+B['oris05']['head'])/2; D=np.zeros_like(Q)
    for s in(1,-1): D[:,0]-=s*.07*g(Q,[s*.42,m[1]-.05,1.45],(.22,.35,.4)); D[:,2]-=.05*g(Q,[s*.4,m[1]+.1,1.4],(.2,.3,.4))
    Q+=D
def m_grin(U):
    t=lambda n,w:target(U,n,w); t('expression/units/asian/mouth-corner-puller',1.15); t('expression/units/asian/mouth-retraction',.7); t('mouth/mouth-scale-horiz-incr',.6)
def m_shut(U):
    for e in('left','right'): target(U,f'expression/units/asian/eye-{e}-closure',1.)
mo=[morph(m_scream),morph(m_grin),morph(m_shut)]
import os; LITE=bool(os.environ.get('LITE'))
S,F2,par=catmull(13380,F1)
used=np.array(sorted({a for f in F2 for a in f})); rm=-np.ones(S.shape[0],int); rm[used]=np.arange(len(used)); S=S[used]; F2=[[int(rm[a]) for a in f] for f in F2]; U2=sub_uv(T1,par)
BP=S@P; BW=S@extend(M[:13380]); U2=np.array(U2); fcen=np.array([BP[f].mean(0) for f in F2]); fu=U2.mean(1)
hw=BW[:,[bi[n] for n in names if (lambda q:[q:=B[q]['parent'] for _ in range(12) if q and q!='head'] and q=='head')(n) or n=='head']].sum(1)
mouth=(fu[:,0]>.755)&(fu[:,1]<.145)&(fcen[:,1]>8); ishead=np.array([hw[f].mean() for f in F2])>.35; ishead&=~mouth; limb=(fu[:,1]<.20)&(fu[:,0]<.78)&~ishead&~mouth
zc_=HC[2]-.20; y0_=eyeY-1.75; y1_=eyeY+1.55
# ── 정밀 조각 : 한 번 더 나눈 면에서 깎고, 얼굴은 그 촘촘한 면을 그대로 쓴다
import sculpt2 as sk; import pickle as _pk, hashlib
n1=len(BP); S3,F3,par3=catmull(n1,F2); PA=S3@BP; Bh={b['name']:dict(head=b['pos'],tail=b['tail']) for b in bones}
_key='/tmp/sk_'+hashlib.md5(open('sculpt2.py','rb').read()+PA.tobytes()).hexdigest()+'.npy'
DA=np.load(_key) if os.path.exists(_key) else sk.sculpt(PA,F3,eyeY,Bh); np.save(_key,DA)
PB=PA+DA; W3=S3@BW; mo3=[S3@(S@m) for m in mo]; pf=np.array([i for i,_ in par3]); hf=ishead[pf]
_ed={}                                                   # 촘촘한 얼굴과 성긴 목이 만나는 줄을 맞춘다
for i,f in enumerate(F2):
    for a,b in zip(f,f[1:]+f[:1]): _ed.setdefault((min(a,b),max(a,b)),set()).add(bool(ishead[i]))
for j,(e,q) in enumerate(_ed.items()):
    if len(q)==2:
        for X in(PA,PB,W3,*mo3): X[n1+j]=(X[e[0]]+X[e[1]])/2
_im=np.zeros(len(PB),bool); _im[np.unique(np.array(F3)[mouth[pf]])]=1; _im[np.unique(np.array(F3)[~mouth[pf]])]=0; _yy=PA[:,1]-eyeY; PB[:,2]-=_im*.075*sk.sst(-.705,-.64,_yy)*sk.sst(-.40,-.5,_yy)*(PA[:,2]>1.5)
for _g in('gumU',): parts[_g]['P'][:,2]-=.045*sk.sst(-.70,-.62,parts[_g]['P'][:,1]-eyeY)
NB=sk.vn(PB,F3); _A=sk.smoother(len(PB),F3); _l=(_A@PB-PB); _el=np.sqrt((np.linalg.norm(_l,axis=1)**2).mean()); cav=(_l*NB).sum(1); cav=.5*cav+.5*(_A@cav); cv2_=PB.copy()
for _ in range(9): cv2_=_A@cv2_
cavb=((cv2_-PB)*NB).sum(1)
print('조각',abs(DA).max(),len(PB))
def cyl(p):
    ph=np.arctan2(p[:,0],p[:,2]-zc_); t=ph/np.pi; return np.c_[.5+.5*t*(1.3-.3*t*t),(p[:,1]-y0_)/(y1_-y0_)]
def sel(mask,name,mat_,uvf,fine=False):
    idx=np.where(mask[pf] if fine else mask)[0]; ff=[(F3 if fine else F2)[i] for i in idx]; us=sorted({a for f in ff for a in f}); mp_={a:i for i,a in enumerate(us)}; ff=[[mp_[a] for a in f] for f in ff]
    put(name,PB[us],uvf(idx,us,ff,PA),ff,W3[us],mat_,N=NB[us],morph=[m[us] for m in mo3]); parts[name]['P0']=PA[us]; parts[name]['cav']=np.c_[cav[us],cavb[us]]
def uv_head(idx,us,ff,PA):
    c=cyl(PA[us]); o=np.array([[c[a] for a in f] for f in ff]); u=o[...,0]; w=(u.max(1)-u.min(1))>.5; k=w[:,None]&(u<.5); u[k]+=1; o[...,0]=u; return o*[.98,1]+[.01,0]
def uv_limb(idx,us,ff,PA):
    o=U2[idx].copy(); c=fu[idx,0]; q=np.where(c<.197,0,np.where(c<.362,1,np.where(c<.565,2,3))); bx=np.array([[.02,.0],[.195,.0],[.36,.0],[.565,.0]]); o=(o-bx[q][:,None])*2.4; o[...,0]+=(q%2)[:,None]*.5; o[...,1]+=(q//2)[:,None]*.5; return o
sel(ishead,'head','skin_head',uv_head,not LITE); sel(limb,'limbs','skin_limb',uv_limb); sel(mouth,'mouthin','flesh',lambda i,u,f,_:U2[i]*3); sel(~(ishead|limb|mouth),'torso','skin_body',lambda i,u,f,_:U2[i])
# ── 눈꺼풀 가장자리의 젖은 살, 눈머리 살점, 속눈썹
hp_=parts['head']['P']; hk_=np.where((hp_[:,2]>1.35)&(abs(hp_[:,1]-eyeY)<.35)&(abs(hp_[:,0])<.62))[0]; Hm=parts['head']; WP=[];WF=[];WW=[];WM=[[],[],[]]; LP=[];LF=[];LW=[];LM=[[],[],[]]
tf_=np.array([[f[a] for a in q] for f in Hm['F'] if len(set(f)&set(hk_.tolist()))==4 for q in((0,1,2),(0,2,3))]); nz_=np.cross(hp_[tf_[:,1]]-hp_[tf_[:,0]],hp_[tf_[:,2]]-hp_[tf_[:,0]])[:,2]; tf_=tf_[nz_>1e-7]
def skinz(xy):      # 정면에서 본 살갗의 가장 앞 z
    o=np.full(len(xy),-9.); a,b,c=(hp_[tf_[:,k]] for k in range(3)); d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    for i,(x,y) in enumerate(xy):
        u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d; v=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d; k=(u>=-.001)&(v>=-.001)&(u+v<=1.001)
        if k.any(): o[i]=(a[k,2]*(1-u[k]-v[k])+b[k,2]*u[k]+c[k,2]*v[k]).max()
    return o
hkd=KD(hp_[hk_])
def attach(Q,PP,FF,WWs,MM,ff):
    b0=len(PP); PP+=list(Q); FF+=[[b0+a for a in f] for f in ff]; dd,ii=hkd.query(Q,k=4); w=1/(dd+.004)**2; w/=w.sum(1,keepdims=True); ii=hk_[ii]; ww=np.einsum('ij,ijk->ik',w,extend(Hm['W'])[ii]); WWs+=list(ww); [MM[q].extend(np.einsum('ij,ijk->ik',w,Hm['morph'][q][ii])) for q in range(3)]
for s_ in 'LR':
    ep=parts['eye'+s_]['P']; ec=(ep.min(0)+ep.max(0))/2; er=np.ptp(ep[:,0])/2; rim=[]; sg=1 if s_=='L' else -1
    for a in np.linspace(0,2*np.pi,49)[:-1]:
        t=np.linspace(.04,.98,95)*er; xy=ec[:2]+np.c_[np.cos(a)*t,np.sin(a)*t]; ze=ec[2]+np.sqrt(np.maximum(er*er-t*t,0)); k=np.where(skinz(xy)>ze-.002)[0]; j=k[0] if len(k) else len(t)-1; rim.append([*xy[j],ze[j]])
    rim=np.array(rim); 
    for _ in range(3): rim=(np.roll(rim,1,0)+2*rim+np.roll(rim,-1,0))/4
    n=len(rim); tg=nrm(np.roll(rim,-1,0)-np.roll(rim,1,0)); no=nrm(rim-ec); bi_=np.cross(tg,no); m=7; Q=[]
    for i in range(n):
        low=rim[i,1]<ec[1]; r1=.0062 if low else .0045
        for k in range(m): q=k/m*2*np.pi; Q.append(rim[i]+no[i]*np.cos(q)*r1*1.0+bi_[i]*np.sin(q)*r1*1.25)
    ff=[[i*m+k,i*m+(k+1)%m,((i+1)%n)*m+(k+1)%m,((i+1)%n)*m+k] for i in range(n) for k in range(m)]; Q=np.array(Q)
    if (vnorm(Q,ff)*(Q-np.repeat(rim,m,0))).sum()<0: ff=[f[::-1] for f in ff]
    attach(Q,WP,WF,WW,WM,ff); inn=rim[np.argmin(rim[:,0]*sg)]
    p_,u_,ff=grid(lambda u,v:inn+np.array([sg*.012,0,-.002])+np.array([np.cos(u*2*np.pi)*np.sin(v*np.pi)*.021,np.cos(v*np.pi)*.017,np.sin(u*2*np.pi)*np.sin(v*np.pi)*.013]),12,8)
    if (vnorm(p_,ff)*(p_-p_.mean(0))).sum()<0: ff=[f[::-1] for f in ff]
    attach(p_,WP,WF,WW,WM,ff); lr_=np.random.default_rng(3 if s_=='L' else 4)
    for i in range(92):
        k=lr_.integers(0,n); up_=rim[k,1]>ec[1]+.02; lo_=rim[k,1]<ec[1]-.05
        if not(up_ or lo_) or (lo_ and lr_.random()<.72): continue
        o=rim[k]+no[k]*.010+tg[k]*lr_.normal()*.012; u=1 if up_ else -1; L=(.078 if up_ else .034)*lr_.uniform(.45,1.1); out=np.array([(o[0]-ec[0])*1.6+lr_.normal()*.10,u*(.55 if up_ else .6),.85]); out=nrm(out); w=.0022; sd=nrm(np.cross(out,[0,0,1.]))
        c=[o+out*L*t+np.array([0,u*(t*t*.45 if up_ else -.1*t*t)*L,0])*1. for t in(0,.4,.75,1.)]; Q=[]; [Q.extend([c[j]-sd*w*e,c[j]+sd*w*e]) for j,e in enumerate((1,.8,.45,.06))]; attach(np.array(Q),LP,LF,LW,LM,[[j*2,j*2+1,j*2+3,j*2+2] for j in range(3)])
for nm,(a,b,c,d,mt_) in dict(wet=(WP,WF,WW,WM,'wet'),lash=(LP,LF,LW,LM,'lash')).items(): put(nm,a,np.zeros((len(a),2)),b,np.array(c),mt_,morph=[np.array(q) for q in d])
for p in parts.values(): p['W']=extend(p['W'])
import pickle; pickle.dump(dict(parts=parts,bones=bones,chains=chains,eye=eye,HC=HC,names=names),open('parts-lite.pkl' if LITE else 'parts.pkl','wb'))
print('bones',len(bones),{c:sum(1 for x in chains if x['kind']==c) for c in('hair','skirt','sleeve','strip')}); print({k:(len(p['P']),len(p['F'])) for k,p in parts.items()}, 'tris',sum(sum(len(f)-2 for f in p['F']) for p in parts.values()))
