# ───────── 머리카락 : 매끈한 두피에서 가는 가닥을 촘촘히 심고, 젖은 결로 뭉친다
import tex_noise as tn; sst=tn.sst
hrng=np.random.default_rng(23); HC=np.array([0,eyeY+.42,.62]); hbones=[bi[n] for n in names if n=='head']
_hf=[f for f in F if M[f][:,hbones].sum(1).mean()>.4 or V[f][:,1].mean()>eyeY-.7]; _us=sorted({a for f in _hf for a in f}); _mp={a:i for i,a in enumerate(_us)}; _hf=[[_mp[a] for a in f] for f in _hf]
_S1,_f1,_=catmull(len(_us),_hf); _S2,_f2,_=catmull(_S1.shape[0],_f1); hv=_S2@(_S1@V[_us]); hn=vnorm(hv,_f2)           # 두피를 두 번 잘게 나눠 매끈하게
def hairline(P):
    q=P-HC; ph=np.abs(np.arctan2(q[:,0],q[:,2])); return np.interp(ph,[0,.35,.7,1.1,1.55,1.9,2.4,3.15],[.95,.90,.80,.52,.28,.02,-.58,-.84])+eyeY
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
def gap(G,amt=1.,wd=1.):
    q=G; y=q[...,1]; c=-.335+.03*np.sin(y*3); hw=.275*wd*np.interp(y,[eyeY-1.9,eyeY-1.2,eyeY-.5,eyeY+.22,eyeY+.55,eyeY+.80],[0,.38,.92,1.,.50,0.]); d0=q[...,0]-c; k=(q[...,2]>1.0)&(abs(d0)<hw); G=G.copy(); G[...,0]=np.where(k,c+np.where(d0>0,1,-1)*(hw+(abs(d0))*.12)*amt+d0*(1-amt),q[...,0]); return G
def pushout(G,lay):
    q=G.reshape(-1,3).copy(); l=np.repeat(lay,G.shape[1])*np.tile(np.minimum(1,np.arange(G.shape[1])/3+.02),len(G))
    for kd,A,Nn,k in((hk,hv,hn,8),(colk,ALL,ALN,6)): s,n_,d_=surf(kd,A,Nn,q,k); m=(s<l)&(d_<.9)&(s>-1.); q+=n_*((l-s)*m)[:,None]
    return q.reshape(G.shape)
# 속머리(빽빽한 바탕) · 겉머리 · 잔머리
def layerset(n,lr,lay,st,w,curt=.68,wf=None,over=6):
    p,nn=sample(n,over,wf); ln=hrng.uniform(*lr,n)*(.82+.36*tn.fbm(p,1.8,2,7)); la=hrng.uniform(*lay,n); g_,cu=grow(p,nn,ln,la,hrng.uniform(*st,n),0,curt); return g_,la,hrng.uniform(*w,n),cu
S1=layerset(430,(6.0,8.2),(.015,.06),(.2,.6),(.15,.23)); S2_=layerset(620,(5.2,8.9),(.05,.15),(.3,1.1),(.085,.16)); S3=layerset(330,(3.0,8.8),(.10,.24),(1.2,2.8),(.030,.060))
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
guides=smooth(guides,3); guides=gap(guides,1.); thin=(kind==2)&(hrng.random(len(guides))<.12); guides=pushout(guides,lay); guides=smooth(guides,2,1); gg=gap(guides,.9); guides=np.where(thin[:,None,None],guides,gg)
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
        for v in(-.5,.5): 
            PP.append(None)
        PP[-2:]=[np.empty((0,3))]*0 or []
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
