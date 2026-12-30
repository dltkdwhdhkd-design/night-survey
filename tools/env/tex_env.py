import sys; from nz import *
want=sys.argv[1:]; go=lambda n:not want or n in want
def drips(h,w,n,seed,lmin,lmax,y0=(0,.1),wd=(2,14)):
    r=np.random.default_rng(seed); m=np.zeros((h,w),np.float32); wob=per(h,w,6,90,seed)*5
    for _ in range(n):
        x=r.uniform(0,w); a=r.uniform(*y0)*h; L=r.uniform(lmin,lmax)*h; b=r.uniform(*wd); y=np.arange(int(a),int(min(h,a+L))); f=(1-(y-a)/L)**.7*r.uniform(.3,1); xs=x+wob[y,int(x)%w]*(y-a)/L
        for k in range(-int(b*2),int(b*2)+1): m[y,(xs+k).astype(int)%w]=np.maximum(m[y,(xs+k).astype(int)%w],f*np.exp(-(k/b)**2))
    return m
# ── 벽 : 5.8m x 2.75m. 아래는 녹색 유성페인트, 위는 얼룩진 흰 칠. 칠이 겹겹이 벗겨진다
if go('wall'):
    w,h=4096,1942; mpp=5.8/w; Y=(np.arange(h)[:,None]/h)*2.75; Y=Y*np.ones((1,w)); up=1.62   # Y: 천장에서 내려온 거리
    n1=fbm(h,w,520,1); n2=fbm(h,w,150,2); n3=fbm(h,w,34,3); n4=fbm(h,w,9,4,4); lo=ss(up-.004,up+.004,Y+per(h,w,60,8,9)*.0016)
    # 바탕 미장
    C=np.ones((h,w,3),np.float32)*[.40,.375,.33]; C*=(1+.10*n2+.07*n4)[...,None]; H=n3*.0006+n4*.00022
    ed,ci=cells(h,w,900,5,16,40); ed2,_=cells(h,w,5200,6,8,18); r=np.random.default_rng(3); cr=r.normal(size=900)[ci]
    # 예전 하늘색 칠
    old=ss(-.25,.05,n2*.8+n1*.35+cr*.35+n4*.12+.55); C=mix(C,[.36,.45,.46],old*.92*lo); C=mix(C,[.60,.56,.45],old*.9*(1-lo)); H+=old*.00035
    # 맨 위 칠
    damp=ss(.35,1.35,n1+.55*np.exp(-((Y-2.75)/.35)**2)*2+.35*np.exp(-(Y/.25)**2)*2); p=n2*.62+cr*.55+n3*.22+n1*.35-damp*1.05+.95-.35*np.exp(-((Y-up)/.10)**2); top=ss(-.03,.05,p); edge=np.exp(-((p-.08)/.13)**2)*top
    gr=np.array([.205,.290,.235]); wh=np.array([.640,.605,.505]); col=gr*lo[...,None]+wh*(1-lo[...,None]); col=col*(1+.055*n2+.035*n4+.03*n3)[...,None]; C=C*(1-top[...,None])+col*top[...,None]; H+=top*.0007+edge*.0011; C*=(1+.16*edge)[...,None]; sh=ss(-.12,0,p)*(1-top); C*=(1-.45*sh)[...,None]
    br=per(h,w,220,1.6,11); H+=br*.00005*top*(1-lo); H+=per(h,w,3,3,12)*.00009*top*lo
    ck=(1-ss(.0,1.6,ed2))*ss(.2,1.2,n2+damp)*top; C=mix(C,[.10,.09,.07],ck*.75); H-=ck*.0006
    lg=np.zeros((h,w),np.float32); r=np.random.default_rng(8)          # 큰 금
    for _ in range(7):
        x,y=r.uniform(0,w),r.uniform(0,h*.7); a=r.uniform(.6,2.4)
        for k in range(420): a+=r.normal()*.22; x2,y2=x+np.cos(a)*5,y+abs(np.sin(a))*5; [cv2.line(lg,(int(x+o),int(y)),(int(x2+o),int(y2)),1.,2 if k<250 else 1,cv2.LINE_AA) for o in(-w,0,w)]; x,y=x2,y2
    C=mix(C,[.05,.045,.035],lg*.9); H-=cv2.GaussianBlur(lg,(0,0),1.2)*.002
    d=drips(h,w,110,21,.15,.95,(0,.02),(3,26))+.8*drips(h,w,40,22,.05,.30,(.58,.60),(2,8)); C=mix(C,[.17,.125,.07],np.clip(d,0,1)*.50); C=mix(C,[.20,.155,.09],damp*.42*(1-lo)); C=mix(C,[.07,.085,.055],damp*lo*.45)
    mo=ss(.55,1.5,fbm(h,w,60,31)+damp*1.4+.6*np.exp(-((Y-2.75)/.18)**2)*2); sp=ss(.25,.9,fbm(h,w,7,32,3)); C=mix(C,[.045,.050,.038],mo*sp*.85)
    dirt=np.exp(-((2.75-Y)/.16)**2)*(.75+.25*n3); C=mix(C,[.055,.045,.032],dirt*.85); hand=np.exp(-((Y-1.78)/.22)**2)*ss(-.2,1.2,n2); C=mix(C,[.10,.085,.06],hand*.28)
    sc=np.zeros((h,w),np.float32); r=np.random.default_rng(5)
    for _ in range(170): x,y=r.uniform(0,w),r.uniform(h*.6,h*.97); a=r.normal()*.35; L=r.uniform(20,260); cv2.line(sc,(int(x),int(y)),(int(x+np.cos(a)*L),int(y+np.sin(a)*L)),float(r.uniform(.3,1)),1,cv2.LINE_AA)
    C=mix(C,[.33,.36,.31],sc*.5*lo*top); H-=sc*.0003; line=np.exp(-((Y-up)/.011)**2); C=mix(C,[.10,.13,.11],line*top*.8)
    R=.90-.42*lo*top+.10*n4*.5-.18*damp*lo+.2*dirt; save('wall',C,H,R,mpp,1.,86)
# ── 마룻바닥 : 판자 8종, 한 칸 0.105m x 2m
if go('floor'):
    w,h=2048,4096; mpp=.84/w; bw=w//8; C=np.zeros((h,w,3),np.float32); H=np.zeros((h,w),np.float32); R=np.zeros((h,w),np.float32); y=np.arange(h)[:,None]/h
    for b in range(8):
        r=np.random.default_rng(40+b); x=(np.arange(bw)/bw-.5)[None]; wv=per(h,bw,90,900,50+b)*.10+per(h,bw,60,260,60+b)*.05; X=(x+r.uniform(-.4,.4))*r.uniform(.6,1.5)+wv; kn=np.zeros((h,bw),np.float32)
        for _ in range(r.integers(1,4)):
            kx,ky=r.uniform(-.4,.4),r.uniform(0,1); dy=(y-ky)*h/bw; dx=x-kx; q=np.sqrt((dx*1.)**2+(dy*.42)**2); X=X+.22*np.exp(-(q/.22)**2)*np.sign(dx+1e-3); kn=np.maximum(kn,np.exp(-(q/.075)**4))
        ring=.5+.5*np.sin(X*r.uniform(38,62)+per(h,bw,30,500,70+b)*.7); ring=ring**1.7; fib=per(h,bw,1.0,120,80+b); fib2=per(h,bw,2.4,300,90+b); por=ss(1.1,2.1,per(h,bw,.8,34,100+b))
        base=np.array([.245,.150,.082])*r.uniform(.72,1.22)*np.array([1,r.uniform(.94,1.05),r.uniform(.88,1.1)]); c=base*(1-.34*ring+.09*fib+.08*fib2)[...,None]; c=mix(c,[.040,.022,.012],por*.6); c=mix(c,[.065,.032,.016],kn*.85); hh=-ring*.00018+fib*.00006-por*.00018
        ed=np.minimum(x+.5,.5-x)*np.ones((h,1)); wear=ss(-.3,1.3,per(h,bw,150,900,110+b)+.5*per(h,bw,40,200,120+b)); c=mix(c,np.array([.40,.32,.235])*(1-.20*ring)[...,None]*r.uniform(.8,1.05) if 0 else [.36,.285,.205],wear*.42*(1-ring*.6)); rr=.40+.30*wear+.10*fib*.3
        sp=np.zeros((h,bw),np.float32)
        for _ in range(26): sx,sy=r.uniform(0,bw),r.uniform(0,h); cv2.line(sp,(int(sx),int(sy)),(int(sx+r.normal()*9),int(sy+r.uniform(40,500))),float(r.uniform(.4,1)),int(r.integers(1,3)),cv2.LINE_AA)
        c=mix(c,[.045,.026,.015],sp*.65); hh-=sp*.0007
        for _ in range(50): sx,sy=r.uniform(0,bw),r.uniform(0,h); a=r.uniform(0,6.3); L=r.uniform(10,90); cv2.line(hh_:=np.zeros((h,bw),np.float32) if _==0 else hh_,(int(sx),int(sy)),(int(sx+np.cos(a)*L),int(sy+np.sin(a)*L)),1.,1,cv2.LINE_AA)
        c=mix(c,[.42,.34,.25],hh_*.30); hh-=hh_*.00015
        e=ss(.055,.0,ed); c=mix(c,[.030,.020,.012],e*.80); hh-=ss(.03,0,ed)*.0022; dust=ss(.12,0,ed+.03*per(h,bw,20,60,130+b)); c=mix(c,[.17,.145,.11],dust*.30); rr+=dust*.3
        C[:,b*bw:(b+1)*bw]=c;H[:,b*bw:(b+1)*bw]=hh;R[:,b*bw:(b+1)*bw]=rr
    g=ss(.4,1.7,fbm(h,w,260,140)); C*=(1-.42*g)[...,None]; R-=.10*g; save('floor',C,H,R,mpp,1.,86)
# ── 칠한 나무(문틀, 창틀, 신발장) : 짙은 갈색 니스가 갈라져 벗겨진다. 결은 세로
if go('trim'):
    n=2048; mpp=1./n; ring=.5+.5*np.sin((np.arange(n)[None]/n*2*np.pi*22)+per(n,n,120,1200,201)*3.2+per(n,n,30,400,202)*.8); fib=per(n,n,1.1,130,203); fb=per(n,n,3,420,204); C=np.array([.42,.315,.205])*(1-.22*ring+.08*fib+.06*fb)[...,None]; H=-ring*.00012+fib*.00006; gray=ss(-.4,1.2,fbm(n,n,240,205)); C=mix(C,np.array([.30,.27,.225]),gray*.5)
    ed,ci=cells(n,n,2600,206,6,30); r=np.random.default_rng(9); cr=r.normal(size=2600)[ci]; m=fbm(n,n,170,207)*.8+fbm(n,n,40,208,5,.65,(.6,2.2))*.45+cr*.32+.92; top=ss(-.03,.05,m); edge=np.exp(-((m-.07)/.12)**2)*top; v=np.array([.115,.062,.036])*(1+.10*fb+.10*fbm(n,n,90,209)-.10*ring)[...,None]; C=C*(1-top[...,None])+v*top[...,None]; H+=top*.00030+edge*.0005; C*=(1+.35*edge)[...,None]
    al=(1-ss(0,1.3,ed))*top*ss(-.6,.8,fbm(n,n,200,210)); C=mix(C,[.03,.018,.010],al*.7); H-=al*.0004; du=ss(.2,1.8,fbm(n,n,130,211)); C=mix(C,[.21,.185,.145],du*.28); save('trim',C,H,.74-.34*top+.25*du,mpp,1.,86)
# ── 천장 텍스 16장 (각 0.3 x 0.6m)
if go('ceil'):
    w,h=2048,2048; mpp=1.2/w; C=np.ones((h,w,3),np.float32)*[.585,.555,.47]; H=np.zeros((h,w),np.float32); r=np.random.default_rng(7); y,x=np.mgrid[0:h,0:w]; n3=fbm(h,w,40,301); n4=fbm(h,w,6,302,3); C*=(1+.05*n3+.04*n4)[...,None]; H+=n4*.00012
    ho=np.zeros((h*2,w*2),np.float32)                       # 벌레 먹은 듯한 흡음 구멍
    for _ in range(26000): a=r.uniform(-.5,.5)+(np.pi/2 if r.random()<.25 else 0); X,Y_=r.uniform(0,w*2,2); L=r.exponential(9)+2; cv2.line(ho,(int(X),int(Y_)),(int(X+np.cos(a)*L),int(Y_+np.sin(a)*L)),1.,int(r.integers(2,6)),cv2.LINE_AA)
    ho=cv2.resize(ho,(w,h),interpolation=cv2.INTER_AREA); C=mix(C,[.12,.105,.075],ho*.82); H-=ho*.0022
    for i in range(4):
        for j in range(4):
            x0,y0=i*w//4,j*h//4; s=np.s_[y0:y0+h//4,x0:x0+w//4]; hh,ww=h//4,w//4; yy,xx=np.mgrid[0:hh,0:ww]; e=np.minimum.reduce([xx,yy,ww-1-xx,hh-1-yy])*mpp; C[s]*=r.uniform(.86,1.06); C[s]=mix(C[s],[.08,.065,.045],ss(.006,.0,e)*.85); H[s]-=ss(.005,0,e)*.003
            k=(i+j*4); 
            if k%16 in(1,4,6,9,11,14):
                cx,cy=r.uniform(-.1,1.1)*ww,r.uniform(-.1,1.1)*hh; q=np.hypot((xx-cx),(yy-cy))*mpp+per(hh,ww,60,60,310+k)*.018; R0=r.uniform(.12,.34)
                for q0 in(1,.80,.58): C[s]=mix(C[s],[.30,.20,.09],np.exp(-((q-R0*q0)/.007)**2)*.75)
                C[s]=mix(C[s],[.34,.245,.12],ss(R0,R0*.7,q)*.50); C[s]=mix(C[s],[.06,.06,.04],ss(R0*.7,R0*.1,q)*ss(.1,.9,per(hh,ww,14,14,330+k))*.75)
    save('ceil',C,H,np.full((h,w),.95,np.float32),mpp,1.,84)
# ── 녹슨 쇠
if go('metal'):
    n=1024; mpp=.5/n; a=fbm(n,n,130,401); b=fbm(n,n,20,402); c=per(n,n,1.5,1.5,403); C=np.ones((n,n,3),np.float32)*[.50,.49,.45]*(1+.05*b+.03*c)[...,None]; m=a*.8+b*.5-.45; ru=ss(-.02,.10,m); ed=np.exp(-((m-.02)/.10)**2); C=mix(C,[.23,.105,.045],ru); C*=(1+ru*(.30*b+.2*c))[...,None]; C=mix(C,[.33,.17,.07],ed*.6); H=ru*(b*.0004+c*.00015)+ed*.0004; d=drips(n,n,30,404,.1,.7,(0,.9),(2,7)); C=mix(C,[.25,.13,.06],d*.5*(1-ru)); save('metal',C,H,.42+.5*ru,mpp,1.,84)
# ── 유리 : 먼지, 빗물 자국, 손자국
if go('glass'):
    n=1024; a=fbm(n,n,200,501); b=fbm(n,n,30,502); y,x=np.mgrid[0:n,0:n]/n; e=np.minimum.reduce([x,y,1-x,1-y]); A=.16+.10*a+.05*b+.62*ss(.16,.0,e+.03*a)*(.7+.3*b); d=drips(n,n,70,503,.2,.9,(0,.5),(1,6)); A+=d*.20; r=np.random.default_rng(4); sp=np.zeros((n,n),np.float32)
    for _ in range(1500): cv2.circle(sp,(int(r.uniform(0,n)),int(r.uniform(0,n))),int(r.integers(1,4)),float(r.uniform(.2,.9)),-1,cv2.LINE_AA)
    A+=sp*.18; wp=np.exp(-((x-.62)/.13)**2-((y-.55)/.22)**2); A*=1-.55*ss(.4,.8,wp+.1*a); C=np.ones((n,n,3),np.float32)*[.26,.25,.215]*(1+.12*b)[...,None]; save('glass',C,a*0,.25+.6*np.clip(A,0,1),1/n,1.,84,A)
