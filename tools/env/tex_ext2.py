# 외벽 전체 얼룩 지도, 풀·담쟁이 잎, 금 그림, 밤하늘
import sys; from nz import *; from PIL import Image,ImageDraw,ImageFont
want=sys.argv[1:]; go=lambda n:not want or n in want
if go('mask'):   # R 칠 벗겨짐, G 빗물 때, B 이끼·습기, A 벽돌 드러남. 위 절반: 앞면 41m x 10.25m, 아래: 옆면 41m 폭 중 10.25m
    W_,H_=4096,1024; ppm=100.
    def build(front,seed):
        r=np.random.default_rng(seed); Y,X=np.mgrid[0:H_,0:W_].astype(np.float32); y=8.75-(Y+.5)/ppm; x=(X+.5)/ppm-20.5; n0,n1,n2=fbm(H_,W_,520,seed+1),fbm(H_,W_,170,seed+2),fbm(H_,W_,46,seed+3,5); streak=np.zeros((H_,W_),np.float32); wob=per(H_,W_,8,120,seed+4)*2.2
        def drip(px,py,L,w,a):
            x0,y0=(px+20.5)*ppm,(8.75-py)*ppm; n=int(L*ppm); 
            for i in range(n):
                q=int(y0+i)
                if not 0<=q<H_: continue
                f=a*(1-i/n)**.8*min(1,i/4+.4); b=w*(1+.5*i/n); c=x0+wob[q,int(x0)%W_]*i/n*1.5; lo,hi=int(c-b*2),int(c+b*2)+1
                for z in range(lo,hi): z_=min(max(z,0),W_-1); streak[q,z_]=max(streak[q,z_],f*np.exp(-((z-c)/b)**2))
        loss=-.12+.20*n0+.17*n1+.06*n2; damp=ss(1.5,.2,y+.35*n1)*.9
        if front:
            for fl in(.6,3.9):
                for k in range(-7,8):
                    c=k*3.; 
                    if abs(c+1.5)>20: continue
                    for e in(c+1.5-1.2,c+1.5+1.2): [drip(e+r.normal()*.05,fl+.86,r.uniform(.5,1.5),r.uniform(2,6),r.uniform(.6,1)) for _ in range(3)]
                    [drip(c+1.5+r.uniform(-1.2,1.2),fl+.86,r.uniform(.2,1.1),r.uniform(1.5,5),r.uniform(.3,.9)) for _ in range(9)]
                    loss+=.30*np.exp(-(((x-c-1.5)/1.1)**2+((y-fl-.62)/.35)**2))*r.uniform(0,1)
                [drip(r.uniform(-20.4,20.4),fl+2.98+r.normal()*.03,r.uniform(.12,.6),r.uniform(2,8),r.uniform(.4,1)) for _ in range(260)]
            [drip(r.uniform(-20.4,20.4),7.95,r.uniform(.3,1.1),r.uniform(2,12),r.uniform(.4,1)) for _ in range(300)]
            for px in(-17.9,-2.55,11.75,20.):    # 새는 홈통 언저리
                g=np.exp(-((x-px)/.40)**2)*(y<7.4); damp=np.maximum(damp,g*(.62+.25*n1)); loss+=g*.26; [drip(px+r.normal()*.18,r.uniform(3,7.2),r.uniform(1,3.5),r.uniform(3,12),.9) for _ in range(22)]
        else: [drip(r.uniform(-20.4,20.4),7.95,r.uniform(.4,3.8),r.uniform(2,14),r.uniform(.4,1)) for _ in range(520)]
        loss+=.26*ss(1.7,.4,y+.25*n1)+.14*ss(6.6,7.9,y+.2*n1)+.10*damp
        for _ in range(16 if front else 20): cx,cy,s=r.uniform(-20,20),r.uniform(.6,7.6),r.uniform(.5,1.6); loss+=.42*np.exp(-(((x-cx)/s)**2+((y-cy)/(s*.8))**2)**1.2)
        br=np.zeros_like(loss)
        for cx,cy,s in ([(-13.4,1.05,1.15),(-6.2,4.3,.85),(4.7,1.0,1.0),(9.2,1.3,1.5),(9.9,4.45,.8),(16.6,1.1,1.0),(-19.5,2.6,1.0),(19.3,5.6,.9),(1.9,7.4,.7)] if front else [(r.uniform(-20,20),r.uniform(.7,7.4),r.uniform(.6,1.7)) for _ in range(12)]): q=(((x-cx)/s)**2+((y-cy)/(s*.72))**2); br=np.maximum(br,np.exp(-q**1.1)); loss=np.maximum(loss,1.05*np.exp(-(q/1.7)**1.3))
        damp=np.clip(damp+.35*ss(.4,1.5,n1)*ss(3,0,y),0,1); return np.dstack([np.clip(loss,0,1),np.clip(cv2.GaussianBlur(streak,(0,0),.7),0,1),damp,np.clip(br,0,1)])
    a=np.vstack([build(1,200),build(0,300)]); b=(a*255).astype(np.uint8); cv2.imwrite('out/emask.webp',np.dstack([b[...,2],b[...,1],b[...,0]]),[cv2.IMWRITE_WEBP_QUALITY,92]); cv2.imwrite('out/emaskb.webp',cv2.resize(b[...,3],(2048,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,90])
def leaf(C,A,pts,col,vein=None):
    z=(np.array(pts)*8).astype(np.int32); cv2.fillPoly(C,[z],tuple(map(float,col)),cv2.LINE_AA,3); cv2.fillPoly(A,[z],1.,cv2.LINE_AA,3)
if go('leaf'):   # 2x2 : 담쟁이 잎 덩어리 2, 마른 풀 2 (아래가 뿌리)
    n=2048; m=n//2; C=np.ones((n,n,3),np.float32)*[.13,.12,.06]; A=np.zeros((n,n),np.float32); r=np.random.default_rng(5)
    def ivy(cx,cy,s,an,col):
        t=np.linspace(-np.pi,np.pi,73); lob=1+.30*np.cos(t)*0+.38*np.maximum(np.cos(3*t),0)**1.3*(np.abs(t)<1.6)+.10*np.cos(5*t); rad=s*np.where(np.abs(t)>2.6,.34+.9*(np.pi-np.abs(t))*0.9,lob*(.62+.28*np.cos(t*.5))); p=np.c_[np.sin(t)*rad,-np.cos(t)*rad]; R=np.array([[np.cos(an),-np.sin(an)],[np.sin(an),np.cos(an)]]); q=p@R.T+[cx,cy]; leaf(C,A,q+[3,5],np.array(col)*.25); leaf(C,A,q,col)
        for a in(0,-1.25,1.25,-.62,.62): e=np.array([np.sin(a),-np.cos(a)])*s*.95*(1 if a==0 else .72)@R.T+[cx,cy]; cv2.line(C,(int(cx*8),int(cy*8)),(int(e[0]*8),int(e[1]*8)),tuple(map(float,np.array(col)*1.55)),2,cv2.LINE_AA,3)
    for q in range(2):
        for k in range(46):
            a,d=r.uniform(0,6.3),np.sqrt(r.random())*360; cx,cy=q*m+m/2+np.cos(a)*d,m/2+np.sin(a)*d*.95; base=np.array([.085,.115,.048]) if r.random()<.62 else np.array([.165,.098,.050]) if r.random()<.6 else np.array([.21,.165,.06]); ivy(cx,cy,r.uniform(62,112),r.normal()*.6+np.pi*0,base*r.uniform(.55,1.35))
    for q in range(2):
        for k in range(150 if q==0 else 90):
            x0=q*m+m/2+r.normal()*120; h=r.uniform(.35,.96)*m*(.9 if q else 1); bend=r.normal()*230; t=np.linspace(0,1,14); xs=x0+bend*t**2.2; ys=n-4-h*t*(1-.12*(bend/300)**2*t); w=r.uniform(2.5,6.5)*(1-t)**.7+.6; xs=np.clip(xs,q*m+8,(q+1)*m-8); col=(np.array([.235,.195,.095]) if r.random()<.75 else np.array([.10,.115,.045]))*r.uniform(.4,1.25); leaf(C,A,np.r_[np.c_[xs-w,ys],np.c_[xs+w,ys][::-1]],col)
            if q==1 and r.random()<.45:
                for j in range(26): g=j/26; yy=ys[-1]+g*90; xx=xs[-1]+(xs[-3]-xs[-1])*g*.9+r.normal()*7; cv2.ellipse(C,(int(xx),int(yy)),(3,9),r.uniform(-40,40),0,360,tuple(map(float,np.array([.30,.24,.13])*r.uniform(.5,1.1))),-1,cv2.LINE_AA); cv2.ellipse(A,(int(xx),int(yy)),(3,9),0,0,360,1.,-1,cv2.LINE_AA)
    B=C.copy(); wgt=A.copy()
    for s in(3,9,30): g=cv2.GaussianBlur(wgt,(0,0),s); f=cv2.GaussianBlur(C*wgt[...,None],(0,0),s)/np.maximum(g,1e-4)[...,None]; B=np.where((A<.5)[...,None]&(g>1e-3)[...,None],f,B)
    B[A>.5]=C[A>.5]; B*=(1+.10*per(n,n,5,5,6))[...,None]; cv2.imwrite('out/eleaf_c.webp',np.dstack([(np.clip(B,0,1)[...,::-1]*255),A*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
if go('crack'):  # 4x2 금 (알파) : 색은 검정, 1.2m x 1.2m 한 칸
    n=2048; m=512; A=np.zeros((1024,2048),np.float32); r=np.random.default_rng(9)
    def go_(a,x,y,an,L,w,d):
        i=0
        while i<L: an+=r.normal()*.30; an=an*.985+a0*.015; x2,y2=x+np.cos(an)*7,y+np.sin(an)*7; k=np.sin(min(1,i/40+.3)*1.57)*(1-i/L)**.6; cv2.line(cur,(int(x*8),int(y*8)),(int(x2*8),int(y2*8)),1.,max(1,int(round(w*k+r.random()*.8))),cv2.LINE_AA,3); x,y=x2,y2; i+=7; (r.random()<.05 and d<3) and go_(a,x,y,an+r.choice([-1,1])*r.uniform(.5,1.2),L*r.uniform(.15,.4),w*.55,d+1)
    for k in range(8):
        cur=np.zeros((m,m),np.float32); a0=[.8,.6,1.2,1.5,.2,.05,.9,1.55][k]; go_(0,14 if k not in(3,7) else m/2,14 if k not in(4,5) else m/2,a0,[560,470,480,480,480,490,620,490][k],[6,4,5,4,4,6,7,8][k],0); cur[:3]=cur[-3:]=0;cur[:,:3]=cur[:,-3:]=0; A[k//4*m:k//4*m+m,k%4*m:k%4*m+m]=cur
    halo=cv2.GaussianBlur(A,(0,0),4); al=np.clip(A*.96+halo*.55,0,1); C=np.ones((1024,2048,3),np.float32)*[.035,.028,.02]; lip=np.clip(np.roll(A,(-2,-2),(0,1))-A,0,1); C=mix(C,[.42,.39,.33],lip*.7); al=np.clip(al+lip*.35,0,1); cv2.imwrite('out/ecrack.webp',np.dstack([C[...,::-1]*255,al*255]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,92])
if go('sky'):    # 4096x1024 : 위쪽 반구만 (지평선 조금 아래까지)
    w,h=4096,1280; e=(1-np.arange(h)[:,None]/h)*100-10; e=e*np.ones((1,w)); az=np.arange(w)[None]/w*360*np.ones((h,1)); C=np.zeros((h,w,3),np.float32); g=ss(60,0,e); C[:]=np.array([.0042,.0068,.0130])*(1-g[...,None])+np.array([.0150,.0215,.0320])*g[...,None]
    maz,mel=318.,38.; d=np.sqrt((np.minimum(np.abs(az-maz),360-np.abs(az-maz))*np.cos(np.radians(mel)))**2+(e-mel)**2)
    st=np.zeros((h,w),np.float32); r=np.random.default_rng(3); k=r.integers(0,[h,w],(1500,2)); st[k[:,0],k[:,1]]=r.pareto(2.2,1500)*.05+.02; C+=np.minimum(st,1.)[...,None]*np.array([.9,.95,1.])*ss(8,40,e)[...,None]*.6
    q=np.clip(e,1,90); per_=fbm(h,w,520,1,7,.58,(1.6,.42)); p2=fbm(h,w,190,2,6,.6,(2.2,.35)); cl=ss(-.35,1.25,per_+.5*p2); cl2=ss(-.2,1.5,p2); lit=np.exp(-(d/26)**1.2)*1.0+.10; dens=np.clip(cl*(.55+.45*cl2),0,1); cc=np.array([.055,.066,.082])*(lit*(1.25-.75*dens))[...,None]+np.array([.0060,.0078,.0105]); C=C*(1-dens*.93)[...,None]+cc*dens[...,None]*1.1
    disc=ss(1.15,.95,d); mo=np.array([1.,.97,.88])*(.86+.14*np.clip(fbm(h,w,14,5,4),-1.5,1.5)*.6)[...,None]; C+=disc[...,None]*mo*(1-.62*dens)[...,None]*1.; C+=(np.exp(-(d/3.2)**1.1)*.16+np.exp(-(d/11)**1.)*.055)[...,None]*np.array([.72,.84,1.])
    x=np.arange(w)
    def ridge(seed,ba,am,s): z=np.zeros(w); [z.__iadd__(am*.55**i*np.sin(x/w*2*np.pi*(f:=int(s*1.9**i))+np.random.default_rng(seed+i).uniform(0,6.3))) for i in range(6)]; return ba+z
    for seed,ba,am,s,c,tr in((11,8.5,3.2,3,(.0105,.0150,.0215),.10),(22,5.6,2.2,4,(.0056,.0080,.0112),.30),(33,3.2,1.,6,(.0018,.0024,.0030),1.2)):
        rd=ridge(seed,ba,am,s); rr=np.random.default_rng(seed); t=np.zeros(w)
        for _ in range(int(900 if tr>1 else 2400)): c0=rr.integers(0,w); b=int(rr.uniform(5,16) if tr>1 else rr.uniform(3,8)); hh=tr*rr.uniform(.35,1.5); k=np.arange(-b,b+1); t[(c0+k)%w]=np.maximum(t[(c0+k)%w],hh*(1-np.abs(k)/b)**.7*(1-.18*rr.random(len(k))))
        edge=rd+t; m_=ss(-.10,.10,edge[None]-e); C=C*(1-m_[...,None])+np.array(c)*m_[...,None]
    fog=ss(7,-2,e); C=C*(1-.55*fog[...,None])+np.array([.0100,.0140,.0190])*.55*fog[...,None]; s=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-6)**(1/2.4)-.055); s=np.clip(s+(np.random.default_rng(1).random(s.shape)-.5)/255*1.2,0,1); cv2.imwrite('out/esky.webp',(s[...,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,94])
if go('sign'):   # 현관 위 글씨 판·안내문
    im=Image.new('RGBA',(2048,512),(0,0,0,0)); import glob; F=sorted(glob.glob('fonts/*')); print(F)
