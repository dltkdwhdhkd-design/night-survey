# 폐교 바깥 : 2층 본관(앞면 40.5m), 현관, 마당. 앞면은 x=0 에서 +x 를 본다. z 가 가로
from kit import *; import kit, bpy, warnings; warnings.simplefilter('error',RuntimeWarning)
name='ext'; UVS.update(erust=1.,ewall=2.); H1,H2,HR=.60,3.90,7.20; ZW=20.25; T=.20; D=9.4; W0=(1,0,0)
nz_=lambda s:np.random.default_rng(s)
def sm1(n,s,seed): a=nz_(seed).normal(size=n+8*int(s)+8); k=np.exp(-(np.arange(-3*int(s)-1,3*int(s)+2)/s)**2); b=np.convolve(a,k,'same')[4*int(s)+2:][:n]; return b/ (b.std()+1e-9)
def beam(p0,p1,up,a,b,seed=0,chip=.05,thr=.7,step=.07,m='ewall',tint=1.,band=0.,caps=True,base=.007,lossf=0.):
    """모서리가 깨진 콘크리트 보. a: up×길이 방향 폭, b: up 방향 두께"""
    p0,p1,up=np.array(p0,float),np.array(p1,float),np.array(up,float); L_=np.linalg.norm(p1-p0); t=(p1-p0)/L_; sd=np.cross(up,t); n=max(2,int(L_/(step*(2.4 if kit.LB else 1)))+1); s=np.linspace(0,L_,n); cor=[(1,1),(-1,1),(-1,-1),(1,-1)]; ch=[]
    for k in range(4): q=sm1(n,.75,seed*7+k)*.38+sm1(n,2.6,seed*7+k+20)*.55+sm1(n,12,seed*7+k+90)*.62; c=base+chip*np.clip(q-thr-.12,0,1.7)**.75*(1+.25*np.clip(sm1(n,.7,seed*7+k+70),-1.5,1.5))+.0022*np.abs(sm1(n,1,seed*7+k+50)); ch.append(np.minimum(c,min(a,b)*.42))
    pt=lambda x,y:p0+t*s[:,None]+sd*np.asarray(x)[...,None]+up*np.asarray(y)[...,None]; pid=lambda w,h:(PATCH.append((w*kit.DS,h*kit.DS)),len(PATCH)-1)[1]; v=s/L_
    def strip(cols,cl,nrm,w):
        P=np.stack(cols,1); k=P.shape[1]
        if nrm is None:
            du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; mid=(p0+t*s[:,None])[:,None]; N*=np.sign(((P-mid)*N).sum(2).mean() or 1)
        else: N=np.broadcast_to(nrm,P.shape)
        i,j=np.mgrid[0:n-1,0:k-1]; i=i.ravel();j=j.ravel(); F=np.c_[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j]; Q=P.reshape(-1,3); e=np.cross(Q[F[0,1]]-Q[F[0,0]],Q[F[0,2]]-Q[F[0,0]]); 
        if e@N.reshape(-1,3)[F[0,0]]<0: F=F[:,::-1]
        id_=pid(L_,w); C=np.stack([np.full((n,k),tint),cl,np.full((n,k),band)],2).reshape(-1,3); u2=np.stack([np.repeat(v[:,None],k,1),np.tile(np.linspace(0,1,k),(n,1))],2).reshape(-1,2); add(m,Q,N.reshape(-1,3),np.zeros((len(Q),2)),F.tolist(),C,np.full(len(Q),float(id_)),u2)
    r=nz_(seed+5); O_=np.zeros(n)
    for k in range(4):
        (x0,y0),(x1,y1)=cor[k],cor[(k+1)%4]; c0,c1=ch[k],ch[(k+1)%4]; f=lambda cc,sx,sy,ax:pt(sx*(a/2-(cc if ax=='y' else 0)),sy*(b/2-(cc if ax=='x' else 0)))
        ax='y' if y0==y1 else 'x'; nr=(up*y0 if ax=='y' else sd*x0); strip([f(c0,x0,y0,ax),f(c1,x1,y1,ax)],np.full((n,2),lossf),nr,a if ax=='y' else b)
        g=.62+.25*np.abs(sm1(n,1.3,seed+k+300))*(c0>.015); A_=pt(x0*(a/2-c0),np.full(n,y0*b/2)) if 1 else 0; B_=pt(x0*(a/2-c0*g),y0*(b/2-c0*g)); C_=pt(np.full(n,x0*a/2),y0*(b/2-c0)); l=np.clip((c0-.010)/.010,0,1); strip([A_,B_,C_],np.stack([l*.9,np.maximum(l,.30),l*.9],1),None,.05)
    if caps:
        for e,sg in((0,-1),(-1,1)): c=[ch[k][e] for k in range(4)]; P=[]; [P.extend([p0+t*s[e]+sd*(x*(a/2-(q if o==0 else 0)))+up*(y*(b/2-(q if o==1 else 0))) for o in((0,1) if x*y>0 else (1,0))]) for (x,y),q in zip(cor,c)]; P=np.array(P); id_=pid(a,b); w=P-P.mean(0); add(m,P,np.tile(t*sg,(8,1)),np.zeros((8,2)),[[0]+list(q) for q in ([(i,i+1) for i in range(1,7)] if np.cross(P[1]-P[0],P[2]-P[0])@t*sg>0 else [(i+1,i) for i in range(1,7)])],(tint,lossf,band),id_,np.c_[w@sd/a+.5,w@up/b+.5])
def wq(x,z0,z1,y0,y1,nx=1,c=(1,0,0),lm=True):    # 앞면 벽
    if z1-z0<1e-3 or y1-y0<1e-3: return
    quad('ewall',[[x,y0,z0],[x,y0,z1],[x,y1,z1],[x,y1,z0]],[nx,0,0],[[0,0]]*4,c,lm)
def hq(x0,x1,z0,z1,y,ny=1,c=(1,0,0),m='ewall',lm=True): quad(m,[[x0,y,z0],[x1,y,z0],[x1,y,z1],[x0,y,z1]],[0,ny,0],[[z0/2,x0/2],[z0/2,x1/2],[z1/2,x1/2],[z1/2,x0/2]] if m!='floor' else [[x0/.84,z0/2],[x1/.84,z0/2],[x1/.84,z1/2],[x0/.84,z1/2]],c,lm)
def eq(z,x0,x1,y0,y1,nz,c=(1,0,0),m='ewall',lm=True): quad(m,[[x0,y0,z],[x1,y0,z],[x1,y1,z],[x0,y1,z]],[0,0,nz],[[(x0)/5.8,(2.75-y0)/2.75],[(x1)/5.8,(2.75-y0)/2.75],[(x1)/5.8,(2.75-y1)/2.75],[(x0)/5.8,(2.75-y1)/2.75]],c,lm)
# ───── 창틀(지지 막대를 세로로 많이) : 앞이 +x
WD=(1.55,1.62,1.5)
def esash(x,zc,yc,w,h,m,kz,panes,st=.045,dp=.034,col=WD,rot=None):
    n0={k:len(M[k]['P']) if k in M else 0 for k in('trim','glass','board','debris')}
    for s in(-1,1): box('trim',(dp,h,st),(x,yc,zc+s*(w-st)/2),col=col,bev=.003)
    for s in(-1,1): box('trim',(dp,st*(1.4 if s<0 else 1),w-2*st),(x,yc+s*(h-st)/2,zc),col=col,bev=.003)
    iw,ih=w-2*st,h-2*st; [box('trim',(dp*.7,ih,.020),(x,yc,zc-iw/2+iw*k/kz),bev=.002,col=col) for k in range(1,kz)]; [box('trim',(dp*.7,.020,iw),(x,yc-ih/2+ih*k/m,zc),bev=.002,col=col) for k in range(1,m)]
    for a in range(kz):
        for b in range(m):
            pz=zc-iw/2+iw*(a+.5)/kz; py=yc-ih/2+ih*(b+.5)/m; pw,ph=iw/kz-.010,ih/m-.010; q=panes()
            if q==1: continue
            if q==2: shard(x,py,pz,pw,ph); continue
            if q==3: plank((.008,ph+.06,pw+.05),(x+.022,py+R.normal()*.01,pz),rx(R.normal()*.04),.001,np.ones(3)*R.uniform(.7,1.1)); continue
            o=R.random(2); t=R.normal(size=2)*.004; quad('glass',[[x,py-ph/2,pz-pw/2],[x,py-ph/2,pz+pw/2],[x,py+ph/2,pz+pw/2],[x,py+ph/2,pz-pw/2]],np.array([1,t[0],t[1]]),[[o[0],o[1]+.45],[o[0]+.45,o[1]+.45],[o[0]+.45,o[1]],[o[0],o[1]]],lm=False)
def curtain(x,z0,z1,y1,ln,col,seed):
    r=nz_(seed); nu,nv=46,12; u=np.linspace(0,1,nu); f=np.cumsum(r.uniform(.5,1.5,nu)); f=np.sin(f/f[-1]*2*np.pi*r.integers(6,10)); P=[]; hem=ln*(1-.30*np.abs(np.interp(u,np.linspace(0,1,12),r.random(12)))**2)
    for j in range(nv): v=j/(nv-1); P.append(np.c_[x-.03+f*.045*(.35+.65*v)+.02*np.sin(u*9+v*3),y1-v*hem,z0+(z1-z0)*(u+(1-v)*.0)])
    P=np.array(P); du=np.gradient(P,axis=1); dv=np.gradient(P,axis=0); N=np.cross(du,dv); N/=np.linalg.norm(N,axis=2,keepdims=True); N*=np.sign(N[...,0].mean()); F=[]
    for j in range(nv-1):
        for i in range(nu-1):
            q=[j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i]; F.append(q)
    Q=P.reshape(-1,3); e=np.cross(Q[F[0][1]]-Q[F[0][0]],Q[F[0][2]]-Q[F[0][0]]); F=F if e@N.reshape(-1,3)[F[0][0]]>0 else [f[::-1] for f in F]; add('cloth',Q,N.reshape(-1,3),np.stack([np.tile(u*(z1-z0)*5,(nv,1)),(y1-P[...,1])*5],2).reshape(-1,2),F,col)
def rnd_pane(p1,p2,p3): return lambda:int(R.choice([0,1,2,3],p=[1-p1-p2-p3,p1,p2,p3]))
bays=[(k*3.+2.25,k*3.+5.25) for k in range(6)]; bays=[(-b,-a) for a,b in bays[::-1]]+bays; vis=lambda *a:None
# ───── 앞벽 : 층마다 창 12짝 + 가운데 현관 칸
DS_=kit
for fl,yf in enumerate((H1,H2)):
    yt=(H2 if fl==0 else HR); s0,s1=yf+.90,yf+2.62
    for bi,(a,b) in enumerate(bays):
        c=(a+b)/2; z0,z1=c-1.22,c+1.22; y0=.0 if fl==0 else yf
        wq(0,a,z0,y0,yt); wq(0,z1,b,y0,yt); wq(0,z0,z1,s1,yt); 
        if fl==0: wq(0,z0,z1,.42,s0); wq(0,z0,c-.32,0,.42); wq(0,c+.32,z1,0,.42); wq(0,c-.32,c+.32,0,.16); [quad('black',[[-.16,.16,c-.32],[-.16,.16,c+.32],[-.16,.42,c+.32],[-.16,.42,c-.32]],[1,0,0],[[0,0]]*4,lm=False)]; hq(-.16,0,c-.32,c+.32,.42,-1,(.6,.6,0)); hq(-.16,0,c-.32,c+.32,.16,1,(.6,.6,0)); [eq(c+s*.32,-.16,0,.16,.42,-s,(.6,.6,0)) for s in(-1,1)]; [tube('erust',[[-.03,.15,c-.26+k*.104],[-.03,.43,c-.26+k*.104]],.0075,6) for k in range(6)]   # 환기구
        else: wq(0,z0,z1,yf,s0)
        for z,n in((z0,1),(z1,-1)): eq(z,-T,0,s0,s1,n)
        hq(-T,0,z0,z1,s1,-1); hq(-T,0,z0,z1,s0,1,(.9,.45,0)); beam((.045,s0-.035,z0-.10),(.045,s0-.035,z1+.10),(0,1,0),.19,.07,seed=bi+fl*20+1,chip=.035,thr=.75,step=.06)
        # 바깥틀 + 위 고창 + 미닫이 넉 짝
        xf=-T+.075; fw=.055; [box('trim',(.12,s1-s0,fw),(xf,(s0+s1)/2,z),col=WD,bev=.004) for z in(z0+fw/2,z1-fw/2)]; [box('trim',(.12,fw,z1-z0-2*fw),(xf,y,c),col=WD,bev=.004) for y in(s0+fw/2,s1-fw/2,s0+1.22)]; box('trim',(.12,s1-s0-2*fw,.05),(xf,(s0+s1)/2,c),col=WD,bev=.004)
        bad=R.random(); pn=rnd_pane(.10,.22,.06) if bad<.35 else rnd_pane(.03,.10,.03); 
        for q in(-1,1): esash(xf+.005,c+q*.60,(s0+1.22+s1)/2,1.13,s1-s0-1.22-fw*1.3,1,3,pn)
        for q in range(4):
            sl=0
            if R.random()<.22: sl=R.choice([-1,1])*R.uniform(.1,.42)
            zc=c-1.13+.565*(q+.5)+np.clip(sl,-.56*q,.56*(3-q))
            if R.random()<.045: continue          # 통째로 없어진 창
            esash(xf+(.028 if q%2 else -.018),zc,s0+fw/2+.61,.595,1.13,3,2,pn)
        if (bi,fl) in((1,0),(9,0)):      # 판자로 막은 창
            for k in range(6): plank((.022,.19,2.5+R.normal()*.08),(.02+.004*k,s0+.18+k*.285,c+R.normal()*.06),rx(R.normal()*.045),.003,np.ones(3)*R.uniform(.6,1.15))
            [plank((.024,1.75,.14),(.050,(s0+s1)/2,c+s*.8),rx(R.normal()*.03),.003,(.8,.8,.8)) for s in(-1,1)]
        elif R.random()<.62:
            col=np.array([[.62,.55,.42],[.42,.50,.46],[.55,.38,.30]][int(R.integers(0,3))])*.62; sd=int(R.integers(0,999)); [curtain(-.36,*(zr if s<0 else zr),s1+.05,R.uniform(1.3,1.95),col,sd+s) for s,zr in((-1,(c-1.2,c-1.2+R.uniform(.35,.9))),(1,(c+1.2-R.uniform(.35,.9),c+1.2))) if R.random()<.75]; tube('erust',[[-.36,s1+.06,c-1.3],[-.36,s1+.06,c+1.3]],.010,6)
    # 처마 : 창 위로 길게 나온 콘크리트. 끝이 떨어져 나가 철근이 보인다
    for a,b in((-ZW-.05,-2.72),(2.72,ZW+.05)): beam((.36,yf+2.86,a),(.36,yf+2.86,b),(0,1,0),.72,.13,seed=40+fl*3+int(a>0),chip=.085,thr=.55,step=.055)
    for z,L_ in ((-15.2,.5),(-8.4,.34),(6.1,.62),(13.3,.4),(17.6,.3)):
        z=z+fl*2.3; ck=lambda o:tube('erust',[[.60+o,yf+2.835,z-L_],[.63+o,yf+2.81,z-L_*.3],[.61+o,yf+2.80,z+L_*.4],[.60+o,yf+2.835,z+L_]],.0065,6); ck(0);ck(.055); card('decal',4+16*0,(.42,yf+2.7935,z),.01,.01,I3)
# 기둥, 층 띠, 난간벽
zs=sorted({round(z,2) for a,b in bays for z in(a,b)})
for k,z in enumerate(zs): 
    w=.36; zz=z+(.16 if z==-ZW else -.16 if z==ZW else 0); beam((.06,0,zz),(.06,HR,zz),(1,0,0),w,.16,seed=100+k,chip=.034,thr=1.0,step=.055,caps=False)
beam((.05,H2-.20,-ZW),(.05,H2-.20,-2.6),(0,1,0),.14,.30,seed=140,chip=.03,thr=.9); beam((.05,H2-.20,2.6),(.05,H2-.20,ZW),(0,1,0),.14,.30,seed=141,chip=.03,thr=.9)
beam((.44,HR+.08,-ZW-.3),(.44,HR+.08,ZW+.3),(0,1,0),1.05,.17,seed=150,chip=.10,thr=.5,step=.055); wq(.02,-ZW,ZW,HR+.16,HR+.80); hq(-.2,.02,-ZW,ZW,HR+.80); beam((-.06,HR+.84,-ZW-.05),(-.06,HR+.84,ZW+.05),(0,1,0),.30,.09,seed=151,chip=.05,thr=.6)
for k,(z,L_) in enumerate(((-11.6,.55),(-5.1,.4),(8.2,.7),(15.6,.45))): [tube('erust',[[.87+o,HR+.05,z-L_],[.90+o,HR+.02,z-L_*.3],[.885+o,HR+.005,z+L_*.35],[.87+o,HR+.05,z+L_]],.0065,6) for o in(0,.05,-.07)]
# ───── 현관 칸
cw=2.25; oz=1.55; ytop=3.10
wq(0,-cw,-oz,0,HR); wq(0,oz,cw,0,HR); wq(0,-oz,oz,ytop,H2+.95); wq(0,-oz,oz,6.32,HR); [eq(s*oz,-T-.05,0,H1,ytop,-s) for s in(-1,1)]; hq(-T-.05,0,-oz,oz,ytop,-1)
[wq(0,a,b,H2+.95,6.32) for a,b in((-oz,-1.35),(1.35,oz))]; [eq(s*1.35,-T,0,H2+.95,6.32,-s) for s in(-1,1)]; hq(-T,0,-1.35,1.35,H2+.95); hq(-T,0,-1.35,1.35,6.32,-1)
pn=rnd_pane(.05,.16,.0); xf=-T+.075
[box('trim',(.12,1.47,.055),(xf,5.585,z),col=WD) for z in(-1.32,0,1.32)]; [box('trim',(.12,.055,2.64),(xf,y,0),col=WD) for y in(4.88,6.29)]; [esash(xf+(.03 if q%2 else -.018),-1.29+.645*(q+.5),5.585,.67,1.36,4,2,pn) for q in range(4)]
# 가운데로 솟은 벽과 시계
wq(.10,-2.45,2.45,HR+.16,HR+1.75,1); [eq(s*2.45,-.2,.10,HR+.16,HR+1.75,s) for s in(-1,1)]; wq(-.2,-2.45,2.45,HR+.8,HR+1.75,-1); beam((-.05,HR+1.79,-2.52),(-.05,HR+1.79,2.52),(0,1,0),.42,.10,seed=160,chip=.06,thr=.6)
lathe('erust',[[.001,.045],[.40,.045],[.43,.05],[.47,.075],[.50,.06],[.505,.0]],(.10,HR+.98,0),(1,1,1),40,rz(-np.pi/2)); a=np.linspace(0,2*np.pi,41); u0,v0=cell(13); cx=.150; P=[[cx,HR+.98,0]]+[[cx,HR+.98+np.cos(t)*.425,-np.sin(t)*.425] for t in a]; U=[[u0+.125,v0+.125]]+[[u0+.125+np.sin(t)*.121,v0+.125-np.cos(t)*.121] for t in a]; add('paper',P,np.tile([1.,0,0],(len(P),1)),U,[[0,k+2,k+1] for k in range(40)],(1.1,1.08,.98))
# 문 : 네 짝 유리문, 한 짝이 조금 열려 있다
xd=-T+.04; [box('trim',(.14,ytop-H1,.08),(xd,(H1+ytop)/2,z),col=(1,.95,.85)) for z in(-oz+.04,oz-.04)]; [box('trim',(.14,.08,2*oz),(xd,y,0),col=(1,.95,.85)) for y in(ytop-.04,H1+2.02)]; [esash(xd,-oz+.08+.7375*(q+.5),(H1+2.06+ytop-.08)/2,.7375,ytop-.08-H1-2.06,1,2,pn,col=(1,.95,.85)) for q in range(4)]
def gate(zh,sgn,ang):    # zh: 경첩 z, sgn: 문이 뻗는 방향
    rt=ry(-ang*sgn); hg=np.array([xd,H1+.01,zh]); g=lambda dz,y,dx=0:hg+rt@np.array([dx,y,sgn*dz]); w,h=.725,1.96; c=(1.,.95,.85); [box('trim',(.042,h,.085),g(dz,h/2),rt,.004,c) for dz in(.0425,w-.0425)]; [box('trim',(.042,t,w-.17),g(w/2,y),rt,.004,c) for y,t in((.09,.18),(.80,.11),(h-.05,.10),(1.36,.03))]; box('trim',(.016,.62,w-.17),g(w/2,.47),rt,.003,c); box('erust',(.03,.22,.022),g(w-.045,1.02,.034),rt,.004)
    for y0,y1 in((.86,1.34),(1.38,1.86)):
        if R.random()<.35: continue
        q=[g(.085,y0),g(w-.085,y0),g(w-.085,y1),g(.085,y1)]; quad('glass',q,rt@[1,0,0],[[.1,.5],[.6,.5],[.6,.1],[.1,.1]],lm=False)
gate(-oz+.08,1,0.); gate(-.005,-1,0.); gate(.005,1,0.) ; gate(oz-.08,-1,.62)
card('paper',7,(xd+.030,H1+1.40,-.40),.36,.36,np.array([[0,1,0],[0,0,-1],[-1,0,0]],float)@ry(.05),.05,div=6,seed=3)
# 사슬과 자물쇠
def chain(pts,l=.030):
    pts=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; n=int(s[-1]/(l*.72)); 
    for i in range(n):
        q=(i+.5)/n*s[-1]; p=np.array([np.interp(q,s,pts[:,k]) for k in range(3)]); d=np.array([np.interp(min(q+.01,s[-1]),s,pts[:,k])-np.interp(max(q-.01,0),s,pts[:,k]) for k in range(3)]); d/=np.linalg.norm(d); o=np.cross(d,[0,1,.01] if i%2 else [1,.01,0]); o/=np.linalg.norm(o); a=np.linspace(0,2*np.pi,11); tube('erust',p+np.outer(np.cos(a)*l*.5,d)+np.outer(np.sin(a)*l*.30,o),.0032,5)
chain([(xd+.05,H1+1.03,-.08),(xd+.075,H1+.98,-.03),(xd+.08,H1+.955,.01),(xd+.07,H1+.99,.06),(xd+.05,H1+1.04,.09)]); chain([(xd+.055,H1+1.0,.05),(xd+.075,H1+.86,.045),(xd+.07,H1+.70,.06)]); box('erust',(.022,.055,.045),(xd+.085,H1+.90,.0),rx(.1),.005,(.9,.8,.55))
# 포치 : 단, 계단, 기둥, 지붕
hq(0,3.0,-2.75,2.75,H1,1,(.95,.30,0)); beam((3.06,H1-.09,-2.8),(3.06,H1-.09,2.8),(0,1,0),.18,.18,seed=170,chip=.09,thr=.45,step=.05,lossf=.35); wq(2.98,-2.75,2.75,0,H1-.17,1,(.9,.2,0)); [eq(s*2.75,0,3.0,0,H1,s,(.9,.2,0)) for s in(-1,1)]
for k in range(3): h=.45-.15*k; beam((3.31+.30*k-.0,h/2,-2.3),(3.31+.30*k,h/2,2.3),(0,1,0),.32,h,seed=172+k,chip=.10,thr=.40,step=.05,lossf=.34)
for s in(-1,1): beam((3.60,.36,s*2.52),(3.60,.36,s*2.52+.0001),(0,1,0),.01,.01) if 0 else None; beam((3.02,.33,s*2.50),(4.35,.33,s*2.50),(0,1,0),.36,.66,seed=180+s,chip=.07,thr=.6)
for s in(-1,1): beam((2.72,H1,s*2.22),(2.72,3.52,s*2.22),(1,0,0),.42,.42,seed=185+s,chip=.05,thr=.75,step=.04,caps=False); beam((2.72,H1+.06,s*2.22),(2.72,H1+.06,s*2.22+.001),(0,1,0),.1,.1) if 0 else None
beam((1.62,3.68,-2.95),(1.62,3.68,2.95),(0,1,0),3.24,.32,seed=190,chip=.11,thr=.45,step=.05); hq(0,3.2,-2.9,2.9,3.505,-1,(.95,.12,0),lm=True) if 0 else None
for z,L_ in((-1.8,.5),(.9,.35),(2.2,.4)): [tube('erust',[[3.16,3.56,z-L_],[3.20,3.53,z-L_*.2],[3.19,3.525,z+L_*.4],[3.16,3.56,z+L_]],.007,6)]
lathe('board',[[.001,-.10],[.05,-.10],[.085,-.075],[.10,-.03],[.075,0],[.001,0]],(1.5,3.52,0),(.9,.88,.78),18)      # 현관 등
# 돌출 글씨 : 산내국민학교 (한 글자는 떨어져 나가 자국만)
font=bpy.data.fonts.load('/home/claude/env/fonts/black-han-sans.ttf')
def letters(tx,c,size,dep,rot,col,m='erust',drop=(),tilt={}):
    x=0; n=len(tx); pitch=size*1.12
    for i,ch in enumerate(tx):
        if ch==' ' or i in drop: continue
        cu=bpy.data.curves.new('t','FONT'); cu.body=ch; cu.font=font; cu.size=size*1.15; cu.extrude=dep/2; cu.bevel_depth=size*.012; cu.bevel_resolution=0; cu.resolution_u=3; cu.align_x='CENTER'; cu.align_y='CENTER'; ob=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(ob); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); V=np.array([v.co for v in me.vertices]); q=tilt.get(i,0.); V=V@rz(q).T; P=[];N=[];F=[]
        for f in me.polygons: b=len(P); P+= [V[k] for k in f.vertices]; N+=[rz(q)@np.array(f.normal)]*len(f.vertices); F.append(list(range(b,b+len(f.vertices))))
        P=np.array(P)+[(i-(n-1)/2)*pitch,-abs(q)*size*.4,0]; add(m,P@np.array(rot).T+np.array(c),np.array(N)@np.array(rot).T,P[:,:2]*1.3+R.random(2),F,col); bpy.data.objects.remove(ob)
LR=np.array([[0,0,1],[0,1,0],[-1,0,0]],float)     # 글 x→-z, 글 앞면→+x
letters('산내국민학교',(3.275,3.685,0),.34,.04,LR,(.16,.17,.18),tilt={3:-.42})
letters('슬기롭게',(.02,6.80,0),.34,.03,LR,(.20,.22,.24),drop=(2,))
# 앞벽 금 (창 모서리에서 시작)
CR=np.array([[0,1,0],[0,0,1],[1,0,0]],float)
def crack(i,y,z,s,fz=1,fy=1,x=.004,ax='x'):     # 왼쪽 위 모서리에서 시작하는 금
    u0,v0=(i%4)/4,(i//4)/2; pts=[[x,y,z],[x,y,z+fz*s],[x,y-fy*s,z+fz*s],[x,y-fy*s,z]]; uv=[[u0,v0],[u0+.25,v0],[u0+.25,v0+.5],[u0,v0+.5]]
    if ax=='z+': pts=[[z,y,x],[z+fz*s,y,x],[z+fz*s,y-fy*s,x],[z,y-fy*s,x]]
    quad('crack',pts,[1,0,0] if ax=='x' else [0,0,np.sign(x)],uv,lm=False)
for fl,yf in enumerate((H1,H2)):
    for a,b in bays:
        c=(a+b)/2; s0,s1=yf+.90,yf+2.62
        for e,f in((-1,-1),(1,1)):
            if R.random()<.55: crack(int(R.choice([0,1,2,3,6])),s0-.07,c+e*1.24,R.uniform(.55,1.),f if R.random()<.35 else -f)
        if R.random()<.5: crack(int(R.choice([0,2,4,6])),s1,c+R.choice([-1,1])*1.22,R.uniform(.25,.42),R.choice([-1,1]),-1)
for y,z,i,s,f in((3.4,-1.6,7,1.3,1),(6.2,1.5,6,1.4,-1),(HR+1.6,1.9,1,1.2,-1),(3.2,1.7,3,1.5,1)): crack(i,y,z,s,f,x=.004 if y<7.2 else .104)
# ───── 옆벽
for s in(-1,1):
    z=s*ZW; kit.DS=.8; eq(z,-D,0,0,HR+.8,s); 
    for y in(H2-.2,HR-.1): beam((-D,y,z+s*.02),(.05,y,z+s*.02),(0,1,0),.14,.26,seed=200+int(y)+s,chip=.035,thr=.8)
    [crack(int(R.integers(0,8)),R.uniform(2,7),-R.uniform(1.5,8.5),R.uniform(.8,1.8),R.choice([-1,1]),1,z+s*.004,'z+') for _ in range(9)]
kit.DS=.35; hq(-D,-.2,-ZW,ZW,HR+.18); wq(-D,-ZW,ZW,0,HR+.8,-1)
# ───── 안쪽 (창으로 들여다보인다)
kit.DS=.25; IC=(.50,.50,.47); 
for fl,yf in enumerate((H1,H2)):
    y1=yf+3.0; za=[-20.25,-11.25,-2.25,2.25,11.25,20.25]
    for k in range(5):
        a,b=za[k]+.08,za[k+1]-.08; dk=.7 if k!=2 else .6; c=tuple(np.array(IC)*dk)
        hq(-7.2,-T,a,b,yf-.005,1,tuple(np.array([.55,.5,.45])*dk),'floor'); hq(-7.2,-T,a,b,y1,-1,c,'ceil'); quad('wall',[[-7.2,yf,a],[-7.2,yf,b],[-7.2,y1,b],[-7.2,y1,a]],[1,0,0],[[a/5.8,1],[b/5.8,1],[b/5.8,0],[a/5.8,0]],c); [quad('wall',[[-7.2,yf,z],[-T,yf,z],[-T,y1,z],[-7.2,y1,z]],[0,0,n],[[0,1],[1.2,1],[1.2,0],[0,0]],c) for z,n in((a,1),(b,-1))]
        for q0,q1,p0,p1 in((a,b,yf,yf+.9),(a,b,yf+2.62,y1)): quad('wall',[[-T,p0,q0],[-T,p0,q1],[-T,p1,q1],[-T,p1,q0]],[-1,0,0],[[q0/5.8,1],[q1/5.8,1],[q1/5.8,.7],[q0/5.8,.7]],c) if k!=2 else None
        if k!=2:
            [quad('black',[[-7.17,yf,a+zz],[-7.17,yf,a+zz+.95],[-7.17,yf+2.05,a+zz+.95],[-7.17,yf+2.05,a+zz]],[1,0,0],[[0,0]]*4,lm=False) for zz in(.9,7.0)]; box('trim',(.04,1.25,3.4),(-7.16,yf+1.55,(a+b)/2),bev=0,lmap=False); quad('board',[[-7.13,yf+.98,(a+b)/2-1.6],[-7.13,yf+.98,(a+b)/2+1.6],[-7.13,yf+2.12,(a+b)/2+1.6],[-7.13,yf+2.12,(a+b)/2-1.6]],[1,0,0],[[0,0],[1,0],[1,1],[0,1]],(.10,.17,.125),lm=False)
            for q in range(7): zc=R.uniform(a+.6,b-.6); xx=-R.uniform(.9,5); h=R.uniform(0,6.3); box('trim',(.42,.022,.62),(xx,yf+.70,zc),ry(h),0,lmap=False); [box('erust',(.02,.70,.02),np.array([xx,yf+.35,zc])+ry(h)@[u*.18,0,v*.28],ry(h),0,lmap=False) for u in(-1,1) for v in(-1,1)]
        else: quad('black',[[-3.5,yf,-1.2],[-3.5,yf,1.2],[-3.5,yf+2.6,1.2],[-3.5,yf+2.6,-1.2]],[1,0,0],[[0,0]]*4,lm=False) if fl==0 else None
kit.DS=1.
# ───── 홈통, 전선, 스피커, 계량기
for z,brk in((-17.9,0),(-2.62,0),(11.75,1),(ZW-.55,0)):
    x=.20 if z!=-2.62 else .22; lathe('erust',[[.10,HR-.02],[.13,HR+.0],[.13,HR-.16],[.055,HR-.30]],(x,0,z),(1,1,1),14); top=[[x,HR-.28,z],[x,5.2,z]] if brk else [[x,HR-.28,z],[x,.32,z],[x+.05,.18,z],[x+.20,.10,z]]
    tube('erust',top,.052,12); 
    if brk: tube('erust',[[x+.02,5.02,z+.03],[x+.22,3.4,z+.55],[x+.42,1.8,z+1.05]],.052,12); tube('erust',[[x,1.7,z],[x,.32,z],[x+.05,.18,z],[x+.20,.10,z]],.052,12)
    for y in np.arange(.9,7.,1.45):
        if brk and 1.8<y<5.1: continue
        lathe('erust',[[.053,-.02],[.060,-.018],[.060,.018],[.053,.02]],(x,y,z),(.8,.75,.7),12); box('erust',(x,.03,.03),(x/2,y,z),bev=.002)
wire=lambda a,b,s,n=16:[np.array(a)*(1-t)+np.array(b)*t-np.array([0,4*t*(1-t)*s,0]) for t in np.linspace(0,1,n)]
for k in range(6): tube('wire',wire((.16,3.45,2.7+k*2.92),(.16,3.45,2.7+(k+1)*2.92),.10+.10*(k==3)),.007,5)
tube('wire',wire((.9,HR+.3,19.2),(26,8.4,30),1.5,30),.010,5); tube('wire',wire((.9,HR+.42,19.2),(26,8.7,30),1.6,30),.010,5); tube('wire',[[.17,3.45,2.8],[.17,2.2,2.82],[.17,1.9,2.82]],.008,5); box('erust',(.13,.46,.32),(.08,1.72,2.82),bev=.008,col=(.9,.9,.86)); lathe('glass',[[.001,.02],[.07,.02],[.08,0]],(.147,1.80,2.82),(1,1,1),16,rz(-np.pi/2))
for s in(-1,1): lathe('erust',[[.035,-.18],[.04,-.02],[.07,.06],[.13,.17],[.21,.26],[.215,.265],[.205,.262],[.12,.16],[.05,.04],[.001,.02]],(.55,HR+.50,s*3.1),(.9,.9,.88),22,ry(s*.35)@rz(-np.pi/2+.18)); tube('erust',[[.30,HR+.16,s*3.1],[.32,HR+.50,s*3.1],[.45,HR+.50,s*3.1]],.016,6)
# ───── 마당
def ghe(x,z): return .05*np.sin(x*.31+1)*np.sin(z*.23)+.035*np.sin(x*.9+z*.7)+.02*np.sin(z*1.7-x*1.1)
fl_=lambda x,z:np.clip((x-1.9)/2.5,0,1)*np.clip(np.maximum((x-5)/3,(np.abs(z)-3)/2),0,1)      # 건물 앞은 평평하게
gh=lambda x,z:ghe(x,z)*fl_(x,z)-.012*np.clip((x-2)/4,0,1)
kit.DS=.10
xs=np.r_[-14:-.0:4j,np.linspace(0,14,57),np.linspace(14.6,42,26)]; zs_=np.r_[np.linspace(-44,-23,14),np.linspace(-22,22,133),np.linspace(23,44,14)]; X_,Z_=np.meshgrid(xs,zs_,indexing='ij'); Y_=gh(X_,Z_); n0,n1=X_.shape; P=np.stack([X_,Y_,Z_],2); e=.05; N=np.stack([-(gh(X_+e,Z_)-gh(X_-e,Z_))/2/e,np.ones_like(X_),-(gh(X_,Z_+e)-gh(X_,Z_-e))/2/e],2); N/=np.linalg.norm(N,axis=2,keepdims=True); i,j=np.mgrid[0:n0-1,0:n1-1]; i=i.ravel();j=j.ravel(); PATCH.append((56*kit.DS,88*kit.DS)); u=np.stack([(X_+14)/56,(Z_+44)/88],2).reshape(-1,2)
path=np.exp(-(Z_/2.6)**2)*np.clip((X_-4)/2,0,1); wet=np.clip(-Y_*9,0,1); add('ground',P.reshape(-1,3),N.reshape(-1,3),np.stack([X_/3,Z_/3],2).reshape(-1,2),np.c_[i*n1+j,i*n1+j+1,(i+1)*n1+j+1,(i+1)*n1+j].tolist(),np.stack([np.ones_like(X_),1-path*.85,wet],2).reshape(-1,3),np.full(X_.size,float(len(PATCH)-1)),u); kit.DS=1.
# 화단 : 벽돌을 비스듬히 박은 가장자리
for a,b in((-20.1,-3.25),(3.25,20.1)):
    z=a
    while z<b:
        z+=.078+R.normal()*.004
        if R.random()<.07: continue
        t=rx(.62+R.normal()*.10)@rz(R.normal()*.10); box('ebrickb',(.092,.19,.057),(1.86+R.normal()*.012,.055+R.normal()*.012,z),t,.004,np.ones(3)*R.uniform(.7,1.25),uv=lambda ax,sg,q,s,o=R.integers(0,300):[(o%10+.5+np.clip(q[1]/.20,-.44,.44))/10,(o//10+.5+np.clip((q[0] if ax!=0 else q[2]*1.4)/.10,-.38,.38))/30],lmap=False)
def tuft(x,z,h,w,i,seed,y=None,n=3):
    if kit.LB: n=2; h*=1.1; w*=1.25
    if kit.LB and seed%5>2: return
    q=nz_(seed); u0,v0=(i%2)/2,(1+0)/2 if i<2 else 0; y=gh(np.array(x),np.array(z)) if y is None else y; a0=q.uniform(0,3.1); cl=np.ones(3)*q.uniform(.6,1.25)
    for k in range(n):
        a=a0+k*np.pi/n+q.normal()*.15; d=np.array([np.cos(a),0,np.sin(a)]); ln=np.array([-d[2],0,d[0]])*q.normal()*.12*h; b=np.array([x,float(y)-.02,z]); P=[b-d*w/2,b+d*w/2,b+d*w/2+[0,h,0]+ln,b-d*w/2+[0,h,0]+ln]; nn=np.array([.25*np.cos(a+1.57),1,.25*np.sin(a+1.57)]); add('leaf',P,np.tile(nn/np.linalg.norm(nn),(4,1)),[[u0+.004,v0+.499],[u0+.496,v0+.499],[u0+.496,v0+.004],[u0+.004,v0+.004]],[[0,1,2,3]],[cl*.35,cl*.35,cl,cl])
k=0
for _ in range(1250):      # 벽 밑, 화단
    z=R.uniform(-20.3,20.3)
    if abs(z)<3.1: continue
    x=.10+R.random()**1.5*1.6; s=R.uniform(.25,.75)*(1.25 if R.random()<.12 else 1); tuft(x,z,s,s*.85,int(R.random()<.35),k); k+=1
for _ in range(2300):      # 마당
    x,z=R.uniform(2.1,30),R.uniform(-32,32); d=.5+.5*np.sin(x*.55+np.sin(z*.31)*2)*np.sin(z*.42+1.3)
    if abs(z)<2.6 and x<30: d*=.15
    if (x<4.6 and abs(z)<3) or R.random()>d**1.4+.05: continue
    s=R.uniform(.22,.62)*(1.6 if x>12 and R.random()<.3 else 1); tuft(x,z,s,s*.95,int(R.random()<.4),k,n=2 if x>13 else 3); k+=1
for _ in range(260): x,z=R.uniform(-3,26),R.choice([-1,1])*R.uniform(20.6,33); s=R.uniform(.4,1.2); tuft(x,z,s,s*.9,int(R.random()<.5),k,n=2); k+=1
print('풀',k)
# ───── 담쟁이 : 벽을 타고 오르는 줄기와 잎 (앞면 오른쪽 끝, 왼쪽 옆벽)
def ivy(side,z0,y0,n,seed,top=7.6,spread=2.6):
    q=nz_(seed)
    for v in range(n):
        p=np.array([z0+q.normal()*.5,y0]); a=np.pi/2+q.normal()*.35; L_=int(q.uniform(.45,1.)*(top-y0)/.13); pts=[]
        for i in range(L_):
            a+=q.normal()*.24+(np.pi/2-a)*.05; p=p+np.array([np.cos(a),np.sin(a)])*.13
            if p[1]>top or (side=='x' and not 2.42<abs(p[0])<20.15) or (side!='x' and not -9.2<p[0]<-.05): break
            inwin=side=='x' and any(abs(p[0]-(c0+c1)/2)<1.18 and yf+.95<p[1]<yf+2.6 for c0,c1 in bays for yf in(H1,H2))
            of=.035+(.13 if side=='x' and any(abs(p[0]-z)<.22 for z in zs) else 0)
            if side=='x' and any(abs(p[1]-(yf+2.86))<.12 for yf in(H1,H2)): of=.76
            if inwin: a+=.8*np.sign(q.normal()); continue
            pts.append([of,p[1],p[0]] if side=='x' else [p[0],p[1],side*(ZW+of)])
            dens=1-.45*i/L_
            for _ in range(2 if q.random()<dens else 1):
                s=q.uniform(.20,.42)*(1-.35*i/L_); w=q.normal(size=2)*.10; u0=int(q.integers(0,2))/2; th=q.uniform(-.6,.6); cl=np.ones(3)*q.uniform(.55,1.25); t1=np.array([0,np.sin(th),np.cos(th)]) if side=='x' else np.array([np.cos(th),np.sin(th),0]); nr=np.array([1.,0,0]) if side=='x' else np.array([0,0,float(side)]); t1=t1+nr*q.normal()*.35; t2=np.cross(nr,t1); t2=t2/np.linalg.norm(t2)+nr*q.uniform(-.1,.45); o=np.array([of+q.uniform(.0,.09),p[1]+w[0],p[0]+w[1]]) if side=='x' else np.array([p[0]+w[1],p[1]+w[0],side*(ZW+of+q.uniform(0,.09))]); P=np.array([o-t1*s/2-t2*s/2,o+t1*s/2-t2*s/2,o+t1*s/2+t2*s/2,o-t1*s/2+t2*s/2]); f=np.cross(P[1]-P[0],P[2]-P[0]); f/=np.linalg.norm(f); f*=np.sign(f@nr); f=f+nr*.6; f/=np.linalg.norm(f); add('leaf',P,np.tile(f,(4,1)),[[u0+.01,.49],[u0+.49,.49],[u0+.49,.01],[u0+.01,.01]],[[0,1,2,3]],cl)
        if len(pts)>4: tube('bark',np.array(pts)[::2],np.linspace(.012,.004,len(pts[::2])),5)
ivy('x',18.6,.05,26,1,8.0); ivy('x',14.2,.05,9,2,4.4); ivy('x',-19.7,.05,14,3,6.4); ivy(1,-1.6,.05,34,4,8.0); ivy(1,-5.5,.05,22,5,7.0); ivy(-1,-4.0,.05,16,6,5.5); ivy('x',2.9,.6,7,7,4.6)
# ───── 죽은 나무
def tree(c,h,seed,lean=(0,0)):
    q=nz_(seed)
    def br(p,d,r,L_,dep):
        n=max(3,int(L_/ (.26 if dep<2 else .24 if dep==2 else .34))); pts=[p];rs=[r]; 
        for i in range(n): d=d+q.normal(size=3)*(.10+.05*dep)+np.array([0,.05 if dep else .02,0]); d/=np.linalg.norm(d); pts.append(pts[-1]+d*L_/n); rs.append(r*(1-.62*(i+1)/n))
        rs=np.array(rs); 
        if dep==0: rs[0]*=1.75; rs[1]*=1.22
        tube('bark',pts,rs,[12,8,6,4,3][dep],cap=False)
        if dep>=(3 if kit.LB else 4) or r<.007: return
        for _ in range([7,6,5,3][dep]): k=int(q.uniform(.30 if dep==0 else .15,1.)*n); a=q.normal(size=3); dd=d*0+(pts[min(k+1,n)]-pts[max(k-1,0)]); dd/=np.linalg.norm(dd); s=np.cross(dd,a); s/=np.linalg.norm(s); nd=dd*q.uniform(.45,.9)+s*q.uniform(.6,1.1); nd/=np.linalg.norm(nd); br(pts[k],nd,rs[k]*q.uniform(.42,.68),L_*q.uniform(.40,.66),dep+1)
    br(np.array([c[0],float(gh(np.array(c[0]),np.array(c[1])))-.1,c[1]]),np.array([lean[0],1,lean[1]]),h*.030,h*.62,0)
tree((4.3,-15.2),10.5,11,(-.06,.05)); tree((15.5,15.5),8.5,23,(.08,-.05)); tree((-6,25.5),9.5,31)
# 국기게양대, 그네
for k,z in enumerate((5.2,6.4,7.6)): h=[7.5,8.3,7.5][k]; tube('erust',[[5.2,0,z],[5.2,h*.5,z],[5.2,h,z]],np.array([.045,.036,.022]),10,(1.2,1.2,1.2)); lathe('erust',[[.001,.07],[.05,.05],[.06,.0],[.04,-.05],[.001,-.06]],(5.2,h+.04,z),(1,.9,.5),12); tube('wire',wire((5.25,h-.05,z),(5.25,1.1,z),0,8)+[np.array([5.25,1.1,z])],.004,4)
beam((5.2,.11,4.5),(5.2,.11,8.3),(0,1,0),1.0,.22,seed=210,chip=.07,thr=.5,step=.06,lossf=.3)
gx,gz=12.5,-6.
for z in(gz-2.2,gz+2.2): [tube('erust',[[gx+s*.95,-.05,z],[gx,2.7,z]],.032,10,(.9,.9,.9)) for s in(-1,1)]
tube('erust',[[gx,2.7,gz-2.3],[gx,2.7,gz+2.3]],.034,10,(.9,.9,.9))
for z,sw in((gz-.95,.20),(gz+.95,-.06)):
    for s in(-1,1): chain([(gx,2.68,z+s*.21),(gx+np.sin(sw)*2.1,2.68-np.cos(sw)*2.1,z+s*.21)],.05)
    plank((.20,.028,.50),(gx+np.sin(sw)*2.12,2.66-np.cos(sw)*2.12,z),rz(sw),.005,(.8,.8,.8))
# 떨어진 콘크리트 조각, 유리, 종이
for k in range(150):
    near=R.random()<.75; z=R.uniform(-20,20); x=(.15+abs(R.normal())*.8) if near else R.uniform(2,12)
    if abs(z)<2.9 and x<4.9: continue
    s=R.uniform(.025,.11)*(1.7 if R.random()<.1 else 1); box('ewall',s*R.uniform(.5,1.3,3),(x,float(gh(np.array(x),np.array(z)))+s*.22,z),ry(R.uniform(0,6))@rx(R.normal()*.5)@rz(R.normal()*.5),s*.16,(1,R.choice([.0,.6,1.]),0),lmap=False)
for k in range(46): z=R.uniform(-18,18); x=.2+abs(R.normal())*.6; s=R.uniform(.1,.28); (abs(z)>2.9) and card('debris',4+int(R.integers(0,2)),(x,float(gh(np.array(x),np.array(z)))+.012,z),s,s,ry(R.uniform(0,6))@rx(R.normal()*.08))
for k in range(26): z=R.uniform(-6,6); x=R.uniform(.3,9); y=H1 if x<3 and abs(z)<2.7 else float(gh(np.array(x),np.array(z))); (3<x<4.7 and abs(z)<2.8) or card('paper',int(R.choice([14,15,8,10,1,3])),(x,y+.012,z),.21,.28,ry(R.uniform(0,6.3)),.14,np.ones(3)*R.uniform(.5,.9),5,seed=k)
for k in range(420):
    x=R.uniform(.1,14); z=R.uniform(-19,19); y=H1 if x<3 and abs(z)<2.7 else float(gh(np.array(x),np.array(z)))
    if 3<x<4.7 and abs(z)<2.8: continue
    s=R.uniform(.06,.12); card('debris',int(R.integers(0,4)),(x,y+.012,z),s,s*1.1,ry(R.uniform(0,6.3))@rx(R.normal()*.25)@rz(R.normal()*.25),.6,np.ones(3)*R.uniform(.6,1.3),2,seed=k)
# 현관 바닥 낙엽과 얼룩
[card('decal',int(R.choice([8,9,10,12,13])),(R.uniform(.4,2.6),H1+.003+k*.0002,R.uniform(-2.2,2.2)),1.2,1.2,ry(R.uniform(0,6))) for k in range(9)]
M.pop('decal') if 0 else None
finish(name)
