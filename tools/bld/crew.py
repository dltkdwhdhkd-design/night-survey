# 조사원 두 사람 : 메이크휴먼 CC0 몸에 두꺼운 점퍼, 바지, 장화, 두건, 방진 마스크를 입힌다
from mh import *; import pickle,struct,subprocess
import re
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
BN=['root','spine','chest','neck','head','clav.L','ua.L','la.L','hand.L','clav.R','ua.R','la.R','hand.R','ul.L','ll.L','ft.L','ul.R','ll.R','ft.R']; PA=dict(root=None,spine='root',chest='spine',neck='chest',head='neck'); 
for s in 'LR': PA.update({f'clav.{s}':'chest',f'ua.{s}':f'clav.{s}',f'la.{s}':f'ua.{s}',f'hand.{s}':f'la.{s}',f'ul.{s}':'root',f'll.{s}':f'ul.{s}',f'ft.{s}':f'll.{s}'})
SRC=dict(root='root',spine='spine04',chest='spine02',neck='neck01',head='head'); [SRC.update({f'clav.{s}':f'clavicle.{s}',f'ua.{s}':f'upperarm01.{s}',f'la.{s}':f'lowerarm01.{s}',f'hand.{s}':f'wrist.{s}',f'ul.{s}':f'upperleg01.{s}',f'll.{s}':f'lowerleg01.{s}',f'ft.{s}':f'foot.{s}'}) for s in 'LR']; INV={v:k for k,v in SRC.items()}
def make(sex,seed):
    V,VT,G=load(); t=lambda n,w:target(V,n,w); t(f'macrodetails/asian-{sex}-young',1.); t(f'macrodetails/universal-{sex}-young-averagemuscle-averageweight',1.); 
    B,W=skeleton(V)
    def red(n):
        while n not in INV: n=B[n]['parent']; 
        return INV[n]
    M=np.zeros((len(V),len(BN)))
    for n,w in W.items():
        k=BN.index(red(n) if n in B else 'root')
        for i,x in w: M[i,k]+=x
    M/=np.maximum(M.sum(1,keepdims=True),1e-9); F=[[a for a,_ in f] for f in G['body']]; dom=np.array([BN[k] for k in M.argmax(1)]); reg=np.array([k.split('.')[0] for k in dom]); y0=V[np.unique(np.array(sum(F,[])))][:,1].min(); H=lambda n:B[SRC[n]]['head']
    P=[]
    def sub(sel,mat,col,infl,it=0,push=None,keep=.0):
        q=[f for f in F if sel(f)]; ids=np.unique(sum(q,[])); mp={a:i for i,a in enumerate(ids)}; q=[[mp[a] for a in f] for f in q]; X=V[ids].copy(); E=set()
        for f in q:
            for a,b in zip(f,f[1:]+f[:1]): E.add((min(a,b),max(a,b)))
        E=np.array(list(E)); deg=np.bincount(E.ravel(),minlength=len(X))[:,None]
        for _ in range(it): S=np.zeros_like(X); np.add.at(S,E[:,0],X[E[:,1]]); np.add.at(S,E[:,1],X[E[:,0]]); X=X*.45+S/deg*.55
        N=vn(X,q); w=M[ids]; 
        for _ in range(3 if it else 0): S=np.zeros_like(w); np.add.at(S,E[:,0],w[E[:,1]]); np.add.at(S,E[:,1],w[E[:,0]]); w=w*.5+S/deg*.5
        X=X+N*(infl if np.isscalar(infl) else infl(X,N)[:,None]); 
        if push: X=push(X)
        P.append(dict(P=X,F=q,N=vn(X,q),W=w,mat=mat,C=col(X) if callable(col) else np.tile(col,(len(X),1)),box=True)); return P[-1]
    def vn(X,q):
        N=np.zeros_like(X)
        for f in q: n=np.cross(X[f[1]]-X[f[0]],X[f[2]]-X[f[0]]); N[f]+=n
        return nrm(N)
    R=lambda f:reg[f[0]]; Y=lambda f:V[f,1].mean(); hipy=H('ul.L')[1]; kn=H('ll.L')[1]; q=np.random.default_rng(seed); eL,eR=B['eye.L']['head'],B['eye.R']['head']; ey=eL[1]; hc=np.array([0,ey+.25,V[(reg=='head')][:,2].mean()*0+.35]); sk=np.array([.40,.25,.17]); JK=np.array([.30,.31,.30]); TR=np.array([.085,.088,.095])
    sub(lambda f:R(f) in('head','neck'),'skin',lambda X:np.tile(sk,(len(X),1))*(1-.35*np.exp(-((X[:,1:2]-ey-.23)/.045)**2)*(np.abs(np.abs(X[:,:1])-.33)<.17)*(X[:,2:3]>.7)),0)
    from scipy.spatial import cKDTree as KD
    body=np.unique(sum(F,[])); kd=KD(V[body])
    def near(X,regs,k=8): ids=body[np.isin(reg[body],regs)]; d,i=KD(V[ids]).query(X,k=k); w=1/(d+.05)**2; w/=w.sum(1,keepdims=True); return (M[ids[i]]*w[...,None]).sum(1)
    # 몸을 따라 고리를 두르고, 고리마다 살보다 바깥으로 둥글게 감싼다 → 헐렁한 옷
    def garment(cen,regs,off,mat,col,n=26,slab=.16,wr=.05,fr=5.,sd=0,minr=.0,cap=False,wregs=None,sm=2,mx=None,tp=()):
        cen=np.array(cen,float); T=nrm(np.gradient(cen,axis=0)); ids=body[np.isin(reg[body],regs)]; B_=V[ids]; up=np.array([0,0,1.]); Rg=[]; a=np.arange(n)/n*2*np.pi; ax=[]
        for c,t in zip(cen,T):
            u=nrm(np.cross(np.array([0,1.,0]) if abs(t[1])<.6 else up,t)); v=np.cross(t,u); ax.append((u,v)); d=B_-c; m=np.abs(d@t)<slab; m&=np.linalg.norm(d-np.outer(d@t,t),axis=1)<(1.35 if len(regs)<3 else 4); q=d[m] if m.sum()>5 else d[np.argsort(np.linalg.norm(d,axis=1))[:12]]; x=q@u; y=q@v; Rg.append([max(minr,(x*np.cos(k)+y*np.sin(k)).max()) for k in a])
        Rg=np.array(Rg); Rg=np.minimum(Rg,mx) if mx else Rg
        for _ in range(sm): Rg[1:-1]=Rg[1:-1]*.5+(Rg[:-2]+Rg[2:])*.25
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]; o=off(L/L[-1]); X=[]
        # 받침 거리(지지 함수)에서 볼록한 둘레를 되살린다
        for i,(c,(u,v)) in enumerate(zip(cen,ax)):
            h=Rg[i]; dh=(np.roll(h,-1)-np.roll(h,1))/(2*a[1]); px=h*np.cos(a)-dh*np.sin(a); py=h*np.sin(a)+dh*np.cos(a); l=np.hypot(px,py)+1e-9; f=1+(o[i]+wr*(np.sin(L[i]*fr+np.sin(a*2+sd)*1.6+sd)*.6+np.sin(L[i]*fr*.53+a*3+sd)*.5)*min(1,4*L[i]/L[-1],4*(1-L[i]/L[-1])+.3))/l; X.append(c+np.outer(px*f,u)+np.outer(py*f,v))
        for i,z in enumerate(tp): X[i]=cen[i]+(X[i]-cen[i])*z
        X=np.concatenate(X); m=len(cen); Q=[[i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k] for i in range(m-1) for k in range(n)]
        if cap: X=np.r_[X,[cen[-1]+T[-1]*.05]]; Q+=[[(m-1)*n+k,(m-1)*n+(k+1)%n,len(X)-1] for k in range(n)]
        N=vn(X,Q); 
        if ((X-np.repeat(cen,n,0)[:len(X)] if not cap else X-np.r_[np.repeat(cen,n,0),cen[-1:]-T[-1:]])*N).sum()<0: Q=[z[::-1] for z in Q]; N=-N
        w=near(X,wregs or regs); P.append(dict(P=X,F=Q,N=N,W=w,mat=mat,C=col(X) if callable(col) else np.tile(col,(len(X),1)),box=True)); return P[-1]
    ln=lambda a,b,k:[np.array(a)*(1-t)+np.array(b)*t for t in np.linspace(0,1,k)]; nk=H('neck'); 
    def tc(y): m=np.isin(reg[body],['spine','chest','root','neck','ul'])&(np.abs(V[body][:,1]-y)<.25)&(np.abs(V[body][:,0])<1.9); q_=V[body][m]; return np.array([0,y,(q_[:,2].max()+q_[:,2].min())/2])
    def jc(X): c=np.tile(JK,(len(X),1)); c*=(1-.5*np.exp(-((X[:,1]-(hipy-1.0))/.13)**2))[:,None]; z=(np.abs(X[:,0])<.05)&(X[:,2]>0); c[z]*=.3; b=np.abs(X[:,1]-(H('chest')[1]+.15))<.13; c[b]=[.62,.62,.52]; return c
    shy=H('ua.L')[1]; garment([tc(y) for y in np.linspace(hipy-1.05,nk[1]+.12,26)],['root','spine','chest','ul','neck'],lambda t:.24+.14*np.clip(1-t*3,0,1)-.10*np.clip(t*5-4,0,1),'jacket',jc,n=44,slab=.22,wr=.055,fr=3.6,sd=seed,sm=3)
    for s in 'LR':
        a,b,c=H(f'ua.{s}'),H(f'la.{s}'),H(f'hand.{s}'); e=1 if s=='L' else -1; st=a-(b-a)*.10; garment(ln(st,b,9)[:-1]+ln(b,c+(c-b)*.02,9),[f'ua','la','clav'],lambda t:.20-.07*t+.05*np.exp(-((t-.97)/.05)**2),'jacket',lambda X:np.tile(JK,(len(X),1))*np.where(np.linalg.norm(X-c,axis=1)<.25,.5,1.)[:,None],n=20,wr=.06,fr=6.,sd=seed+e*2,minr=.34,mx=.62,sm=4,tp=(.02,.45,.78,.93))
        a,b,c=H(f'ul.{s}'),H(f'll.{s}'),H(f'ft.{s}'); g0=np.array([a[0]*.98,hipy-.35,a[2]]); garment(ln(g0,b,12)[:-1]+ln(b,b+(c-b)*.80,10),['ul','ll'],lambda t:.13+.07*t,'pants',TR,n=22,wr=.055,fr=4.6,sd=seed+e,wregs=['ul','ll'])
        garment(ln(b+(c-b)*.52,c+(c-b)*.03,8),['ll','ft'],lambda t:.20-.02*t,'boot',np.array([.05,.045,.042]),n=22,wr=.012,fr=9,sd=1)
        ft=V[body][(dom[body]==f'ft.{s}')]; lo,hi=ft.min(0),ft.max(0); cc=(lo+hi)/2; n_=22; X=[];Q=[]
        for i,(z,wd,ht) in enumerate(((0,.05,.1),(.03,.62,.62),(.12,.84,1.18),(.30,.92,1.30),(.45,.90,.98),(.60,1.0,.74),(.78,1.02,.62),(.92,.82,.52),(.98,.5,.38),(1.,.05,.1))):
            for k in range(n_): an=k/n_*2*np.pi; X.append([cc[0]+np.sign(np.cos(an))*abs(np.cos(an))**.75*wd*(hi[0]-lo[0])*.58,y0-.10+max(0,.5*ht+.5*ht*np.sign(np.sin(an))*abs(np.sin(an))**.8)*1.0,lo[2]-.22+z*(hi[2]-lo[2]+.46)])
        X=np.array(X); Q=[[i*n_+k,i*n_+(k+1)%n_,(i+1)*n_+(k+1)%n_,(i+1)*n_+k] for i in range(9) for k in range(n_)]; N=vn(X,Q); 
        if ((X-X.mean(0))*N).sum()<0: Q=[z[::-1] for z in Q]; N=-N
        w=np.zeros((len(X),len(BN))); w[:,BN.index(f'ft.{s}')]=1; P.append(dict(P=X,F=Q,N=N,W=w,mat='boot',C=np.where(X[:,1:2]<y0+.06,[.02,.02,.02],[.055,.048,.044]),box=True))
    sub(lambda f:R(f)=='hand','glove',np.array([.07,.065,.06]),.05,2)
    # 두건
    hd=V[body][reg[body]=='head']; lo,hi=hd.min(0),hd.max(0); hc=np.array([0,(hi[1]+ey-.9)/2,(lo[2]+hi[2])/2-.16]); sz=np.array([hi[0]*1.22,hi[1]-hc[1]+.20,(hi[2]-lo[2])/2+.16]); nu,nv=22,36; X=[];Q=[]
    for i in range(nu+1):
        for k in range(nv): u=-1.25+i/nu*(1.5707+1.25); v=k/nv*2*np.pi; X.append(hc+sz*np.array([np.cos(u)**.9*np.sin(v),np.sin(u),np.cos(u)**.9*np.cos(v)]))
    X=np.array(X); fr=np.array([0,ey-.18]); r_=np.sqrt((X[:,0]/.66)**2+((X[:,1]-fr[1])/.92)**2); f_=X[:,2]>hc[2]+.2; inn=f_&(r_<1); rim=f_&(r_>=1)&(r_<1.35); X[rim,2]+=.13*(1.35-r_[rim])/.35
    Q=[[i*nv+k,i*nv+(k+1)%nv,(i+1)*nv+(k+1)%nv,(i+1)*nv+k] for i in range(nu) for k in range(nv)]; Q=[z for z in Q if not inn[z].all()]; q2=f_&(r_<1)
    X[q2,:2]=fr+(X[q2,:2]-fr)/np.maximum(r_[q2],.3)[:,None]*1.; low=X[:,1]<ey-1.25; N=vn(X,Q); 
    if ((X-hc)*N).sum()<0: Q=[z[::-1] for z in Q]; N=-N
    w=near(X,['head','neck','chest']); w[X[:,1]>ey-.9]=0; w[X[:,1]>ey-.9,4]=1; P.append(dict(P=X,F=Q,N=N,W=w,mat='jacket',C=np.tile(JK*.80,(len(X),1))*np.where(rim|q2,.7,1.)[:,None],box=True)); garment([np.array([0,y,H('neck')[2]+.05+(y-nk[1])*.12]) for y in np.linspace(nk[1]-.15,ey-.75,7)],['neck','chest'],lambda t:.30+.18*t,'jacket',JK*.7,n=24,wr=.03,fr=8,wregs=['neck','head','chest'])
    # 마스크
    p=sub(lambda f:R(f)=='head' and V[f,2].mean()>.62 and ey-1.02<Y(f)<ey-.22 and abs(V[f,0].mean())<.62,'mask',np.array([.62,.63,.60]),lambda X,N:.055+.12*np.exp(-(X[:,0]/.33)**2-((X[:,1]-ey+.62)/.30)**2),9)
    for s,e in(('l',eL),('r',eR)):
        gk=[k for k in G if k==f'helper-{s}-eye'][0]; q_=[[a for a,_ in f] for f in G[gk]]; ids=np.unique(sum(q_,[])); mp={a:i for i,a in enumerate(ids)}; q_=[[mp[a] for a in f] for f in q_]; X=V[ids]; c=X.mean(0); d=nrm(X-c); a=np.hypot(d[:,0],d[:,1])/np.maximum(d[:,2],.01); C=np.where((d[:,2]>0)[:,None]&(a<.55)[:,None],[.05,.03,.02],[.66,.62,.58]); w=np.zeros((len(X),len(BN))); w[:,4]=1; P.append(dict(P=X,F=q_,N=vn(X,q_),W=w,mat='eye',C=C,box=True))
    # 등가방, 머리등
    def blob(c,s,bone,col,mat,n=14,pw=4.):
        u=np.linspace(-np.pi/2,np.pi/2,n//2+1); v=np.linspace(-np.pi,np.pi,n+1); f=lambda a:np.sign(a)*np.abs(a)**(2/pw); X=np.array([[f(np.cos(a))*f(np.cos(b)),f(np.sin(a)),f(np.cos(a))*f(np.sin(b))] for a in u for b in v])*s+c; Q=[[i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1] for i in range(n//2) for j in range(n)]; N=vn(X,Q); 
        if ((X-c)*N).sum()<0: Q=[z[::-1] for z in Q]; N=-N
        w=np.zeros((len(X),len(BN))); w[:,BN.index(bone)]=1; P.append(dict(P=X,F=Q,N=N,W=w,mat=mat,C=np.tile(col,(len(X),1)),box=True))
    cz=V[(reg=='chest')&(np.abs(V[:,0])<.5)][:,2].min(); chy=H('chest')[1]; blob(np.array([0,chy+.55,cz-.78]),np.array([1.30,1.75,.58]),'chest',np.array([.10,.11,.085]),'pants',20,3.4); blob(np.array([0,chy+.05,cz-1.28]),np.array([.85,.70,.25]),'chest',np.array([.085,.095,.075]),'pants',16,3.4); [blob(np.array([s*.78,chy+1.15,cz+1.35]),np.array([.16,1.35,1.35]),'chest',np.array([.07,.075,.06]),'pants',14,2.4) if 0 else None for s in(-1,1)]; fz=V[(reg=='head')&(np.abs(V[:,1]-ey-.55)<.1)][:,2].max(); blob(np.array([0,ey+.78,fz+.30]),np.array([.25,.19,.14]),'head',np.array([.04,.04,.045]),'boot',14,3.); blob(np.array([0,ey+.78,fz+.45]),np.array([.15,.15,.03]),'head',np.array([.95,.90,.75]),'lamp',14,2.)
    return P,{k:H(k) for k in BN},y0
bin_=bytearray(); views=[];accs=[];meshes=[];nodes=[];mats=[];skins=[];roots=[]
def acc(a,ct,ty,tgt=34962,norm=False,mm=False):
    while len(bin_)%4: bin_.append(0)
    b=a.tobytes(); v=dict(buffer=0,byteOffset=len(bin_),byteLength=len(b)); tgt and v.update(target=tgt); bin_.extend(b); views.append(v); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty); norm and d.update(normalized=True)
    if mm: d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
    accs.append(d); return len(accs)-1
for sx,sd in(('male',1),('female',2)):
    P,J,y0=make(sx,sd); tag=sx[0]; pos=np.array([J[k] for k in BN])*.1-[0,y0*.1-.012,0]; b0=len(nodes)
    for i,k in enumerate(BN): p=PA[k]; nodes.append(dict(name=f'{k}_{tag}',translation=[float(x) for x in pos[i]-(pos[BN.index(p)] if p else 0)])); 
    for i,k in enumerate(BN): c=[b0+j for j,q in enumerate(BN) if PA[q]==k]; c and nodes[b0+i].update(children=c)
    IB=np.tile(np.eye(4,dtype=np.float32),(len(BN),1,1)); IB[:,3,:3]=-pos; skins.append(dict(joints=[b0+i for i in range(len(BN))],inverseBindMatrices=acc(IB.reshape(-1,16),5126,'MAT4',None))); roots.append(b0)
    for m in dict.fromkeys(p['mat'] for p in P):
        X=[];N=[];C=[];O=[];w4=[];I=[];U=[]; off=0
        for p in P:
            if p['mat']!=m: continue
            o=np.argsort(-p['W'],1)[:,:4]; w=np.take_along_axis(p['W'],o,1); w/=w.sum(1,keepdims=True); wi=np.round(w*65535).astype(int); wi[:,0]+=65535-wi.sum(1); x=p['P']*.1-[0,y0*.1-.012,0]; a=np.arctan2(x[:,0],x[:,2]); X.append(x);N.append(p['N']);C.append(p['C']);O.append(o);w4.append(wi);U.append(np.c_[x[:,0]*4+x[:,2]*4,x[:,1]*4]); 
            for f in p['F']: [I.extend([f[0]+off,f[j]+off,f[j+1]+off]) for j in range(1,len(f)-1)]
            off+=len(x)
        c=np.concatenate; k=len(meshes); assert np.isfinite(c(X)).all() and np.isfinite(c(N)).all()
        at=dict(POSITION=acc(c(X).astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(c(N).astype(np.float32),5126,'VEC3'),TEXCOORD_0=acc(c(U).astype(np.float32),5126,'VEC2'),COLOR_0=acc(np.c_[np.clip(c(C)*255,0,255).round(),np.full(off,255)].astype(np.uint8),5121,'VEC4',norm=True),JOINTS_0=acc(c(O).astype(np.uint16),5123,'VEC4'),WEIGHTS_0=acc(c(w4).astype(np.uint16),5123,'VEC4',norm=True)); meshes.append(dict(name=f'{m}__{tag}',primitives=[dict(attributes=at,indices=acc(np.array(I,np.uint32),5125,'SCALAR',34963),material=k)])); mats.append(dict(name=f'{m}__{tag}',doubleSided=True)); nodes.append(dict(name=f'{m}__{tag}',mesh=k,skin=len(skins)-1)); roots.append(len(nodes)-1); print(m,tag,off,len(I)//3)
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=roots)],nodes=nodes,meshes=meshes,materials=mats,skins=skins,accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(bin_))]); jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*(-len(jb)%4); bin_+=b'\0'*(-len(bin_)%4); open('out/crew.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(bin_))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_))
subprocess.run(['/tmp/t3/node_modules/.bin/gltfpack','-i','out/crew.glb','-o','/home/claude/night-survey/models/bld/crew.glb','-cc','-kn','-km','-kv','-vpf','-vtf','-vn','10','-si','0.4'],check=True); print(os.path.getsize('/home/claude/night-survey/models/bld/crew.glb')/1e6)
