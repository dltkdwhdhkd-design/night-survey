from nz import *; from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
import math
FN={k:f'fonts/{k}.ttf' for k in('nanum-pen-script','gaegu','black-han-sans','song-myung')}; CM={k:set(TTFont(v).getBestCmap()) for k,v in FN.items()}; NO='/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; NS='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def text(d,xy,s,f,sz,fill,anchor='m',sp=0,rot=None,fall=NO):
    F=ImageFont.truetype(FN[f],sz); G=ImageFont.truetype(fall,int(sz*.86),index=1); cs=[(c,F if ord(c) in CM[f] else G) for c in s]; W=sum((sz*.32 if c==' ' else q.getlength(c))+sp for c,q in cs); x=xy[0]-(W/2 if anchor=='m' else 0)
    for c,q in cs:
        if c==' ': x+=sz*.32+sp; continue
        d.text((x,xy[1]),c,font=q,fill=fill,anchor='lm'); x+=q.getlength(c)+sp
    return W
r=np.random.default_rng(6); S=2
class Cr:      # 크레용
    def __init__(s,w,h): s.w,s.h=w*S,h*S; s.im=np.ones((s.h,s.w,3),np.float32)*[.80,.77,.67]; s.gr=per(s.h,s.w,2.2,2.2,int(r.integers(1e6))); s.gr2=per(s.h,s.w,9,9,int(r.integers(1e6)))
    def line(s,pts,c,w=7,a=.95,jit=2.5):
        m=np.zeros((s.h,s.w),np.float32); p=np.array(pts,float)*S; q=[]
        for i in range(len(p)-1):
            n=max(2,int(np.hypot(*(p[i+1]-p[i]))/9)); q+= [p[i]+(p[i+1]-p[i])*k/n for k in range(n)]
        q=np.array(q+[p[-1]]); j=np.cumsum(r.normal(size=q.shape),0)*.5; j-=np.linspace(0,1,len(q))[:,None]*j[-1]; q=q+j*jit*.4+r.normal(size=q.shape)*jit*.35; cv2.polylines(m,[(q*8).astype(np.int32)],False,1.,int(w*S*.8),cv2.LINE_AA,3); t=m*ss(-.75,.35,s.gr+.5*s.gr2+.35)*a; s.im=mix(s.im,c,t)
    def scrib(s,box,c,w=6,n=26,ang=.4,a=.85,mask=None):
        x0,y0,x1,y1=box; pts=[]
        for i in range(n): t=i/(n-1); y=y0+(y1-y0)*t; pts+= [(x0+r.uniform(-4,5),y+ang*8),(x1+r.uniform(-5,4),y-ang*8)]
        s.line(pts,c,w,a,2)
    def circ(s,c,rx,ry,col,w=6,a=.95): t=np.linspace(0,6.5,26); s.line([(c[0]+rx*np.cos(k)*(1+.03*np.sin(k*3)),c[1]+ry*np.sin(k)) for k in t],col,w,a)
    def out(s,w,h): return cv2.resize(s.im,(w,h),interpolation=cv2.INTER_AREA)
BK,RD,BL,GN,YL,BR,SK,PU=[.07,.06,.07],[.62,.13,.10],[.13,.22,.50],[.13,.38,.16],[.78,.60,.12],[.33,.18,.09],[.80,.56,.42],[.34,.16,.38]
def kid(c,x,y,h,col,girl=False,sad=False):
    R=h*.16; c.circ((x,y),R,R,SK,5); c.scrib((x-R*.7,y-R*.6,x+R*.7,y+R*.7),SK,7,9,.1,.8); c.line([(x-R*.35,y-3),(x-R*.33,y)],BK,5); c.line([(x+R*.35,y-3),(x+R*.33,y)],BK,5); k=-1 if sad else 1; c.line([(x-R*.4,y+R*.5-k*2),(x,y+R*.5+k*5),(x+R*.4,y+R*.5-k*2)],RD,4)
    if girl: [c.line([(x+s*R*.9,y-R*.8),(x+s*R*1.25,y+R*.9)],BK,8) for s in(-1,1)]
    c.scrib((x-R,y-R*1.1,x+R,y-R*.6),BK,7,5,.1); b=y+h*.55; c.scrib((x-h*.13,y+R*1.1,x+h*.13,b),col,8,12,.2,.9); [c.line([(x+s*h*.12,y+R*1.4),(x+s*h*.30,y+h*.40)],col,6) for s in(-1,1)]; [c.line([(x+s*h*.07,b),(x+s*h*.09,y+h*.85)],BL if not girl else SK,7) for s in(-1,1)]
def her(c,x,y,h,eye=True):    # 어느 그림에나 있는 긴 머리
    w=h*.13; c.scrib((x-w,y,x+w,y+h*.62),BK,10,30,.25,1.); [c.line([(x+r.uniform(-w,w),y+4),(x+r.uniform(-w*1.3,w*1.3),y+h*.70)],BK,7) for _ in range(15)]; c.scrib((x-w*.9,y+h*.5,x+w*.9,y+h*.93),[.52,.43,.24],8,16,.2,.85); [c.line([(x+s*w,y+h*.42),(x+s*w*1.5,y+h*.78)],[.45,.43,.40],5) for s in(-1,1)]
    if eye: c.circ((x-w*.25,y+h*.15),5,5,[.85,.83,.76],5); c.line([(x-w*.25,y+h*.15),(x-w*.25+1,y+h*.15+1)],BK,4)
def sheet(k):
    W,H=512,512; c=Cr(W,H)
    if k==0: c.scrib((10,400,500,500),GN,9,16,.2); c.circ((430,80),36,36,RD,8); c.scrib((405,55,455,105),RD,9,9,.2); kid(c,130,240,190,RD,True); kid(c,240,230,210,BL); kid(c,350,250,170,YL,True); her(c,460,170,250)
    if k==1: c.line([(60,420),(60,190),(256,110),(452,190),(452,420),(60,420)],BR,8); [c.line([(x,y),(x+60,y),(x+60,y+50),(x,y+50),(x,y)],BL,6) for x in(95,180,270,360) for y in(220,310)]; c.scrib((228,360,290,420),BR,8,9,.1); her(c,390,302,58,False); c.scrib((10,425,500,490),GN,9,12,.2)
    if k==2: c.scrib((20,60,490,470),[.20,.20,.24],10,34,.3,.55); [c.line([(20,470),(200,250)],BK,6),c.line([(490,470),(310,250)],BK,6),c.line([(200,250),(310,250)],BK,6)]; her(c,256,215,190); kid(c,120,360,130,RD,True,True)
    if k==3: her(c,256,40,440); [c.line([(256+r.uniform(-60,60),60),(256+r.uniform(-90,90),400)],BK,11) for _ in range(22)]; c.circ((232,130),15,13,[.88,.86,.78],9); c.line([(232,130),(233,131)],BK,8)
    if k==4: [kid(c,70+i*92,210 if i%2 else 235,150,[RD,BL,YL,GN,PU][i],i%2==0) for i in range(4)]; her(c,440,160,230); c.scrib((380,120,505,430),BK,7,24,.5,.35)
    im=c.out(W,H); I=Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(I); ink=(40,34,38)
    t=['우리 가족','우리 학교','복도 끝','매일 온다','내 친구들'][k]; nm=['1학년 김서윤','2학년 박지호','1학년 이하은','','3학년 최민재'][k]
    text(d,(256 if k!=3 else 380,34 if k!=3 else 470),t,'gaegu',44,ink); 
    if nm: text(d,(400,484),nm,'nanum-pen-script',34,ink)
    if k==4: text(d,(440,430),'얘는 이름 몰라','nanum-pen-script',30,(110,20,20))
    return np.asarray(I)/255.
def doc(k):
    W,H=512,512; I=Image.new('RGB',(W,H),(214,206,180)); d=ImageDraw.Draw(I); ink=(38,34,36); red=(150,28,22)
    if k==0: d.rectangle((0,0,W,H),fill=(196,166,58)); d.rectangle((22,22,490,490),outline=red,width=9); text(d,(256,120),'복도에서는','black-han-sans',82,ink); text(d,(256,225),'뛰지','black-han-sans',118,red); text(d,(256,345),'않습니다','black-han-sans',92,ink); text(d,(256,440),'산내국민학교','black-han-sans',38,ink)
    if k==1:
        text(d,(256,42),'시  간  표','song-myung',46,ink); 
        for i in range(7): d.line((30,80+i*66,482,80+i*66),fill=ink,width=3); 
        for i in range(7): x=30+i*452/6; d.line((x,80,x,476),fill=ink,width=3)
        sj=['국어','산수','자연','음악','체육','미술','도덕','사회']; [text(d,(30+(i+.5)*452/6,113),s,'song-myung',34,ink) for i,s in enumerate(['교시','월','화','수','목','금'])]
        for y in range(5): text(d,(30+.5*452/6,113+66*(y+1)),'일이삼사오'[y],'song-myung',32,ink); [text(d,(30+(x+1.5)*452/6,113+66*(y+1)),sj[int(r.integers(0,8))],'song-myung',28,ink) for x in range(5)]
    if k==2:
        text(d,(256,54),'폐 교 안 내 문','song-myung',50,ink); L=['학부모님께 알립니다.','','본교는 학생 수가 줄어 이번 학기를','끝으로 문을 닫습니다.','','남은 물건은 이월 말일까지 찾아가','주시기 바랍니다.','','해가 진 뒤에는 건물에 들어오지','마십시오.']; [text(d,(48,112+i*34),s,'song-myung',29,ink,'l') for i,s in enumerate(L)]; text(d,(330,478),'산내국민학교장','song-myung',36,ink); d.rectangle((434,448,490,502),outline=red,width=5); text(d,(462,475),'인','song-myung',36,red)
    if k==3:
        for i in range(12): d.line((0,40+i*40,W,40+i*40),fill=(150,160,180),width=2)
        d.line((70,0,70,H),fill=(190,110,110),width=2); [text(d,(84+r.uniform(-4,6),24+i*40),s,'nanum-pen-script',42,(44,42,64),'l') for i,s in enumerate(['오늘도 복도 끝에 서 있었다.','선생님은 아무도 없다고 하셨다.','불을 켜면 없다.','불을 끄면 있다.','어제보다 가까이 있다.','어제보다 가까이 있다.','어제보다 가까이 있다.','어제보다 가까이 있다.','','문 앞이다.'])]
    if k==4:
        d.rectangle((0,0,W,H),fill=(222,212,180)); d.rectangle((18,18,494,494),outline=(140,110,40),width=6); d.rectangle((30,30,482,482),outline=(140,110,40),width=2); text(d,(256,100),'상   장','song-myung',74,ink); text(d,(360,175),'삼학년  한복순','song-myung',32,ink); [text(d,(256,240+i*46),s,'song-myung',31,ink) for i,s in enumerate(['위 어린이는 한 해 동안 하루도','빠짐없이 학교에 나왔으므로','이 상장을 줍니다.'])]; text(d,(256,440),'산내국민학교장','song-myung',38,ink)
    if k==5:
        d.rectangle((0,0,W,H),fill=(205,198,176)); text(d,(256,44),'출 석 부','song-myung',42,ink); nm=['강민수','김영희','박철호','서정아','오태식','유미경','이순자','장동수','정혜란','최병국','한복순','황인호']
        for i,s in enumerate(nm):
            y=92+i*34; d.line((24,y+17,488,y+17),fill=(120,110,100),width=1); text(d,(36,y),s,'song-myung',26,ink,'l'); 
            for q in range(9): 
                x=170+q*36
                if s=='한복순': text(d,(x,y),'○','song-myung',24,red)
                elif r.random()<.05+q*.105: d.line((x-8,y-8,x+8,y+8),fill=ink,width=2)
                else: text(d,(x,y),'○','song-myung',22,ink)
    if k==6: d.rectangle((0,0,W,H),fill=(40,78,56)); text(d,(256,100),'마지막 사람은','black-han-sans',56,(225,218,196)); text(d,(256,210),'불을 끄고','black-han-sans',84,(225,218,196)); text(d,(256,320),'문을 잠급시다','black-han-sans',68,(214,180,70)); d.ellipse((216,385,296,465),outline=(214,180,70),width=8); d.line((256,370,256,425),fill=(214,180,70),width=9)
    return np.asarray(I)/255.
cells_=[sheet(k) for k in range(5)]+[doc(k) for k in range(7)]
def signs():      # 교실 팻말 3장, 소화전, 시계, 비상구
    I=Image.new('RGB',(512,512),(206,198,172)); d=ImageDraw.Draw(I); ink=(34,30,30)
    for i,t in enumerate(['일 학년','이 학년','삼 학년']): d.rectangle((4,4+i*128,508,124+i*128),fill=(222,214,190),outline=(60,48,34),width=8); text(d,(256,64+i*128),t,'song-myung',84,ink)
    d.rectangle((0,384,256,512),fill=(120,18,14)); text(d,(128,448),'소화전','black-han-sans',72,(226,216,196)); d.rectangle((256,384,512,512),fill=(214,206,180)); text(d,(384,448),'교 장 실','song-myung',54,ink); return np.asarray(I)/255.
def clock():
    I=Image.new('RGB',(512,512),(214,208,188)); d=ImageDraw.Draw(I); d.ellipse((6,6,506,506),fill=(218,212,192),outline=(30,26,24),width=16)
    for k in range(60): a=k/60*6.2832; q=(196 if k%5==0 else 212); d.line((256+math.sin(a)*q,256-math.cos(a)*q,256+math.sin(a)*226,256-math.cos(a)*226),fill=(30,26,24),width=9 if k%5==0 else 3)
    for a,L,w_ in((math.radians(100),120,14),(math.radians(200),182,9)): d.line((256,256,256+math.sin(a)*L,256-math.cos(a)*L),fill=(24,20,20),width=w_)
    d.ellipse((244,244,268,268),fill=(24,20,20)); return np.asarray(I)/255.
def blank(): return np.ones((512,512,3))*[.80,.76,.65]
cells_+= [signs(),clock(),blank(),blank()]; A=np.zeros((2048,2048,3),np.float32); HH=np.zeros((2048,2048),np.float32)
for i,c in enumerate(cells_):
    c=c.astype(np.float32); a=fbm(512,512,150,700+i); b=fbm(512,512,16,720+i); y,x=np.mgrid[0:512,0:512]/511; e=np.minimum.reduce([x,y,1-x,1-y]); c=c*(1+.03*b)[...,None]; c=mix(c,c*np.array([.80,.66,.42]),.35+.35*ss(.10,0,e+.02*a)); q=np.hypot(x-r.uniform(-.1,1.1),y-r.uniform(.3,1.2))+.05*a; R0=r.uniform(.25,.55); c=mix(c,c*np.array([.62,.48,.30]),ss(R0,R0-.05,q)*.7); c=mix(c,[.24,.15,.07],np.exp(-((q-R0)/.012)**2)*.6); c=mix(c,[.05,.055,.035],ss(.7,1.6,fbm(512,512,8,740+i,3))*ss(R0,0,q)*.8)
    f=np.zeros((512,512),np.float32); [f.__iadd__(np.exp(-(((x if k else y)-v)/.004)**2)*.5) for k,v in((0,.5+r.normal()*.01),(1,.5+r.normal()*.01))]; c*=(1-.18*f)[...,None]; cy,cx=i//4*512,i%4*512; A[cy:cy+512,cx:cx+512]=c; HH[cy:cy+512,cx:cx+512]=a*.0008+f*.0004
save('paper',A,HH,np.full((2048,2048),.9,np.float32),.21/512,1.,86)
# ── 투명 조각 모음 : 낙엽 유리 손자국 얼룩 금 거미줄
N=2048;c0=512; C=np.zeros((N,N,3),np.float32);AL=np.zeros((N,N),np.float32);y,x=np.mgrid[0:c0,0:c0]/(c0-1)*2-1
def put(i,c,a): cy,cx=i//4*c0,i%4*c0; C[cy:cy+c0,cx:cx+c0]=c; AL[cy:cy+c0,cx:cx+c0]=a*(np.maximum(abs(x),abs(y))<.985)
for i in range(4):   # 낙엽
    lob=[5,7,1,3][i]; an=np.arctan2(y+.1,x); rr=np.hypot(x,y+.1); R0=(.62+.24*np.cos(lob*(an+np.pi/2))+.05*np.sin(an*23)) if lob>1 else .86/np.sqrt((np.cos(an)*2.3)**2+np.sin(an)**2)*(1+.03*np.sin(an*40)); m=ss(0,.015,R0-rr); st=(abs(x+.03*np.sin(y*5))<.014)&(y>0); v=np.exp(-(abs(x)/.012)**2)+sum(np.exp(-(abs(np.sin(an-a0)*rr)/.008)**2)*(np.cos(an-a0)>0)*(rr<R0) for a0 in np.linspace(-np.pi,0,lob+2)); n=fbm(c0,c0,60,760+i); hole=ss(1.45,1.5,fbm(c0,c0,26,770+i)); put(i,mix(np.ones((c0,c0,3),np.float32)*[[.26,.15,.06],[.30,.19,.08],[.21,.14,.07],[.24,.11,.05]][i]*(1+.25*n)[...,None],[.40,.28,.14],np.clip(v,0,1)*.6),np.maximum(m*(1-hole),st*(y<.95)))
for i in range(2):   # 유리 조각
    im=np.zeros((c0,c0),np.float32); R1=np.random.default_rng(90+i)
    for _ in range(26): p=R1.uniform(40,470,2); k=R1.integers(3,6); an=np.sort(R1.uniform(0,6.28,k)); L=R1.uniform(12,95); cv2.fillPoly(im,[np.int32(p+np.c_[np.cos(an),np.sin(an)]*L*R1.uniform(.5,1,(k,1)))],float(R1.uniform(.35,.8)),cv2.LINE_AA)
    put(4+i,np.ones((c0,c0,3),np.float32)*[.42,.47,.46]+.2*(cv2.Laplacian(im,cv2.CV_32F)[...,None]>.02),im)
for i in range(2):   # 손자국 : 긴 손가락
    m=np.zeros((c0,c0),np.float32); fl=1 if i==0 else -1
    for f,(bx,by,tx,ty,wd) in enumerate([(-.24,.10,-.46,-.62,40),(-.08,.02,-.15,-.86,42),(.09,.03,.13,-.84,41),(.24,.12,.36,-.60,37),(-.30,.42,-.72,.12,42)]):
        for k in np.linspace(0,1,40): X=bx+(tx-bx)*k; Y=by+(ty-by)*k; w=wd*(1-.45*k)*(1-.5*np.exp(-((k-.45)/.06)**2)-.4*np.exp(-((k-.72)/.05)**2)); cv2.circle(m,(int((X*fl+1)*256),int((Y+1)*256)),int(max(5,w*.62)),1.,-1,cv2.LINE_AA)
    cv2.ellipse(m,(256,360),(92,100),0,0,360,1.,-1,cv2.LINE_AA); n=fbm(c0,c0,20,780+i); rg=np.sin(np.hypot(x*1.1,y)*150+per(c0,c0,40,40,790)*2); m=cv2.GaussianBlur(m,(0,0),2)*ss(-1.0,.6,n+.35*rg)
    for k in range(16): X=int(r.uniform(130,390)); L=int(r.uniform(30,170)); y0=int(r.uniform(300,440)); ys=np.arange(y0,min(c0-1,y0+L)); m[ys,X:X+3]=np.maximum(m[ys,X:X+3],(1-(ys-y0)/L)[:,None]*.8)
    put(6+i,np.ones((c0,c0,3),np.float32)*[.035,.022,.020],np.clip(m*.92,0,1))
for i in range(3):   # 물 얼룩과 곰팡이
    n=fbm(c0,c0,130,800+i); q=np.hypot(x,y)+.20*n; put(8+i,np.ones((c0,c0,3),np.float32)*[[.055,.04,.028],[.05,.055,.035],[.10,.065,.035]][i],np.clip(ss(.78,.30,q)*.55+np.exp(-((q-.74)/.03)**2)*.55+ss(.7,.2,q)*ss(.2,1.,fbm(c0,c0,9,810+i,3))*.6,0,.92)*ss(.99,.90,np.maximum(abs(x),abs(y))))
m=np.zeros((c0*2,c0*2),np.float32); R1=np.random.default_rng(3)   # 거미줄
ln=np.sort(R1.uniform(0,np.pi/2,11)); ln[0],ln[-1]=.0,np.pi/2
for a in ln: L=R1.uniform(.8,1.)*1000; cv2.line(m,(0,0),(int(np.cos(a)*L),int(np.sin(a)*L)),1.,2,cv2.LINE_AA)
for k in range(17):
    p=[(np.cos(a)*(60+k*54+R1.normal()*9),np.sin(a)*(60+k*54+R1.normal()*9)) for a in ln]
    for u,v in zip(p[:-1],p[1:]): 
        if R1.random()<.86: mm=((u[0]+v[0])*.5*.93,(u[1]+v[1])*.5*.93); q=[(1-t)**2*np.array(u)+2*t*(1-t)*np.array(mm)+t*t*np.array(v) for t in np.linspace(0,1,9)]; cv2.polylines(m,[np.int32(q)],False,.8,1,cv2.LINE_AA)
web=cv2.resize(m,(c0,c0),interpolation=cv2.INTER_AREA); put(11,np.ones((c0,c0,3),np.float32)*[.42,.41,.38],np.clip(web*1.7,0,1)*(.6+.3*fbm(c0,c0,60,820)))
for i in range(2):   # 바닥 먼지 덩이, 발자국
    n=fbm(c0,c0,50,830+i); put(12+i,np.ones((c0,c0,3),np.float32)*[.17,.15,.12]*(1+.2*n)[...,None],ss(.95,.35,np.hypot(x,y)+.3*n)*ss(-.6,1.4,fbm(c0,c0,12,840+i))*.7)
f=np.maximum(np.exp(-((x/.30)**2+((y+.18)/.42)**2)**3),np.exp(-((x/.20)**2+((y-.58)/.26)**2)**3)); 
for k,(tx,ty,tr) in enumerate([(-.24,-.70,.10),(-.07,-.80,.075),(.07,-.77,.065),(.19,-.70,.058),(.28,-.60,.05)]): f=np.maximum(f,np.exp(-(((x-tx)**2+(y-ty)**2)/tr**2)**2))
put(14,np.ones((c0,c0,3),np.float32)*[.045,.030,.022],np.clip(f*ss(-1.2,.5,fbm(c0,c0,18,850)),0,1)*.85); pl=per(c0,c0,40,40,860); put(15,np.ones((c0,c0,3),np.float32)*[.50,.47,.40]*(1+.06*pl)[...,None],ss(.80,.77,np.hypot(x*1.1,y)+.12*fbm(c0,c0,70,861)))
bl=AL>.03; C2=C.copy()
for _ in range(3): k=cv2.blur(bl.astype(np.float32),(15,15)); b=cv2.blur(C2*bl[...,None],(15,15)); C2=np.where((~bl&(k>0))[...,None],b/np.maximum(k,1e-4)[...,None],C2); bl=bl|(k>0)
cv2.imwrite('out/debris_c.webp',np.dstack([np.clip(C2,0,1)[...,::-1]*255,np.clip(AL,0,1)*255]).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
# ── 창밖 : 달밤의 산과 마른 나무
w,h=2048,1024; Y=np.arange(h)[:,None]/h; X=np.arange(w)[None]/w; sky=np.ones((h,w,3),np.float32)*[.020,.032,.050]; cl=fbm(h,w,300,900,6,.6,(2.4,1)); gl=np.exp(-(((X-.68)*2)**2+(Y-.20)**2)/.05); sky=sky*(1+1.5*gl)[...,None]+gl[...,None]*np.array([.10,.13,.16])*(.7+.4*ss(-1,1.2,cl))[...,None]+ss(-.2,1.8,cl)[...,None]*[.020,.026,.034]; mo=ss(.036,.033,np.hypot((X-.68)*2,Y-.20)); sky=mix(sky,[.62,.68,.70],mo*(.55+.3*ss(1.2,-.5,cl)))
for k,(b,a) in enumerate(((.56,.10),(.68,.07))): rd=b+a*per(1,w,300,1,910+k)[0]*.5+.012*per(1,w,20,1,920+k)[0]; sky=mix(sky,[[.016,.024,.034],[.010,.015,.020]][k],ss(-.002,.002,Y-rd[None]))
tr=np.zeros((h*2,w*2),np.float32); R1=np.random.default_rng(5)
def br(x,y,a,L,wd,dep):
    if dep==0 or wd<.6: return
    n=6
    for _ in range(n): a+=R1.normal()*.12; x2,y2=x+np.cos(a)*L/n,y+np.sin(a)*L/n; [cv2.line(tr,(int(x+o),int(y)),(int(x2+o),int(y2)),1.,max(1,int(wd)),cv2.LINE_AA) for o in(-w*2,0,w*2)]; x,y=x2,y2; wd*=.965
    for _ in range(R1.integers(2,4)): br(x,y,a+R1.normal()*.55,L*R1.uniform(.62,.86),wd*R1.uniform(.55,.78),dep-1)
for k in range(11): br(R1.uniform(0,w*2),h*2,-np.pi/2+R1.normal()*.08,R1.uniform(230,480),R1.uniform(22,54),9)
tr=cv2.resize(tr,(w,h),interpolation=cv2.INTER_AREA); cv2.imwrite('branch.png',np.dstack([np.zeros((h,w,3)),tr*255]).astype(np.uint8)); sky=mix(sky,[.004,.006,.008],tr); cv2.imwrite('out/night_c.webp',(np.clip(sky,0,1)[...,::-1]*255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
