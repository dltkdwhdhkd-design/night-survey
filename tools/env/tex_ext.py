# 외벽·마당 질감. 색(_c) + 노멀(_n), 모두 이어지는 타일
import sys; from nz import *
want=sys.argv[1:]; go=lambda n:not want or n in want
def scr(n,k,seed,lmin,lmax,wd=1,spread=.3,a0=0.):
    r=np.random.default_rng(seed); m=np.zeros((n,n),np.float32)
    for _ in range(k):
        x,y=r.random(2)*n; a=a0+r.normal()*spread; L=r.uniform(lmin,lmax); q=np.zeros_like(m) if 0 else m
        for ox in(-n,0,n):
            for oy in(-n,0,n):
                if -L<x+ox<n+L and -L<y+oy<n+L: cv2.line(m,(int(x+ox),int(y+oy)),(int(x+ox+np.cos(a)*L),int(y+oy+np.sin(a)*L)),float(r.uniform(.2,1)),wd,cv2.LINE_AA)
    return m
def walk(n,k,seed,steps,st=6,turn=.25,br=.012,w0=2):      # 금 : 가지를 치며 가늘어진다
    r=np.random.default_rng(seed); m=np.zeros((n,n),np.float32)
    def go_(x,y,a,s,w,d):
        for i in range(s):
            a+=r.normal()*turn; x2,y2=x+np.cos(a)*st,y+np.sin(a)*st
            for ox in(-n,0,n):
                for oy in(-n,0,n):
                    if -9<x+ox<n+9 and -9<y+oy<n+9: cv2.line(m,(int((x+ox)*8),int((y+oy)*8)),(int((x2+ox)*8),int((y2+oy)*8)),1.,max(1,int(round(w*(1-i/s*.6)))),cv2.LINE_AA,3)
            x,y=x2%n,y2%n
            if d<3 and r.random()<br: go_(x,y,a+r.choice([-1,1])*r.uniform(.5,1.3),int(s*r.uniform(.2,.5)),w*.6,d+1)
    for _ in range(k): go_(*(r.random(2)*n),r.uniform(0,6.3),int(r.uniform(.5,1)*steps),w0,0)
    return m
N=2048
if go('paint'):     # 외벽 칠 (2m) : 뿜칠 미장 위에 여러 번 덧칠. 밝기 위주, 색은 재질에서 곱한다
    mpp=2./N; lum=[fbm(N,N,s,q,5) for s,q in((420,1),(120,2),(30,3))]; gr=fbm(N,N,7,4,3,.7); gr2=per(N,N,2.2,2.2,5); H=ss(-.6,1.4,gr)*.0011+gr2*.00016+lum[2]*.0005          # 돌기 진 뿜칠
    tr=per(N,N,300,26,6)*.5+per(N,N,120,9,7)*.3; H+=tr*.00035; C=np.ones((N,N,3),np.float32)*[.70,.665,.575]; C*=(1+.055*lum[0]+.05*lum[1]+.045*lum[2]+.03*tr)[...,None]; dep=ss(.2,-1.2,gr); C=mix(C,[.30,.265,.20],dep*.38); C*=(1+.05*gr2)[...,None]
    pin=ss(2.4,3.0,per(N,N,2.6,2.6,8)); C=mix(C,[.09,.08,.06],pin*.8); H-=pin*.0012
    ck=walk(N,5,9,240,6,.30,.02,2.0); fine=walk(N,16,10,120,5,.42,.03,1.); C=mix(C,[.10,.08,.055],np.clip(ck*.85+fine*.5,0,1)); H-=cv2.GaussianBlur(ck,(0,0),1.1)*.0016+fine*.0004
    ed,ci=cells(N,N,1500,11,14,44); al=(1-ss(0,1.5,ed))*ss(.35,1.3,lum[1]+.4*lum[0]); C=mix(C,[.16,.135,.10],al*.7); H-=al*.0006      # 거북등
    chalk=ss(.5,1.8,fbm(N,N,64,12)); C=mix(C,[.80,.78,.72],chalk*.25); R=.80+.10*lum[1]*.4+.10*chalk; save('epaint',C,H,R,mpp,1.25,88)
if go('concrete'):  # 속 미장·콘크리트 (2m)
    mpp=2./N; a,b,c=fbm(N,N,380,21,6),fbm(N,N,90,22,5),fbm(N,N,20,23,4); g1=per(N,N,2.4,2.4,24); g2=per(N,N,1.1,1.1,25); C=np.ones((N,N,3),np.float32)*[.335,.315,.275]; C*=(1+.11*a+.10*b+.07*c+.07*g1+.05*g2)[...,None]; H=b*.0008+c*.0007+g1*.00030+g2*.00016
    sand=ss(1.3,2.2,g1); C=mix(C,[.50,.47,.41],sand*.55); dk=ss(1.4,2.3,per(N,N,2.,2.,26)); C=mix(C,[.12,.11,.10],dk*.55)
    r=np.random.default_rng(27); ag=np.zeros((N,N),np.float32); tn=np.zeros((N,N),np.float32)       # 드러난 자갈
    dens=ss(.1,1.2,fbm(N,N,200,28))
    for _ in range(2600):
        x,y=r.random(2)*N; 
        if r.random()>dens[int(y),int(x)]: continue
        s=r.uniform(3,13)*(1 if r.random()<.93 else 1.8); ax=(int(s),int(s*r.uniform(.6,1))); t=r.uniform(.3,1)
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if -40<x+ox<N+40 and -40<y+oy<N+40: ang=r.uniform(0,180) if 0 else (x*7)%180; cv2.ellipse(ag,((x+ox),(y+oy)),(ax[0]*2,ax[1]*2),ang,1.,-1) if 0 else cv2.ellipse(ag,(int(x+ox),int(y+oy)),ax,ang,0,360,1.,-1,cv2.LINE_AA); cv2.ellipse(tn,(int(x+ox),int(y+oy)),ax,ang,0,360,float(t),-1,cv2.LINE_AA)
    rim=cv2.GaussianBlur(ag,(0,0),2.2); C=C*(1-ag[...,None]*.92)+(np.array([.40,.375,.33])*(.45+.85*tn)[...,None]*(1+.10*c+.08*g2)[...,None])*ag[...,None]*.92; C*=(1-.55*np.clip(rim-ag,0,1))[...,None]; H+=rim*.0016-np.clip(rim-ag,0,1)*.0012
    pit=ss(1.9,2.7,per(N,N,6,6,29)); C=mix(C,[.06,.055,.05],pit*.8); H-=pit*.0030; tw=scr(N,700,30,60,420,1,.25,.15); H+=tw*.0002; C*=(1+.05*tw)[...,None]; ck=walk(N,7,31,200,6,.33,.025,2.); C=mix(C,[.05,.045,.04],ck*.9); H-=cv2.GaussianBlur(ck,(0,0),1.2)*.003
    save('econc',C,H,.93-.08*ag,mpp,1.2,88)
if go('brick'):     # 붉은 벽돌 (2m x 2m : 가로 10장, 세로 30단), 시멘트 줄눈
    mpp=2./N; nx,ny=10,30; bw,bh=N/nx,N/ny; y,x=np.mgrid[0:N,0:N].astype(np.float32); wx,wy=per(N,N,26,26,41)*.9+per(N,N,7,7,42)*.7,per(N,N,26,26,43)*.9+per(N,N,7,7,44)*.7; yy=y+wy; row=np.floor(yy/bh).astype(int); xx=x+wx+(row%2)*bw/2; col=np.floor(xx/bw).astype(int); fx,fy=xx-col*bw,yy-row*bh; idx=(row%ny)*nx+col%nx
    r=np.random.default_rng(45); q=r.normal(size=(nx*ny,6)); jt=5.4+q[:,4][idx]*.7; e=np.minimum(np.minimum(fx,bw-fx)-jt,np.minimum(fy,bh-fy)-jt); crn=np.hypot(np.maximum(16-np.minimum(fx-jt,bw-fx-jt),0),np.maximum(16-np.minimum(fy-jt,bh-fy-jt),0)); e=np.where(crn>0,np.minimum(e,16-crn),e); n1,n2,n3=fbm(N,N,60,46,5),fbm(N,N,14,47,4),per(N,N,2.,2.,48); e=e-ss(.4,2.,n2+.6*q[:,3][idx])*5
    B=ss(0,2.6,e); base=np.array([.285,.118,.078]); br=np.clip(1+.24*q[:,0][idx],.45,1.6); C=np.ones((N,N,3),np.float32)*base*br[...,None]; C[...,1]*=1+.13*q[:,1][idx]; C[...,2]*=1+.16*q[:,1][idx]; burn=(q[:,2][idx]>1.15); C=np.where(burn[...,None],C*[.42,.52,.62],C); C*=(1+.13*n1+.12*n2+.09*n3)[...,None]; H=B*.0065+q[:,5][idx]*.0008*B+n2*.0006+n3*.00018
    fire=ss(1.5,2.4,per(N,N,4,4,49)); C=mix(C,[.10,.055,.045],fire*.6); H-=fire*.0010; sp=ss(.75,1.15,fbm(N,N,44,50,5)+.55*(q[:,3][idx]>1.0)); C=mix(C,np.array([.36,.17,.115])*(1+.2*n2)[...,None],sp*.7); H-=sp*.0035
    mj=np.ones((N,N,3),np.float32)*[.33,.31,.27]*(1+.10*n1+.14*n3+.08*n2)[...,None]; C=mj*(1-B[...,None])+C*B[...,None]; H+=(1-B)*(n3*.0004+n2*.0009); sh=ss(6,0,np.abs(e))*(1-B); C*=(1-.35*sh)[...,None]
    sm=ss(.2,1.2,fbm(N,N,90,51)+.35*n2)*.75; C=mix(C,np.array([.40,.37,.32])*(1+.12*n3)[...,None],sm*B*.55); H+=sm*.0011*B          # 묻어 있는 모르타르
    ef=ss(.6,1.7,fbm(N,N,170,52)+.3*n2); C=mix(C,[.55,.52,.47],ef*.32); ck=walk(N,3,53,220,6,.35,.02,2.); C=mix(C,[.04,.03,.025],ck*.9); H-=cv2.GaussianBlur(ck,(0,0),1.2)*.004; save('ebrick',C,H,.90-.06*burn,mpp,1.,88)
if go('chip'):      # 벗겨짐 문턱 (2m) : R 큰 조각, G 잔 조각, B 얼룩 결, A 이끼 결
    ed,ci=cells(N,N,420,61,46,110); ed2,c2=cells(N,N,5200,62,9,26); r=np.random.default_rng(63); a=fbm(N,N,330,64,6,.60); b=fbm(N,N,36,65,5,.7)
    def rk(f): s=f[::7,::7].ravel().copy(); s.sort(); return np.interp(f,s,np.linspace(0,1,len(s))).astype(np.float32)
    big=rk(a*.72+r.normal(size=420)[ci]*.42+r.normal(size=5200)[c2]*.20+b*.13); sm=rk(r.normal(size=5200)[c2]*.55+b*.55+fbm(N,N,9,66,3)*.18); mot=rk(fbm(N,N,150,67,7,.72)); ms=rk(fbm(N,N,26,68,5,.8)+.6*fbm(N,N,200,69,4)); cv2.imwrite('out/echip.webp',(np.dstack([mot,sm,big,ms])*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
if go('ground'):    # 마당 흙·자갈·낙엽 (3m)
    mpp=3./N; a,b,c=fbm(N,N,420,71),fbm(N,N,110,72,5),fbm(N,N,22,73,4); g=per(N,N,1.6,1.6,74); C=np.ones((N,N,3),np.float32)*[.150,.118,.080]; C*=(1+.16*a+.13*b+.12*c+.12*g)[...,None]; H=b*.0055+c*.0026+g*.0004; r=np.random.default_rng(75); st=np.zeros((N,N),np.float32); tn=np.zeros((N,N,3),np.float32)
    dens=ss(-.4,1.4,b+.4*a)
    for k in range(15000):
        x,y=r.random(2)*N
        if r.random()>.10+dens[int(y),int(x)]*.8: continue
        s=min(24,2.0+r.exponential(2.6)); ax=(max(1,int(s)),max(1,int(s*r.uniform(.55,1)))); t=np.array([.30,.275,.235])*r.uniform(.45,1.35)*[1,r.uniform(.95,1.04),r.uniform(.88,1.1)]; ang=r.uniform(0,180); hh=s*mpp*.55
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if -40<x+ox<N+40 and -40<y+oy<N+40: cv2.ellipse(st,(int(x+ox),int(y+oy)),ax,ang,0,360,float(hh),-1,cv2.LINE_AA); cv2.ellipse(tn,(int(x+ox),int(y+oy)),ax,ang,0,360,tuple(map(float,t)),-1,cv2.LINE_AA)
    k=(st>1e-4).astype(np.float32); C=C*(1-k[...,None])+tn*(1+.12*c+.10*g)[...,None]*k[...,None]; sh=np.clip(cv2.GaussianBlur(k,(0,0),3.5)-k,0,1); C*=(1-.8*sh)[...,None]; H+=cv2.GaussianBlur(st,(0,0),1.6)
    lf=np.zeros((N,N),np.float32)                      # 납작해진 낙엽·풀 부스러기
    for _ in range(620):
        x,y=r.random(2)*N; s=r.uniform(16,34); an=r.uniform(0,6.3); t=np.linspace(0,1,9); w_=np.sin(np.pi*t**.8)*s*r.uniform(.28,.45); L=np.c_[(t-.5)*2*s,w_]; Q=np.r_[L,np.c_[L[::-1,0],-L[::-1,1]]]@np.array([[np.cos(an),np.sin(an)],[-np.sin(an),np.cos(an)]]); cc=np.array([.215,.135,.070])*r.uniform(.4,1.35)*[1,r.uniform(.8,1.1),r.uniform(.6,1.1)]
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if -50<x+ox<N+50 and -50<y+oy<N+50: z=(Q+[x+ox,y+oy]).astype(np.int32); cv2.fillPoly(C,[z],tuple(map(float,cc)),cv2.LINE_AA); cv2.fillPoly(lf,[z],float(r.uniform(.5,1)),cv2.LINE_AA); a_,b_=z[0],z[len(z)//2]; cv2.line(C,tuple(map(int,a_)),tuple(map(int,b_)),tuple(map(float,cc*.5)),1,cv2.LINE_AA)
    C*=(1-.6*np.clip(cv2.GaussianBlur((lf>.1).astype(np.float32),(0,0),4)-(lf>.1),0,1))[...,None]; H+=cv2.GaussianBlur(lf,(0,0),1.)*.0030; gs=scr(N,2600,76,10,60,1,3.); C=mix(C,[.27,.235,.135],gs*.6); H+=gs*.0008
    save('eground',C,H,.95-.05*k,mpp,1.,88); hh=(H-H.min())/(H.max()-H.min()); cv2.imwrite('out/eground_h.webp',(np.clip(cv2.resize((H-np.percentile(H,1))/(np.percentile(H,99)-np.percentile(H,1)),(1024,1024)),0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
if go('moss'):      # 이끼·잔디 (2m)
    mpp=2./N; a,b,c=fbm(N,N,300,81),fbm(N,N,60,82,5),fbm(N,N,10,83,4,.75); C=np.ones((N,N,3),np.float32)*[.085,.098,.038]; C*=(1+.18*a+.2*b+.22*c)[...,None]; C=mix(C,[.17,.145,.065],ss(.3,1.6,b+.5*a)*.7); H=c*.0022+b*.006; m=np.zeros((N,N),np.float32); r=np.random.default_rng(84)
    for _ in range(15000):
        x,y=r.random(2)*N; an=r.uniform(0,6.3); L=r.uniform(14,52); t=float(r.uniform(.25,1)); cc=(np.array([.105,.115,.045]) if r.random()<.45 else np.array([.24,.205,.105]))*r.uniform(.45,1.35); p2=(x+np.cos(an)*L,y+np.sin(an)*L)
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if -60<x+ox<N+60 and -60<y+oy<N+60: q=((int((x+ox)*8),int((y+oy)*8)),(int((p2[0]+ox)*8),int((p2[1]+oy)*8))); cv2.line(C,*q,tuple(map(float,cc)),int(r.integers(1,3)),cv2.LINE_AA,3); cv2.line(m,*q,t,2,cv2.LINE_AA,3)
    H+=cv2.GaussianBlur(m,(0,0),.8)*.0050; C*=(.45+.62*cv2.GaussianBlur(m,(0,0),1.5))[...,None]; save('emoss',C,H,np.full((N,N),.95,np.float32),mpp,1.,86)
if go('bark'):      # 나무껍질 (1m x 2m)
    w,h=1024,2048; mpp=1./w; v=per(h,w,16,190,91)+.5*per(h,w,40,420,92); cr=ss(.05,.9,np.abs(v+.25*per(h,w,7,40,93))); n=fbm(h,w,60,94,5); f=per(h,w,2,14,95); C=np.ones((h,w,3),np.float32)*[.205,.180,.150]*(.30+.78*cr+.12*n+.08*f)[...,None]; C=mix(C,[.30,.31,.25],ss(.6,1.7,fbm(h,w,110,96)+.3*f)*.6*cr); save('ebark',C,cr*.013+n*.002+f*.0007,np.full((h,w),.95,np.float32),mpp,1.,86)
if go('metal2'):    # 녹슨 철 (1m)
    n=1024; mpp=1./n; a,b,c=fbm(n,n,240,101),fbm(n,n,50,102),fbm(n,n,8,103,4); C=np.ones((n,n,3),np.float32)*[.40,.395,.365]*(1+.07*a+.06*c)[...,None]; p=b*.8+a*.5+c*.12; ru=ss(-.10,.10,p+.10); rc=np.ones((n,n,3),np.float32)*[.235,.150,.098]*(1+.26*b+.26*c)[...,None]; C=C*(1-ru[...,None])+rc*ru[...,None]; bl=ss(-.55,-.05,p)*(1-ru); C=mix(C,[.30,.215,.145],bl*.6); ed=np.exp(-((p+.10)/.07)**2); C=mix(C,[.12,.05,.025],ed*.6); save('erust',C,ru*c*.0007+ed*.0007-ru*.0004,.55+.35*ru,mpp,1.,86)
if go('plank'):     # 막아 놓은 헌 판자 (0.2m x 2m 네 장)
    w,h=1024,2048; mpp=.8/w; C=np.zeros((h,w,3),np.float32); H=np.zeros((h,w),np.float32)
    for b in range(4):
        r=np.random.default_rng(300+b); q=w//4; x=(np.arange(q)/q)[None]; X=(x+r.uniform(-1,1))*r.uniform(.7,1.4)+per(h,q,60,700,310+b)*.12; ring=(.5+.5*np.sin(X*r.uniform(30,48)+per(h,q,20,300,320+b)*.6))**1.5; f=per(h,q,1.1,110,330+b); f2=per(h,q,3,260,340+b); c=np.array([.300,.255,.195])*r.uniform(.75,1.2)*(1-.30*ring+.13*f+.10*f2)[...,None]; ck=ss(1.5,2.4,per(h,q,1.6,170,350+b)); c=mix(c,[.05,.038,.026],ck*.8); st=ss(.2,1.6,fbm(h,q,150,360+b)); c=mix(c,[.12,.10,.075],st*.55)
        for _ in range(3): ky,kx=r.uniform(.05,.95)*h,r.uniform(.2,.8)*q; yy,xx=np.mgrid[0:h,0:q]; d=np.hypot((xx-kx),(yy-ky)*.6); c=mix(c,[.075,.045,.025],np.exp(-(d/13)**4))
        for yy_ in(60,h-60): cv2.circle(c,(q//2+int(r.normal()*18),yy_),5,(.05,.03,.02),-1,cv2.LINE_AA); cv2.line(c,(q//2,yy_),(q//2+3,yy_+70),(.10,.05,.025),3,cv2.LINE_AA)
        C[:,b*q:(b+1)*q]=c; H[:,b*q:(b+1)*q]=-ring*.0004+f*.0001-ck*.0012
    save('plank',C,H,np.full((h,w),.92,np.float32),mpp,1.,86)
