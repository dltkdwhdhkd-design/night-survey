# 게임용으로 더하는 그림 : 타일, 팻말과 벽보, 책등
exec(open('tex_props.py').read().split('def her(')[0])
def blank(): return np.ones((512,512,3))*[.80,.76,.65]
def tile():
    n=1024; k=10; mpp=2./n*.5; y,x=np.mgrid[0:n,0:n]/n*k; fx,fy=np.abs(x%1-.5),np.abs(y%1-.5); e=.5-np.maximum(fx,fy); g=ss(.045,.018,e); R=np.random.default_rng(3); v=R.normal(size=(k,k)); br=R.random((k,k))<.09; ix,iy=(x.astype(int)%k),(y.astype(int)%k); a=fbm(n,n,170,81); b=fbm(n,n,24,82)
    C=np.ones((n,n,3),np.float32)*[.58,.60,.55]; C*=(1+.045*v[iy,ix]+.03*b)[...,None]; C=mix(C,[.20,.17,.12],g*.85); C=mix(C,[.30,.23,.13],ss(.3,1.8,a+.4*b)*.55); d=drip(n); C=mix(C,[.27,.16,.07],d*.5); C=mix(C,[.10,.12,.07],ss(.9,1.9,b*.6+g*1.2+a*.3)*.7)
    ed,_=cells(n,n,190,83,4,40); cr=ss(1.6,.4,ed)*br[iy,ix]*(1-g); C=mix(C,[.08,.07,.06],cr*.9); miss=(R.random((k,k))<.025)[iy,ix]&(g<.5); C=np.where(miss[...,None],np.array([.30,.28,.25])*(1+.12*b)[...,None],C)
    H=-g*.0016-cr*.0004-miss*.004+.0001*b; Ro=.24+.6*g+.25*ss(.2,1.6,a)+miss*.5; save('tile',C.astype(np.float32),H.astype(np.float32),np.clip(Ro,.1,1).astype(np.float32),mpp,1.,84)
def drip(n):
    m=np.zeros((n,n),np.float32); q=np.random.default_rng(9)
    for _ in range(40): x=int(q.uniform(0,n)); y=int(q.uniform(0,n*.8)); cv2.line(m,(x,y),(x+int(q.normal()*4),y+int(q.uniform(60,420))),float(q.uniform(.2,.8)),int(q.integers(2,9)),cv2.LINE_AA)
    return cv2.GaussianBlur(m,(0,0),2.2)
def plate(L,bg=(222,214,190)):
    I=Image.new('RGB',(512,512),(206,198,172)); d=ImageDraw.Draw(I)
    for i,t in enumerate(L): d.rectangle((4,4+i*128,508,124+i*128),fill=bg,outline=(60,48,34),width=8); text(d,(256,64+i*128),t,'song-myung',84,(34,30,30),sp=10)
    return np.asarray(I)/255.
def eye():
    I=Image.new('RGB',(512,512),(222,218,204)); d=ImageDraw.Draw(I); text(d,(256,40),'시 력 검 사 표','song-myung',40,(30,28,28)); q=np.random.default_rng(1); y=110; F='가나다라마바사아자차'
    for s in(96,74,56,42,32,24): 
        n=int(330/s); xs=np.linspace(256-(n-1)*s*.75,256+(n-1)*s*.75,n) if n>1 else [256]; [text(d,(x,y),F[q.integers(0,10)],'black-han-sans',s,(26,24,26)) for x in xs]; y+=int(s*.62+34)
    return np.asarray(I)/255.
def bones():
    c=Cr(512,512); c.im[:]=[.74,.72,.63]; K=[.16,.13,.12]; c.circ((256,92),44,54,K,5); [c.circ((256+s*17,88),9,11,K,8) for s in(-1,1)]; c.line([(240,128),(272,128)],K,4); c.line([(256,148),(256,310)],K,10); [c.line([(256,172+i*18),(256+s*(52-i*3),180+i*18),(256+s*(46-i*3),200+i*18)],K,5) for i in range(7) for s in(-1,1)]; [c.line([(256,164),(256+s*70,170),(256+s*88,262),(256+s*94,352)],K,7) for s in(-1,1)]; [c.line([(256,312),(256+s*36,322),(256+s*40,410),(256+s*42,492)],K,8) for s in(-1,1)]; c.circ((256,316),40,18,K,6)
    I=Image.fromarray((np.clip(c.out(512,512),0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I); text(d,(256,22),'사 람 의 뼈','song-myung',36,(40,30,26)); return np.asarray(I)/255.
def portrait(s):
    q=np.random.default_rng(s); y,x=np.mgrid[0:512,0:512]/511.; c=np.ones((512,512,3),np.float32)*[.13,.105,.075]; b=fbm(512,512,40,s*7); u=(x-.5)/.155; v=(y-.40)/.215; f=np.exp(-np.maximum(0,u*u+v*v-.55)*4.5); sh=ss(-1.2,.9,u*.8+.35*b); c=mix(c,np.array([.46,.36,.26]),f*(.40+.55*sh)); 
    bo=ss(.62,.70,y-.42*np.abs(x-.5)*0+.10*np.abs(x-.5))*ss(.52,.30,np.abs(x-.5)); c=mix(c,[.055,.05,.05],bo); c=mix(c,[.50,.47,.40],np.exp(-(((x-.5)/.05)**2+((y-.665)/.05)**2))*.8)
    h=np.exp(-np.maximum(0,(u/1.18)**2+((y-.30)/.20)**2-.72)*5)*ss(.42,.27,y-.35*np.abs(u)*.18); c=mix(c,[.10,.08,.07] if s%3 else [.40,.38,.35],h*.95)
    for k in(-1,1): e=np.exp(-(((x-.5-k*.058)/.034)**2+((y-.385)/.024)**2)**1.4); c=mix(c,[.015,.012,.012],e*1.0)     # 눈이 있어야 할 자리가 비어 있다
    c=mix(c,[.20,.13,.10],np.exp(-(((x-.5)/.045)**2+((y-.505)/.008)**2))*.8); c=mix(c,[.30,.22,.16],np.exp(-(((x-.506)/.012)**2+((y-.44)/.045)**2))*.4); c*=(1+.10*b)[...,None]; fr=np.maximum(np.abs(x-.5),np.abs(y-.5)); c=mix(c,[.25,.16,.07],ss(.455,.462,fr)); c=mix(c,[.42,.30,.12],np.exp(-((fr-.468)/.006)**2)*.8); return c
def books(s):
    q=np.random.default_rng(s); I=Image.new('RGB',(512,512),(14,11,9)); d=ImageDraw.Draw(I); P=[(74,34,26),(38,52,40),(44,46,62),(98,84,56),(70,60,48),(110,100,78),(52,28,34),(60,66,58)]
    for r_ in range(2):
        x=4
        while x<500:
            w=int(q.uniform(13,38)); h=int(q.uniform(176,240)); 
            if q.random()<.06: x+=int(q.uniform(14,50)); continue
            c=np.array(P[q.integers(0,8)])*q.uniform(.7,1.25); y1=254+r_*256; d.rectangle((x,y1-h,x+w,y1),fill=tuple(int(min(255,v)) for v in c)); d.line((x,y1-h,x,y1),fill=tuple(int(v*.45) for v in c),width=3); d.line((x+w*0.4,y1-h,x+w*.4,y1),fill=tuple(int(min(255,v*1.25)) for v in c),width=2)
            if q.random()<.7: d.rectangle((x+3,y1-h+28,x+w-3,y1-h+28+int(q.uniform(24,90))),fill=(166,148,104) if q.random()<.6 else (150,140,120)); 
            if q.random()<.5: d.rectangle((x+3,y1-46,x+w-3,y1-26),fill=(176,166,140))
            x+=w+int(q.uniform(1,3))
    return np.asarray(I)/255.
def chalk(k):
    c=Cr(512,512); c.im[:]=[.085,.145,.105]; W=[.74,.76,.70]; I=None
    if k==0: [c.line([(40+j*52,120+i*70),(40+j*52+q0,120+i*70+22)],W,3,.7) for i in range(5) for j in range(9) for q0 in(10,24)]
    im=Image.fromarray((np.clip(c.out(512,512),0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); ink=(188,194,178)
    if k==0: d.rectangle((0,0,512,512),fill=(22,37,27)); [text(d,(256+(i%3-1)*7,70+i*74),'돌아보지 마','nanum-pen-script',72-i*3,tuple(int(v*(1-.07*i)) for v in ink)) for i in range(6)]
    else: d.rectangle((0,0,512,512),fill=(22,37,27)); text(d,(256,70),'떠든 사람','nanum-pen-script',70,ink); [text(d,(256,170+i*62),t,'nanum-pen-script',58,ink) for i,t in enumerate(['김민수  박정호','한복순','한복순  한복순','한복순 한복순 한복순','지금 뒤에 있는 사람'])]
    return np.asarray(im)/255.
def menu():
    I=Image.new('RGB',(512,512),(214,206,180)); d=ImageDraw.Draw(I); text(d,(256,46),'이 주의 급식','black-han-sans',52,(70,30,20)); 
    for i,(a,b) in enumerate([('월','보리밥 된장국 콩나물'),('화','쌀밥 미역국 두부조림'),('수','비빔밥 계란국 김치'),('목','팥죽 동치미'),('금','급식 없음')]): text(d,(60,130+i*78),a,'black-han-sans',46,(60,40,30)); text(d,(300,130+i*78),b,'gaegu',38,(40,36,34)); d.line((20,170+i*78,492,170+i*78),fill=(120,100,80),width=2)
    return np.asarray(I)/255.
def ouija():
    I=Image.new('RGB',(512,512),(208,196,164)); d=ImageDraw.Draw(I); ink=(40,26,24); d.ellipse((30,30,140,140),outline=ink,width=7); d.line((380,40,480,140),fill=ink,width=8); d.line((480,40,380,140),fill=ink,width=8); J='ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ'
    [d.text((52+(i%8)*58,190+(i//8)*62),ch,font=ImageFont.truetype(NS,42,index=1),fill=ink,anchor='mm') for i,ch in enumerate(J)]; [d.text((52+i*45,400),str((i+1)%10),font=ImageFont.truetype(NS,38,index=1),fill=ink,anchor='mm') for i in range(10)]; text(d,(256,470),'분신사바 오이데 쿠다사이'[:4],'nanum-pen-script',52,(96,20,16)); return np.asarray(I)/255.
def label():
    I=Image.new('RGB',(512,512),(190,182,150)); d=ImageDraw.Draw(I); d.rectangle((10,10,502,240),fill=(196,160,30)); text(d,(256,86),'배 전 반','black-han-sans',96,(24,22,20)); text(d,(256,182),'감전 위험  만지지 마시오','black-han-sans',38,(120,18,14)); d.rectangle((10,262,502,502),fill=(226,222,206)); text(d,(256,320),'조 사 기 록','song-myung',58,(30,28,30)); [d.line((50,372+i*34,462,372+i*34),fill=(90,90,110),width=2) for i in range(4)]; return np.asarray(I)/255.
if __name__=='__main__':
    tile(); K=[plate(['과 학 실','교 무 실','양 호 실','급 식 실']),plate(['음 악 실','이 학 년','도 서 실','방 송 실']),plate(['자 료 실','화 장 실','현  관','계  단']),label(),eye(),bones(),portrait(5),portrait(7),portrait(9),books(3),books(8),chalk(0),chalk(1),menu(),ouija(),blank()]; A=np.zeros((2048,2048,3),np.float32)
    for i,c in enumerate(K):
        c=np.asarray(c,np.float32); a=fbm(512,512,150,900+i); b=fbm(512,512,16,920+i); y,x=np.mgrid[0:512,0:512]/511; e=np.minimum.reduce([x,y,1-x,1-y])
        if i not in(6,7,8,9,10,11,12): c=c*(1+.03*b)[...,None]; c=mix(c,c*np.array([.80,.66,.42]),.35+.35*ss(.10,0,e+.02*a)); q=np.hypot(x-.9,y-.8)+.05*a; c=mix(c,c*np.array([.62,.48,.30]),ss(.5,.42,q)*.7)
        else: c=c*(1+.05*b)[...,None]; c=mix(c,[.30,.28,.24],ss(.4,2.2,a+.3*b)*.25)
        A[i//4*512:i//4*512+512,i%4*512:i%4*512+512]=c
    save('sign',A,np.zeros((2048,2048),np.float32),np.full((2048,2048),.85,np.float32),.0004,1.,84)
    import shutil
    for n in('tile_c','tile_n','tile_r','sign_c'):
        im=cv2.imread(f'out/{n}.webp',cv2.IMREAD_UNCHANGED); cv2.imwrite(f'/home/claude/night-survey/tex/{n}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,84]); cv2.imwrite(f'/home/claude/night-survey/tex/lite/{n}.webp',cv2.resize(im,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,82])
    Image.fromarray(cv2.cvtColor(np.hstack([cv2.imread('out/tile_c.webp'),cv2.resize(cv2.imread('out/sign_c.webp'),(1024,1024))]),cv2.COLOR_BGR2RGB)).save('/tmp/q.png')
