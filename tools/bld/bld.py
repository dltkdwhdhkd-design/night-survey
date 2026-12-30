# 산골 폐교 전체 : 1·2층, 방 14곳, 계단 둘. 모형(f1.pkl f2.pkl)과 게임용 자료(map.json)를 함께 만든다
import sys,json; from kit import *; import kit
src=open('school.py').read().split('\n'); cut=lambda a,b:'\n'.join(src[a-1:b])
L,W,H,TH,FL=40.,2.7,2.75,.16,3.3; X0,X1=-W/2,W/2; Z0=-L/2; XA=X1+TH; XB=XA+6.; SX0,SX1=2.3,5.82
_add=kit.add; XF=[I3,np.zeros(3)]; OY=0.; ROOM=None
def add(m,P,N,U,F,col=(1,1,1),lm=None,uv2=None): return _add(m,np.asarray(P,float)@XF[0].T+XF[1]+[0,OY,0],np.asarray(N,float)@XF[0].T,U,F,col,lm,uv2)
kit.add=add
exec(cut(3,11)); exec(cut(33,48)); exec(cut(74,89)); exec(cut(120,127)); exec(cut(152,155)); exec(cut(159,159)); exec(cut(164,165))
MAP=dict(FL=FL,H=H,L=L,X=[X0,X1,XA,XB],SX=[SX0,SX1],rooms=[],doors=[],cols=[[],[]],lamps=[],sw=[],hide=[],tap=[],spot=[],brk=[],curse=[],stairs=[],throw=[])
col=lambda f,x0,z0,x1,z1,h=9.,lo=0.: MAP['cols'][f].append([round(float(v),3) for v in(min(x0,x1),min(z0,z1),max(x0,x1),max(z0,z1),h,lo)])
def place(fn,x,z,yaw=0.,ext=None,y=0.,**k):
    XF[0]=ry(yaw); XF[1]=np.array([x,y,z],float); r=fn(**k); XF[0]=I3; XF[1]=np.zeros(3)
    if ext: w,d,h=ext; c,s=abs(np.cos(yaw)),abs(np.sin(yaw)); a,b=(w*c+d*s)/2,(w*s+d*c)/2; col(FI,x-a,z-b,x+a,z+b,h)
    return r
def wallz(z,nz,x0,x1,y0,y1,o=0,m='wall',c=(1,1,1)):
    n=max(1,int(np.ceil((x1-x0)/2.9)))
    for k in range(n): a,b=x0+(x1-x0)*k/n,x0+(x1-x0)*(k+1)/n; quad(m,[[a,y0,z],[b,y0,z],[b,y1,z],[a,y1,z]],[0,0,nz],[wuv(a,y0,o),wuv(b,y0,o),wuv(b,y1,o),wuv(a,y1,o)] if m=='wall' else [[a,-y0],[b,-y0],[b,-y1],[a,-y1]],c)
def sgn(i,p,n,u,v,w,h,sub=(0,0,1,1),m='sign',c=(1,1,1),e=.0):      # 그림판 한 칸. p 가운데, u 오른쪽, v 위
    p,u,v=(np.array(q,float) for q in(p,u,v)); u0,v0=cell(i); a,b,cc,d=sub; quad(m,[p-u*w/2-v*h/2,p+u*w/2-v*h/2,p+u*w/2+v*h/2,p-u*w/2+v*h/2],n,[[u0+a/4,v0+d/4],[u0+cc/4,v0+d/4],[u0+cc/4,v0+b/4],[u0+a/4,v0+b/4]],c,lm=False)
# ═════ 소품 (앞이 +z)
DK=(.50,.54,.50)
def locker():
    w,d,h=.66,.50,1.88; c=(.52,.60,.56); [box('metal',(.016,h,d),(s*(w-.016)/2,h/2+.03,0),col=c,bev=.003) for s in(-1,1)]; box('metal',(w,h,.014),(0,h/2+.03,-d/2+.007),col=c); [box('metal',(w,.016,d),(0,y,0),col=c) for y in(.04,h+.03)]
    for s in(-1,1):
        box('metal',(w/2-.012,1.18,.016),(s*w/4,.64,d/2),bev=.003,col=c); box('metal',(w/2-.012,.16,.016),(s*w/4,h-.05,d/2),bev=.003,col=c); [box('metal',(w/2-.012,.030,.020),(s*w/4,1.255+k*.052,d/2),rx(.5),.002,c) for k in range(10)]; [box('metal',(.03,.55,.016),(s*w/4+q*(w/4-.021),1.50,d/2),bev=.002,col=c) for q in(-1,1)]; box('metal',(.014,.12,.022),(s*.035,1.02,d/2+.018),bev=.003,col=(.7,.68,.6))
    box('black',(w-.05,h-.05,.002),(0,h/2+.03,-d/2+.03),bev=0,lmap=False)
def podium():
    c=(1.05,.95,.85); box('trim',(1.0,.03,.56),(0,.96,0),bev=.006,col=c); box('trim',(.94,.92,.022),(0,.49,-.23),bev=.003,col=c); [box('trim',(.022,.92,.46),(s*.46,.49,0),bev=.003,col=c) for s in(-1,1)]; box('trim',(.90,.018,.42),(0,.62,0),bev=.002,col=c)
def tdesk(seed=0):
    q=np.random.default_rng(seed); c=(.50,.53,.50); box('metal',(1.2,.028,.66),(0,.72,0),bev=.006,col=(.42,.45,.42)); box('metal',(.40,.62,.60),(.39,.39,0),bev=.006,col=c); [box('metal',(.37,.17,.012),(.39,.62-k*.19,.305),bev=.003,col=(.58,.61,.57)) for k in range(3)]; [box('metal',(.10,.014,.02),(.39,.62-k*.19,.318),bev=.003,col=(.75,.74,.7)) for k in range(3)]; box('metal',(.04,.70,.58),(-.57,.36,0),bev=.004,col=c); box('metal',(.80,.40,.012),(-.2,.50,-.28),bev=.003,col=c)
    for k in range(int(q.integers(1,4))): box('paper',(.21,.004+.02*q.random(),.297),(q.uniform(-.45,.4),.74,q.uniform(-.15,.15)),ry(q.normal()*.4),0,np.ones(3)*q.uniform(.6,1),uv=lambda ax,sg,p,s:[.52+p[0],.86+p[2]*.5])
    x=-.50
    while x<-.10+q.random()*.4: w=q.uniform(.018,.05); h=q.uniform(.19,.27); box('board',(w,h,.17),(x+w/2,.735+h/2,-.20),rz(q.normal()*.02),.002,np.array([[.30,.10,.08],[.10,.16,.12],[.12,.13,.22],[.42,.36,.22]][q.integers(0,4)])*q.uniform(.6,1.2)); x+=w+.002
def ochair():
    box('metal',(.42,.06,.42),(0,.44,0),bev=.02,col=(.10,.14,.12)); box('metal',(.40,.32,.045),(0,.76,-.20),rx(-.14),.02,(.10,.14,.12)); tube('metal',[[0,.42,0],[0,.10,0]],.022,8); [tube('metal',[[0,.11,0],[np.sin(a)*.24,.045,np.cos(a)*.24]],.014,6) for a in np.arange(5)*1.2566]; tube('metal',[[0,.44,-.16],[0,.62,-.23]],.014,6)
def fcab(open_=-1):
    c=(.48,.52,.48); box('metal',(.46,1.32,.60),(0,.67,0),bev=.006,col=c)
    for k in range(4): dz=.24 if k==open_ else 0; box('metal',(.42,.29,.016),(0,.20+k*.315,.306+dz),bev=.004,col=(.56,.60,.56)); box('metal',(.12,.018,.022),(0,.26+k*.315,.324+dz),bev=.004,col=(.75,.73,.68)); box('board',(.09,.035,.004),(0,.18+k*.315,.316+dz),bev=0,col=(.7,.66,.5)); dz and box('metal',(.39,.20,.24),(0,.18+k*.315,.42),bev=.002,col=(.2,.2,.19))
def shelf(w=1.2,h=1.9,n=5,seed=0,fill=1.,d=.30):
    q=np.random.default_rng(seed); t=.022; [box('trim',(t,h,d),(s*(w-t)/2,h/2,0),bev=.004) for s in(-1,1)]; box('trim',(w,h,.010),(0,h/2,-d/2+.005),bev=0,skip='z-' if d<.5 else ''); sp=(h-.08)/n
    for k in range(n+1): box('trim',(w-2*t,t,d),(0,.06+k*sp,0),bev=.003)
    for k in range(n):
        if q.random()>fill: continue
        a=q.integers(0,2); o=q.uniform(0,.3); ln=(w-2*t-.02)*(1 if q.random()<.7 else q.uniform(.4,.8)); hb=min(sp-.05,.25); y=.06+t/2+k*sp; z=d/2-.06-q.random()*.03; r_=q.integers(0,2); u0,v0=cell(9+a); sg=1
        xs=-(w/2-t-.01); quad('sign',[[xs,y,z],[xs+ln,y,z],[xs+ln,y+hb,z],[xs,y+hb,z]],[0,0,1],[[u0+o/4,v0+(r_+1)*.125-.002],[u0+(o+ln/1.75)/4,v0+(r_+1)*.125-.002],[u0+(o+ln/1.75)/4,v0+r_*.125+.012],[u0+o/4,v0+r_*.125+.012]],(1,1,1),lm=False); quad('board',[[xs,y+hb*.86,z],[xs+ln,y+hb*.86,z],[xs+ln,y+hb*.86,z-.16],[xs,y+hb*.86,z-.16]],[0,1,0],[[0,0]]*4,(.13,.115,.085)); quad('board',[[xs+ln,y,z],[xs+ln,y,z-.16],[xs+ln,y+hb*.86,z-.16],[xs+ln,y+hb*.86,z]],[1,0,0],[[0,0]]*4,(.12,.10,.08))
def bench(tap=True):
    box('board',(1.72,.04,.82),(0,.82,0),bev=.006,col=(.045,.048,.05)); [box('trim',(.03,.76,.74),(s*.82,.40,0),bev=.004) for s in(-1,1)]; box('trim',(1.60,.70,.025),(0,.44,0),bev=.003); [box('trim',(.52,.13,.02),(-.54+k*.54,.72,.36),bev=.003) for k in range(3)]; [box('metal',(.09,.012,.018),(-.54+k*.54,.72,.378),bev=.002,col=(.7,.68,.6)) for k in range(3)]
    if tap: box('metal',(.40,.012,.34),(.55,.845,0),bev=.004,col=(.6,.62,.6)); box('black',(.33,.004,.27),(.55,.853,0),bev=0,lmap=False); faucet((.55,.85,-.20))
def faucet(c): c=np.array(c,float); tube('metal',[c,c+[0,.24,0],c+[0,.285,.03],c+[0,.285,.10],c+[0,.245,.135]],.011,8,(1.1,1.1,1.05)); box('metal',(.075,.014,.014),c+[0,.13,.018],bev=.003,col=(1.1,1.1,1.05)); lathe('metal',[[.001,0],[.026,0],[.024,.016],[.012,.022]],c,(1.1,1.1,1.05),12)
def stool(): box('trim',(.30,.03,.30),(0,.46,0),bev=.006); [tube('metal',[[sx*.11,.45,sz*.11],[sx*.145,.01,sz*.145]],.010,6,DK) for sx in(-1,1) for sz in(-1,1)]; [tube('metal',[[-.13,.18,s*.13],[.13,.18,s*.13]],.007,6,DK) for s in(-1,1)]
def bottle(c,s,col_): lathe('glass' if s%3 else 'board',[[.001,0],[.032,0],[.034,.01],[.034,.10],[.014,.125],[.013,.15],[.017,.155],[.001,.157]],c,col_,12)
def glasscab(w=1.3,h=1.85,seed=0):
    q=np.random.default_rng(seed); d=.40; t=.022; [box('trim',(t,h,d),(s*(w-t)/2,h/2,0),bev=.004) for s in(-1,1)]; box('trim',(w,h,.010),(0,h/2,-d/2+.005),bev=0,skip='z-'); [box('trim',(w-2*t,t,d),(0,y,0),bev=.003) for y in(.05,.72,1.08,1.44,h-.012)]; [box('trim',(w/2-.01,.64,.02),(s*w/4,.385,d/2),bev=.004) for s in(-1,1)]
    for s in(-1,1):
        [box('trim',(.035,1.08,.02),(s*w/4+k*(w/4-.022),1.28,d/2),bev=.003) for k in(-1,1)]; [box('trim',(w/2-.05,.04,.02),(s*w/4,y,d/2),bev=.003) for y in(.76,1.80)]; quad('glass',[[s*w/4-w/4+.03,.78,d/2],[s*w/4+w/4-.03,.78,d/2],[s*w/4+w/4-.03,1.78,d/2],[s*w/4-w/4+.03,1.78,d/2]],[0,0,1],[[0,1],[.4,1],[.4,.2],[0,.2]],lm=False)
    for y in(.731,1.091,1.451):
        for k in range(int(w/.11)):
            if q.random()<.62: bottle((-w/2+.10+k*.108+q.normal()*.01,y,q.uniform(-.10,.10)),int(q.integers(0,6)),np.array([[.30,.16,.06],[.12,.22,.14],[.6,.6,.55],[.5,.46,.36]][q.integers(0,4)]))
def bed():
    [box('metal',(.92,.05,.05),(0,.44,s*.97),bev=.01,col=(.7,.7,.66)) for s in(-1,1)]; [box('metal',(.04,.05,1.94),(s*.44,.44,0),bev=.008,col=(.7,.7,.66)) for s in(-1,1)]
    for s in(-1,1): e=.95 if s<0 else .72; [tube('metal',[[q*.44,.02,s*.97],[q*.44,e,s*.97]],.016,8,(.8,.8,.75)) for q in(-1,1)]; tube('metal',[[-.44,e,s*.97],[.44,e,s*.97]],.016,8,(.8,.8,.75)); [tube('metal',[[x,.45,s*.97],[x,e,s*.97]],.007,6,(.8,.8,.75)) for x in(-.26,-.09,.09,.26)]
    n=18; g=lambda a,b:(.60+.022*np.sin(a*9+1)*np.sin(b*7)+.018*np.sin(a*23)*np.cos(b*17+2)-.07*np.exp(-((a-.5)**2/.03+(b-.55)**2/.10)),); P=[];U=[]
    for j in range(n+1):
        for i in range(n+1): a,b=i/n,j/n; ex=max(abs(a-.5),abs(b-.5))*2; P.append([(a-.5)*.94,g(a,b)[0]-.13*max(0,ex-.93)/.07,(b-.5)*1.92]); U.append([a*5,b*10])
    P=np.array(P); surf('cloth',P,n+1,n+1,U,(.78,.75,.66)); box('cloth',(.90,.14,1.88),(0,.52,0),bev=.03,col=(.55,.52,.44)); m=10; P=[];U=[]
    for j in range(m+1):
        for i in range(m+1): a,b=i/m*2-1,j/m*2-1; P.append([a*.30,.64+.075*(max(0,1-a**4)*max(0,1-b**4))**.5+.01*np.sin(a*6+b*5),b*.18-.72]); U.append([a*2,b*1.4])
    surf('cloth',np.array(P),m+1,m+1,U,(.86,.83,.74))
def surf(m,P,nx,ny,U,c,two=False):
    F=[[j*nx+i,(j+1)*nx+i,(j+1)*nx+i+1,j*nx+i+1] for j in range(ny-1) for i in range(nx-1)]; N=np.zeros_like(P)
    for f in F: N[f]+=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; add(m,P,N,U,F,c)
def curtain(w=2.0,h=1.75,seed=0,y=2.05,open_=1.):
    q=np.random.default_rng(seed); tube('metal',[[-w/2,y,0],[w/2,y,0]],.012,8,(.8,.8,.75)); [tube('metal',[[s*w/2,y,0],[s*w/2,.02,0]],.012,8,(.8,.8,.75)) for s in(-1,1)]; [tube('metal',[[s*w/2,.03,-.2],[s*w/2,.03,.2]],.012,6,(.8,.8,.75)) for s in(-1,1)]; n=int(46*open_); m=12; P=[];U=[]; ww_=w*open_-.06; ph=q.uniform(0,6)
    for j in range(m+1):
        for i in range(n+1): a,b=i/n,j/m; P.append([-w/2+.03+a*ww_+.02*np.sin(b*3+a*4)*b,y-.03-b*h*(1-.03*np.sin(a*5+ph)),(.035+.03*b)*np.sin(a*w*open_*24+ph+.5*np.sin(a*9))+.03*np.sin(a*5+ph)*b]); U.append([a*w*7,b*h*5])
    surf('cloth',np.array(P),n+1,m+1,U,(.52,.60,.55))
def toilet():     # 쪼그려 앉는 변기
    box('board',(.86,.10,1.15),(0,.05,0),bev=.01,col=(.40,.40,.37)); n=24; pr=[(.16,0.),(.165,.022),(.13,.026),(.115,.010),(.07,-.02),(.001,-.03)]; P=[];U=[]
    for r_,y in pr:
        for k in range(n+1): a=k/n*2*np.pi; P.append([np.cos(a)*r_*.92,.10+y+.004,np.sin(a)*(r_*1.9)+.05]); U.append([k/n,y])
    P=np.array(P); surf('board',P,n+1,len(pr),U,(.70,.70,.66)); box('board',(.20,.17,.03),(0,.19,-.30),rx(.15),.012,(.70,.70,.66)); tube('metal',[[0,.1,-.50],[0,1.55,-.52]],.014,8); box('metal',(.36,.26,.16),(0,1.66,-.50),bev=.012,col=(.7,.7,.66)); tube('wire',[[.12,1.55,-.44],[.13,1.0,-.43]],.003,4,(4,4,4))
def stall(open_=.5):
    c=(.42,.52,.46); [box('trim',(.030,1.72,1.42),(s*.49,1.02,0),bev=.004,col=c) for s in(-1,1)]; [box('trim',(.10,1.86,.04),(s*.44,.95,.70),bev=.004,col=c) for s in(-1,1)]; box('trim',(1.0,.06,.05),(0,1.90,.70),bev=.004,col=c); r_=ry(-open_); hg=np.array([-.385,0,.70]); box('trim',(.76,1.62,.028),hg+r_@[.385,1.0,0],r_,.004,c); box('metal',(.10,.02,.03),hg+r_@[.70,1.05,.02],r_,.003); toilet()
def sinks(n=3,mir=True):
    for k in range(n):
        x=(k-(n-1)/2)*.72; m=26; pr=[(.02,-.16),(.12,-.155),(.19,-.09),(.215,0),(.245,.012),(.255,0),(.25,-.05),(.16,-.17)]; P=[];U=[]
        for r_,y in pr:
            for j in range(m+1): a=j/m*2*np.pi; P.append([x+np.cos(a)*r_,.80+y,np.sin(a)*r_*.82]); U.append([j/m,y])
        surf('board',np.array(P)[:,[0,1,2]],m+1,len(pr),U,(.68,.68,.63)); tube('metal',[[x,.63,0],[x,.40,0],[x,.38,-.10],[x,.40,-.22]],.018,8,(.7,.68,.6)); faucet((x,.80,-.20)); box('board',(.52,.03,.10),(x,.785,-.21),bev=.008,col=(.68,.68,.63))
        if mir: quad('mirror',[[x-.22,1.15,-.245],[x+.22,1.15,-.245],[x+.22,1.75,-.245],[x-.22,1.75,-.245]],[0,0,1],[[0,1],[.4,1],[.4,.3],[0,.3]],lm=False); [box('trim',(.50,.03,.02),(x,y,-.245),bev=.003) for y in(1.135,1.765)]; [box('trim',(.03,.66,.02),(x+s*.235,1.45,-.245),bev=.003) for s in(-1,1)]
def ltable():
    box('trim',(1.9,.032,.74),(0,.70,0),bev=.006,col=(1.05,1.,.95)); [frame([[s*.82,.68,-.30],[s*.82,.02,-.32],[s*.82,.02,.32],[s*.82,.68,.30]],I3,(0,0,0)) for s in(-1,1)]; tube('metal',[[-.82,.12,0],[.82,.12,0]],.012,6,DK)
def lbench(): box('trim',(1.8,.03,.28),(0,.42,0),bev=.006); [frame([[s*.78,.41,-.10],[s*.78,.01,-.12],[s*.78,.01,.12],[s*.78,.41,.10]],I3,(0,0,0)) for s in(-1,1)]
def pot(c,r_,h,col_=(.80,.80,.76)): lathe('metal',[[.001,0],[r_*.95,0],[r_,.02],[r_,h],[r_+.012,h+.006],[r_-.006,h],[r_-.01,.02],[.001,.015]],c,col_,20); [box('metal',(.05,.012,.09),np.array(c)+[s*(r_+.02),h*.75,0],bev=.004,col=col_) for s in(-1,1)]
def counter(w=3.4):
    box('metal',(w,.04,.66),(0,.86,0),bev=.008,col=(.86,.87,.85)); box('metal',(w-.06,.78,.56),(0,.45,0),bev=.006,col=(.62,.64,.62)); n=int(w/.68); [box('metal',(w/n-.03,.70,.016),(-w/2+w/n*(k+.5),.46,.29),bev=.004,col=(.70,.72,.70)) for k in range(n)]; [box('metal',(.016,.12,.022),(-w/2+w/n*(k+.5)+(.24 if k%2==0 else -.24),.66,.305),bev=.003) for k in range(n)]; pot((-w/2+.45,.88,0),.20,.24); pot((-w/2+1.0,.88,.05),.15,.16); pot((-w/2+.95,1.05,.03),.12,.10); box('metal',(.56,.012,.42),(w/2-.6,.885,0),bev=.004); box('black',(.48,.004,.34),(w/2-.6,.893,0),bev=0,lmap=False); faucet((w/2-.6,.88,-.25)); [box('board',(.30,.012,.22),(w/2-1.4+R.normal()*.01,.886+k*.013,0),ry(R.normal()*.05),.004,(.55,.56,.52)) for k in range(7)]
def organ():      # 풍금
    c=(.95,.80,.66); box('trim',(1.15,.05,.52),(0,.93,-.04),bev=.008,col=c); [box('trim',(.05,.90,.50),(s*.55,.47,-.04),bev=.006,col=c) for s in(-1,1)]; box('trim',(1.05,.34,.03),(0,1.10,-.26),rx(-.12),.005,c); box('trim',(1.05,.56,.03),(0,.40,-.10),bev=.004,col=c); box('trim',(1.06,.10,.34),(0,.70,.12),bev=.004,col=c); nk=29; w=1.0/nk
    [box('board',(w-.0015,.018,.15),(-.5+(k+.5)*w,.764-(.008 if k in(9,16) else 0),.21),bev=.002,col=(.72,.68,.55)) for k in range(nk)]; [box('board',(w*.55,.022,.09),(-.5+(k+1)*w,.784,.17),bev=.002,col=(.03,.03,.03)) for k in range(nk-1) if k%7 not in(2,6)]; [box('trim',(.20,.02,.26),(s*.16,.10,.14),rx(.35),.004,c) for s in(-1,1)]
def mstand(): tube('metal',[[0,.05,0],[0,1.02,0]],.010,6,(.2,.2,.2)); [tube('metal',[[0,.14,0],[np.sin(a)*.22,.012,np.cos(a)*.22]],.007,5,(.2,.2,.2)) for a in(0,2.1,4.2)]; box('metal',(.46,.30,.006),(0,1.14,0),rx(-.5),.002,(.18,.18,.18)); box('metal',(.46,.012,.05),(0,1.01,.045),rx(-.5),.002,(.18,.18,.18)); box('paper',(.21,.28,.002),(-.02,1.15,.008),rx(-.5),0,(.8,.8,.8),uv=lambda ax,sg,p,s:[.6+p[0]*.5,.9-p[1]*.5])
def console():
    box('trim',(1.7,.03,.72),(0,.74,0),bev=.006); [box('trim',(.03,.72,.66),(s*.82,.37,0),bev=.004) for s in(-1,1)]; box('trim',(1.6,.5,.02),(0,.46,-.30),bev=.003); t=rx(.42); box('metal',(1.15,.06,.42),(-.18,.86,-.02),t,.008,(.30,.32,.32)); 
    for k in range(10):
        c=np.array([-.18-.5+k*.11,.86,-.02]); [lathe('board',[[.001,.0],[.014,0],[.013,.020],[.001,.021]],c+t@np.array([0,.03,.12-j*.07]),((.05,.05,.05),(.4,.08,.06),(.6,.58,.5))[(k+j)%3],10,t) for j in range(2)]; box('board',(.006,.004,.13),c+t@[0,.031,-.11],t,0,(.02,.02,.02)); box('board',(.020,.016,.026),c+t@[0,.038,-.11+R.uniform(-.05,.05)],t,.002,(.6,.58,.5))
    for x in(-.52,.10): box('metal',(.22,.16,.05),(x,1.05,-.22),t,.004,(.2,.21,.21)); box('board',(.18,.11,.004),np.array([x,1.05,-.22])+t@[0,.01,.027],t,0,(.62,.58,.44))
    tube('wire',cat((.62,.76,.10),(.50,1.05,.20),.10,10),.008,6,(4,4,4)); lathe('metal',[[.001,0],[.028,.01],[.030,.05],[.018,.07],[.012,.14],[.001,.142]],(.50,1.05,.20),(.4,.4,.4),14,rx(1.2)@rz(.2)); box('metal',(.12,.02,.16),(.62,.765,.10),bev=.006,col=(.2,.2,.2))
def speaker(): box('trim',(.44,.72,.34),(0,.36,0),bev=.008,col=(.6,.5,.42)); box('board',(.38,.64,.01),(0,.37,.172),bev=.002,col=(.10,.095,.085)); lathe('board',[[.15,.0],[.14,.012],[.06,-.03],[.001,-.02]],(0,.28,.182),(.05,.05,.05),20,rx(np.pi/2))
def crate(w=.6,h=.42,d=.45):
    box('plank',(w-.03,h-.03,d-.03),(0,h/2,0),bev=0,col=(.5,.45,.4)); n=4; [box('plank',(w,h/n-.008,.014),(0,h*(k+.5)/n,s*d/2),bev=.002) for k in range(n) for s in(-1,1)]; [box('plank',(.014,h/n-.008,d),(s*w/2,h*(k+.5)/n,0),bev=.002) for k in range(n) for s in(-1,1)]; [box('plank',(w/4-.006,.014,d+.02),(-w/2+w/4*(k+.5),h,0),bev=.002) for k in range(4)]; [box('plank',(.05,h,.02),(s*(w/2-.03),h/2,q*(d/2+.012)),bev=.002) for s in(-1,1) for q in(-1,1)]
def drape(seed=0):     # 천을 덮어 둔 사람 크기의 무엇
    q=np.random.default_rng(seed); n=44; Y=[1.66,1.655,1.63,1.58,1.50,1.42,1.36,1.28,1.1,.85,.6,.35,.12,.015]; Rr=[.001,.04,.085,.11,.115,.13,.20,.235,.25,.27,.30,.335,.37,.40]; ph=q.uniform(0,6,4); P=[];U=[]
    for y,r_ in zip(Y,Rr):
        t=np.clip((1.36-y)/1.3,0,1)
        for k in range(n+1): a=k/n*2*np.pi; f=1+t*(.10*np.sin(a*7+ph[0]+t)+.07*np.sin(a*11+ph[1])+.05*np.sin(a*3+ph[2])); P.append([np.cos(a)*r_*f*(1. if y>1.38 else 1.15),y+.01*np.sin(a*7+ph[0])*t,np.sin(a)*r_*f*(1.05 if y>1.38 else .80)]); U.append([k/n*11,-y*5])
    surf('cloth',np.array(P),n+1,len(Y),U,(.62,.60,.54))
def globe(c): c=np.array(c,float); a=np.linspace(-1.5,1.5,14); lathe('board',[[max(.001,np.cos(t)*.13),np.sin(t)*.13] for t in a],c+[0,.24,0],(.16,.24,.26),20,rz(.4)); t=np.linspace(-1.9,1.9,16); tube('metal',[c+rz(.4)@np.array([np.cos(q)*.145,np.sin(q)*.145,0])+[0,.24,0] for q in t],.005,5,(.7,.6,.35)); lathe('trim',[[.001,0],[.09,0],[.085,.02],[.02,.04],[.015,.10],[.001,.10]],c,(.7,.6,.5),16)
def bboard(w=3.4,h=1.25,ch=None):     # 칠판
    box('trim',(w+.10,h+.10,.03),(0,1.55,.015),bev=.006); quad('board',[[-w/2,1.55-h/2,.032],[w/2,1.55-h/2,.032],[w/2,1.55+h/2,.032],[-w/2,1.55+h/2,.032]],[0,0,1],[[0,1],[1,1],[1,0],[0,0]],(.042,.072,.053)); box('trim',(w,.025,.09),(0,1.55-h/2-.04,.06),bev=.004); [box('board',(.06,.010,.010),(x,1.55-h/2-.022,.07),ry(x),.002,(.8,.8,.76)) for x in(-.6,-.45,.3)]
    if ch is not None: sgn(11+ch,(.1 if ch else -.7,1.55,.0345),[0,0,1],[1,0,0],[0,1,0],1.12,1.12)
def frame_pic(i,w=.42,h=.52): box('trim',(w+.06,h+.06,.022),(0,0,.011),bev=.005,col=(.6,.48,.36)); sgn(i,(0,0,.0245),[0,0,1],[1,0,0],[0,1,0],w,h,(.09,.03,.91,.97))
def stackchairs(n=4):
    for k in range(n): chair((0,k*.13,-k*.03),ry(k*.05),0)
def breaker():     # 배전반
    box('metal',(.44,.60,.12),(0,0,.06),bev=.006,col=(.50,.53,.50)); sgn(3,(0,.16,.122),[0,0,1],[1,0,0],[0,1,0],.34,.16,(.02,.02,.98,.47))
# ═════ 방 배치
RM=[[('sci','과학실',-20.,-12.),('stA','계단',-12.,-8.8),('staff','교무실',-8.8,-2.4),('hall','현관',-2.4,2.0),('nurse','양호실',2.0,6.6),('stB','계단',6.6,9.8),('wc1','1층 화장실',9.8,13.4),('cafe','급식실',13.4,20.)],
    [('music','음악실',-20.,-12.),('stA','계단',-12.,-8.8),('class','2학년 교실',-8.8,-1.1),('lib','도서실',-1.1,6.6),('stB','계단',6.6,9.8),('wc2','2층 화장실',9.8,13.4),('cast','방송실',13.4,16.7),('store','자료실',16.7,20.)]]
TILE={'sci','wc1','wc2','cafe'}; FI=0
def corridor(f):
    global OY
    # 마룻바닥
    kit.DS=1.; bw=W/26; hb={(17,-3.1),(18,-3.1),(6,4.6),(21,12.2)} if f else {(5,-14.2),(6,-14.2),(19,3.4),(12,15.1)}
    for i in range(26):
        z=Z0-R.uniform(0,2); x=X0+(i+.5)*bw
        while z<L/2:
            ln=R.uniform(2.,3.9); a,b=max(z,Z0),min(z+ln,L/2); z+=ln
            if b-a<.05: continue
            hs=[c for q,c in hb if q==i and a<c<b]; segs=[(a,b)]
            if hs: c=hs[0]; w_=.34+R.random()*.2; segs=[(a,c-w_),(c+w_,b)]
            k=int(R.integers(0,8)); vo=R.random()
            for sa,sb in segs:
                if sb-sa<.08: continue
                t=rx(R.normal()*.0006)@rz(R.normal()*.006); box('floor',(bw-.0028,.022,sb-sa-.002),(x,-.011+R.normal()*.0009,(sa+sb)/2),t,.0022,np.ones(3)*R.uniform(.80,1.12),uv=lambda ax,sg,q,s,k=k,vo=vo,zc=(sa+sb)/2:[(k+.5+np.clip((q[0] if ax!=0 else q[1]*3)/bw,-.492,.492))/8,(q[2]+zc)/2.+vo],skip='y-')
    for i,c in hb: [box('trim',(bw*5,.07,.05),(X0+(i+.5)*bw,-.058,c+d),bev=0,col=(.45,.42,.38),skip='y-') for d in(-.3,.05,.4)]
    kit.DS=.3; quad('floor',[[X0,-.20,Z0],[X1,-.20,Z0],[X1,-.20,-Z0],[X0,-.20,-Z0]],[0,1,0],[[0,0],[1,0],[1,13],[0,13]],(.10,.09,.075)); kit.DS=1.
    # 왼쪽 창
    n=13; PI=(L-1.0)/n; WZ=[Z0+.5+PI*(k+.5) for k in range(n)]; ww=1.98; wy0,wy1=.92,2.18; zz=Z0
    for k,zc in enumerate(WZ):
        a,b=zc-ww/2,zc+ww/2; wall(X0,1,zz,a,0,H); wall(X0,1,a,b,0,wy0); wall(X0,1,a,b,wy1,H); reveal(X0,1,a,b,wy0,wy1); zz=b
        box('trim',(TH+.06,.035,ww+.10),(X0-TH/2+.02,wy0+.012,zc),bev=.006); box('trim',(.05,.05,ww),(X0-.05,wy1-.025,zc)); [box('trim',(.09,wy1-wy0,.045),(X0-.06,(wy0+wy1)/2,zc+s*(ww-.045)/2)) for s in(-1,1)]; box('trim',(.02,.075,ww+.16),(X0+.010,wy1+.035,zc),bev=.004); [box('trim',(.02,wy1-wy0+.05,.075),(X0+.010,(wy0+wy1)/2+.01,zc+s*(ww/2+.037)),bev=.004) for s in(-1,1)]
        ps=[{(c,d):(lambda u:1 if u<.05 else 2 if u<.12 else 3 if u<.17 else 0)(R.random()) for c in range(2) for d in range(3)} for _ in range(2)]; sl=.3 if R.random()<.2 else 0
        sash(X0-.045,zc-ww/4+.012+sl,(wy0+wy1)/2+.015,ww/2+.03,wy1-wy0-.075,panes=ps[0]); sash(X0-.085,zc+ww/4-.012,(wy0+wy1)/2+.015,ww/2+.03,wy1-wy0-.075,panes=ps[1])
    wall(X0,1,zz,L/2,0,H); [box('trim',(.016,.115,2.598),(X0+.008,.056,Z0+2.6*(k+.5) if k<15 else L/2-1.3),bev=.004,skip='x-y-') for k in range(16)]
    quad('night',[[X0-7,-2.2,-26],[X0-7,-2.2,26],[X0-7,8.,26],[X0-7,8.,-26]],[1,0,0],[[0,1],[2.2,1],[2.2,0],[0,0]],lm=False); col(f,X0-.3,Z0-1,X0,L/2+1)
    # 끝벽 : 판자로 막은 비상문
    for z,nn in((Z0,1),(-Z0,-1)):
        wallz(z,nn,X0,X1,0,H,1); col(f,X0-.3,z,X1+.3,z-nn*.3); s_=nn; [box('trim',(.09,2.12,.05),(s*.80,1.06,z+s_*.025),bev=.005) for s in(-1,1)]; box('trim',(1.68,.09,.05),(0,2.13,z+s_*.025),bev=.005); [box('trim',(.75,2.05,.03),(s*.378,1.035,z+s_*.016),bev=.004,col=(.75,.70,.62)) for s in(-1,1)]; [box('trim',(.52,.62,.012),(s*.378,y,z+s_*.034),bev=.004,col=(.62,.58,.52)) for s in(-1,1) for y in(.50,1.50)]; box('metal',(.03,.18,.03),(.06,1.05,z+s_*.05),bev=.004)
        [plank((1.9,.15,.022),(R.normal()*.04,y,z+s_*(.062+.02*i)),rz(a),.003) for i,(y,a) in enumerate(((.7,.12),(1.25,-.16),(1.75,.09)))]; tube('wire',[[X0+.2,.95,z+s_*.10],[.1,1.0,z+s_*.12],[X1-.2,.9,z+s_*.10]],.006,5,(8,8,8))
    # 천장 텍스
    nx,nz=9,66; tw,tl=.3,L/66; miss=set(); hang={}
    for _ in range(6):
        i,j=int(R.integers(1,8)),int(R.integers(2,64)); miss.add((i,j)); R.random()<.7 and miss.add((i+(1 if i<7 else -1),j)); R.random()<.5 and miss.add((i,j+1)); hang[(max(0,i-1),j)]=('xz'[int(R.integers(0,2))],float(R.choice([-1,1])*R.uniform(.35,.95)))
    pr=np.array([1.6 if q in(0,2,3,5,7,8,10,12,13,15) else .7 for q in range(16)]); pr/=pr.sum()
    for i in range(nx):
        for j in range(nz):
            if (i,j) in miss: continue
            k=int(R.choice(16,p=pr)); x,z=X0+(i+.5)*tw,Z0+(j+.5)*tl; u0,v0=k%4/4,k//4/4; nb=any((i+a,j+b) in miss or (i+a,j+b) in hang for a in(-1,0,1) for b in(-1,0,1)); uv=lambda ax,sg,q,s:[u0+(.5+q[0]/tw*.98)/4 if ax!=0 else u0+.004+(q[1]+.01)*.5,v0+(.5+q[2]/tl*.98)/4 if ax!=2 else v0+.004+(q[1]+.01)*.5]
            if (i,j) in hang:
                ax,a=hang[(i,j)]; rot=rz(a) if ax=='z' else rx(a); pv=np.array([-np.sign(a)*tw/2 if ax=='z' else 0,0,np.sign(a)*tl/2 if ax=='x' else 0]); box('ceil',(tw-.004,.012,tl-.004),np.array([x,H,z])+pv-rot@pv,rot,.001,uv=uv); continue
            s=0 if not nb else R.normal()*.012; box('ceil',(tw-.003,.012,tl-.003),(x,H+.006-abs(s)*.4,z),rz(s)@rx(s*.6),.0015 if nb else 0,np.ones(3)*R.uniform(.90,1.05),uv=uv,skip='y+' if nb else 'y+x+x-z+z-')
    kit.DS=.25; ms=sorted(j for _,j in miss)
    for j in set(ms): [box('trim',(W+.2,.05,.035),(0,H+.045,Z0+(j+q)*tl),bev=0,col=(.5,.46,.40),skip='y+x+x-') for q in(.1,.8)]
    quad('trim',[[X0-.1,H+.26,Z0],[X1+.1,H+.26,Z0],[X1+.1,H+.26,-Z0],[X0-.1,H+.26,-Z0]],[0,-1,0],[[0,0],[2.7,0],[2.7,40],[0,40]],(.20,.18,.16)); kit.DS=1.
    for x in(X0+.014,X1-.014): [box('trim',(.028,.045,2.498),(x,H-.022,Z0+1.25+k*2.5),bev=.004) for k in range(16)]
    zl=np.linspace(Z0+3,-Z0-3,8); hg=2 if f else 5
    for k,z in enumerate(zl):
        if k==hg: lamp(z,rx(.62)@rz(.10),(.10,H-.46,z+.12),(1,0)); tube('wire',[[.10,H+.03,z-.45],[.10,H-.10,z-.40]],.004,5); tube('wire',cat((.05,H+.03,z+.55),(.09,H-.72,z+.62),.05),.004,5)
        else: lamp(z,tubes=(1,int(k%3!=1)))
    MAP['lamps'].append(dict(r=f'c{f+1}',f=f,x=0,z0=Z0+2,z1=-Z0-2))
    for k in range(5): z=R.uniform(Z0+2,-Z0-2); tube('wire',cat((R.uniform(-.8,0),H+.02,z),(R.uniform(0,.7),H+.02,z+R.uniform(.3,1)),R.uniform(.2,.6)),.0045,5)
    for k in range(14): tube('metal',[[X1-.022,H-.10,Z0+k*L/14],[X1-.022,H-.10,Z0+(k+1)*L/14]],.0105,8,(.75,.74,.70))
    # 소화기, 소화전, 시계, 스피커, 벽보
    ext((X0+.12,0,WZ[6]+PI/2)); pz=[WZ[k]+PI/2 for k in range(12)]; hz=pz[4] if f else pz[8]
    box('metal',(.14,.92,.62),(X0+.07,1.02,hz),bev=.006,col=(.66,.10,.075)); box('metal',(.012,.84,.54),(X0+.146,1.02,hz),bev=.004,col=(.70,.11,.08)); u0,v0=cell(12); quad('paper',[[X0+.1535,1.20,hz-.14],[X0+.1535,1.20,hz+.14],[X0+.1535,1.32,hz+.14],[X0+.1535,1.32,hz-.14]],[1,0,0],[[u0+.49/4,v0+.99/4],[u0+.01/4,v0+.99/4],[u0+.01/4,v0+.76/4],[u0+.49/4,v0+.76/4]],lm=False)
    def pin(i,z,y,w,h,rot=0.,curl=.06,side=0,seed=0,dx=0):
        x=(X0+.006+dx) if side==0 else (X1-.006); B=np.array([[0,1 if side==0 else -1,0],[0,0,-1],[-1 if side==0 else 1,0,0]],float); card('paper',i,(x,y,z),w,h,B@ry(rot),curl,div=5,seed=seed)
    for q,(pk,cs) in enumerate(((1,(0,1,4,8)),(9,(10,7,14,2)))): z=pz[pk]; box('trim',(.022,.78,.86),(X0+.011,1.52,z),bev=.005); box('board',(.008,.70,.78),(X0+.022,1.52,z),bev=.001,col=(.060,.085,.055)); [pin(i,z+dz,y,.27,.27,R.normal()*.07,.05,0,i+q*9,.024) for i,dz,y in zip(cs,(-.20,.15,-.17,.20),(1.68,1.70,1.36,1.37))]
    [pin(i,pz[k]+R.normal()*.05,1.55+R.normal()*.04,s,s,R.normal()*.05,.05,0,30+k+f*20) for k,i,s in(((0,5,.5),(3,2,.3),(5,11,.52),(7,7,.4),(10,9,.36)) if not f else ((2,2,.3),(3,3,.32),(5,6,.4),(7,4,.32),(8,3,.34),(11,8,.36)))]
    a=np.linspace(0,2*np.pi,33); u0,v0=cell(13); cy,cz=2.42,(-9.2 if f else -2.7); cx=X1-.045; lathe('metal',[[.001,0],[.150,0],[.160,.012],[.160,.032],[.148,.036]],(X1-.004,cy,cz),(.35,.32,.3),24,rz(np.pi/2)); P=[[cx+.010,cy,cz]]+[[cx+.010,cy+np.cos(t)*.148,cz+np.sin(t)*.148] for t in a]; add('paper',P,np.tile([-1.,0,0],(len(P),1)),[[u0+.125,v0+.125]]+[[u0+.125+np.sin(t)*.121,v0+.125-np.cos(t)*.121] for t in a],[[0,k+2,k+1] for k in range(32)])
    box('trim',(.16,.24,.34),(X0+.08,2.46,pz[6]),bev=.006); [box('trim',(.006,.012,.28),(X0+.163,2.38+k*.026,pz[6]),bev=.001,col=(.5,.45,.4)) for k in range(7)]
    mz=pz[2] if not f else pz[10]; box('trim',(.035,1.62,.62),(X0+.0175,1.02,mz),bev=.006,col=(.8,.72,.6)); quad('mirror',[[X0+.0362,.29,mz-.25],[X0+.0362,.29,mz+.25],[X0+.0362,1.75,mz+.25],[X0+.0362,1.75,mz-.25]],[1,0,0],[[0,1],[.5,1],[.5,0],[0,0]],lm=False)
    # 흩어진 것
    q=((-.86,-15.4),(.9,11.4)) if f else ((-.9,-6.2),(-.86,16.2)); place(chair,q[0][0],q[0][1],.7,(.4,.4,.8),c=(0,0,0)); place(desk,q[1][0]*.95,q[1][1],1.45,(.62,.42,.72),c=(0,0,0)); XF[0]=I3
    if f: chair((-.62,.17,2.6),ry(.7)@rz(np.pi/2*.985)); col(f,-.95,2.3,-.35,2.9,.4)
    for k in range(230):
        w=int(R.integers(0,13)); z=WZ[w]+R.normal() if R.random()<.75 else R.uniform(Z0+.2,-Z0-.2); x=X0+.05+abs(R.normal())*(.45 if R.random()<.7 else 1.1); 
        if abs(x)>1.28 or abs(z)>19.8: continue
        s=R.uniform(.05,.10); card('debris',int(R.integers(0,4)),(x,.006+R.random()*.006,z),s,s*1.1,ry(R.uniform(0,6.3))@rx(R.normal()*.12)@rz(R.normal()*.12),.55,np.ones(3)*R.uniform(.7,1.4),2,seed=k)
    for k in range(44): z=R.uniform(-19.4,19.4); x=R.uniform(-1.1,1.1); i=int(R.choice([14,15,14,15,8,10,1,6,9])); s=.21; card('paper',i,(x,.007+k*.00025,z),s,s*1.38 if i>=14 else s,ry(R.uniform(0,6.3)),.16,np.ones(3)*R.uniform(.7,1.),4,seed=200+k)
    for k in(1,4,8,11): [card('decal',4+int(R.integers(0,2)),(X0+.22+R.random()*.35,.0040+q*.0006,WZ[k]+R.normal()*.35),.55,.55,ry(R.uniform(0,6.3)),0) for q in range(3)]
    for k in range(36): s=R.uniform(.5,1.5); card('decal',int(R.choice([8,9,10,12,13])),(R.uniform(-1.1,1.1),.0022+k*.00008,R.uniform(-19.6,19.6)),s,s,ry(R.uniform(0,6.3)),0,np.ones(3)*.9)
    for k in range(18): x=X0+.0025; s=R.uniform(.35,1.0); B=np.array([[0,1,0],[0,0,-1],[-1,0,0]],float); y=R.choice([R.uniform(.15,.7),R.uniform(2.3,2.6)]); card('decal',int(R.integers(8,11)),(x,y,R.uniform(-19,19)),s,min(s,.5) if y>2 else s*.8,B@ry(R.choice([0,np.pi])),0)
def cwall(f):      # 복도와 방 사이 벽
    zz=Z0
    for id_,nm,a0,b0 in RM[f]:
        w=b0-a0; st=id_[:2]=='st' and id_!='staff' and id_!='store'; o=2.9+a0*.37; op=[]
        if st: op=[('o',a0+.12,b0-.12,2.40)]
        elif id_=='hall': op=[('o',a0+.25,b0-.25,2.46)]
        elif w>=6.4: op=[('d',a0+.40,a0+1.36),('w',a0+1.95,b0-1.95),('d',b0-1.36,b0-.40)]
        elif id_[:2]=='wc': op=[('d',a0+.40,a0+1.36)]
        else: op=[('d',a0+.40,a0+1.36),('w',a0+1.95,b0-.40)]
        for p in op:
            k,a,b=p[:3]; tr=(2.13,2.55); dh=2.04
            for x,nx in((X1,-1),(XA,1)):
                wall(x,nx,zz,a,0,H,o); 
                if k=='o': wall(x,nx,a,b,p[3],H,o)
                elif k=='d': wall(x,nx,a,b,dh,tr[0],o); wall(x,nx,a,b,tr[1],H,o)
                else: wall(x,nx,a,b,0,.98,o); wall(x,nx,a,b,2.02,tr[0],o); wall(x,nx,a,b,tr[1],H,o)
            col(f,X1,zz,XA,a); zz=b
            if k=='o': reveal(X1,-1,a,b,0,p[3],o,False); [box('trim',(TH+.05,p[3],.05),(X1+TH/2,p[3]/2,z)) for z in(a+.025,b-.025)]; box('trim',(TH+.05,.05,b-a),(X1+TH/2,p[3]-.025,(a+b)/2)); continue
            reveal(X1,-1,a,b,*tr,o); n=1 if k=='d' else max(2,int(round((b-a)/1.15))); w_=(b-a)/n
            for q in range(n): sash(X1+.05,a+w_*(q+.5),(tr[0]+tr[1])/2,w_,tr[1]-tr[0],1,2,.034,panes={(0,0):int(R.random()<.12),(1,0):2*int(R.random()<.12)})
            if k=='d':
                reveal(X1,-1,a,b,0,dh,o,False); [box('trim',(.05,dh,.05),(X1+.02,dh/2,z)) for z in(a+.025,b-.025)]; box('trim',(TH+.03,.06,b-a),(X1+TH/2-.005,dh-.03,(a+b)/2)); box('trim',(TH+.05,.018,b-a),(X1+TH/2,.006,(a+b)/2),bev=.004); MAP['doors'].append(dict(id=f'd{len(MAP["doors"])}',r=id_,f=f,z=round((a+b)/2,3),x=round(X1+.118,3),dir=1 if a-a0<1 else -1,v=len(MAP['doors'])%3))
                for x,s in((X1,-1),(XA,1)): [box('trim',(.02,dh+.04,.07),(x+s*.010,dh/2,z),bev=.004) for z in(a-.035,b+.035)]; box('trim',(.02,.07,b-a+.14),(x+s*.010,dh+.055,(a+b)/2),bev=.004)
            else:
                reveal(X1,-1,a,b,.98,2.02,o); col(f,X1,a,XA,b,9.,0.); MAP['cols'][f][-1].append(1)      # 1: 너머가 보이는 창
                for q in range(n): sash(X1+(.045 if q%2 else .085),a+w_*(q+.5),1.50,w_+.03,1.02,2,2,.045,panes={(int(R.integers(0,2)),int(R.integers(0,2))):int(R.choice([0,0,1,2,3]))})
                for x,s in((X1,-1),(XA,1)): [box('trim',(.02,1.14,.07),(x+s*.010,1.50,z),bev=.004) for z in(a-.035,b+.035)]; box('trim',(.02,.07,b-a+.14),(x+s*.010,2.075,(a+b)/2),bev=.004)
                box('trim',(TH+.07,.032,b-a+.08),(X1+TH/2,.985,(a+b)/2),bev=.006)
        # 팻말
        SG={'sci':(0,0),'staff':(0,1),'nurse':(0,2),'cafe':(0,3),'music':(1,0),'class':(1,1),'lib':(1,2),'cast':(1,3),'store':(2,0),'wc1':(2,1),'wc2':(2,1),'hall':(2,2)}
        if id_ in SG: c_,r_=SG[id_]; z=a0+.42; box('metal',(.20,.012,.012),(X1-.10,2.36,z),bev=.002); box('board',(.36,.115,.014),(X1-.23,2.27,z),bev=.002,col=(.85,.82,.72)); [sgn(c_,(X1-.23,2.27,z+s*.0085),[0,0,s],[s,0,0],[0,1,0],.35,.105,(.005,r_/4+.004,.995,r_/4+.244)) for s in(1,-1)]
        if id_ in('sci','staff','music','class','lib','cafe'): rack(a0+2.0,1.52,X1-.018); col(f,X1-.33,a0+1.98,X1,a0+3.54,.9); MAP['cols'][f][-1].append(1)
    for x,nx in((X1,-1),(XA,1)): wall(x,nx,zz,L/2,0,H,3.1)
    col(f,X1,zz,XA,L/2+1); [box('trim',(.016,.115,.36),(X1-.008,.056,z),bev=.004,skip='x+y-') for r_ in RM[f] for z in(r_[2]+.19,)]
def room(f,id_,nm,a,b):
    global FI
    FI=f; tl=id_ in TILE; za,zb=a+.05,b-.05; w=zb-za; kit.DS=.55; st=nm=='계단'; MAP['rooms'].append(dict(id=id_,name=nm,f=f,x0=XA,x1=XB,z0=a,z1=b,st=st))
    if st: return stairs(f,id_,za,zb)
    # 바닥, 천장, 옆벽
    nzq=max(1,int(round(w/2.2)))
    for i in range(3):
        for j in range(nzq): x0,x1_=XA+2*i,XA+2*i+2; z0,z1=za+w*j/nzq,za+w*(j+1)/nzq; quad('tile' if tl else 'floor',[[x0,0,z0],[x1_,0,z0],[x1_,0,z1],[x0,0,z1]],[0,1,0],[[x0,z0],[x1_,z0],[x1_,z1],[x0,z1]] if tl else [[z0/.83,x0/2],[z0/.83,x1_/2],[z1/.83,x1_/2],[z1/.83,x0/2]],(.62,.60,.56) if tl else (.90,.86,.80))
    [quad('ceil',[[XA+2*i,H,za+w*j/nzq],[XA+2*i+2,H,za+w*j/nzq],[XA+2*i+2,H,za+w*(j+1)/nzq],[XA+2*i,H,za+w*(j+1)/nzq]],[0,-1,0],[[(XA+2*i+q)/1.2,(za+w*(j+p)/nzq)/2.4] for q,p in((0,0),(2,0),(2,1),(0,1))],(.92,.92,.90)) for i in range(3) for j in range(nzq)]
    for z,n in((za,1),(zb,-1)):
        if id_[:2]=='wc': wallz(z,n,XA,XB,0,1.5,0,'tile'); box('trim',(6.,.03,.02),(XA+3,1.515,z+n*.01),bev=.003); wallz(z,n,XA,XB,1.5,H,a*.3)
        else: wallz(z,n,XA,XB,0,H,a*.3+n); [box('trim',(1.998,.115,.016),(XA+1+2*k,.056,z+n*.008),bev=.004,skip='y-') for k in range(3)]
        col(f,XA-.1,z,XB+.2,z-n*.10)
    # 바깥 창
    nw={'wc1':1,'wc2':1,'cast':1,'store':1,'nurse':2,'hall':0}.get(id_,int(w/2.3)); wy=(1.45,2.15) if id_[:2]=='wc' else (.92,2.18); ww=1.1 if nw==1 else 1.72; zz=za
    if id_=='hall': 
        c=(a+b)/2; wall(XB,-1,za,c-.90,0,H,1); wall(XB,-1,c+.90,zb,0,H,2); wall(XB,-1,c-.90,c+.90,2.16,H,1); reveal(XB,-1,c-.90,c+.90,0,2.16,1,False); [box('trim',(.12,2.16,.09),(XB+.02,1.08,c+s*.855),bev=.005) for s in(-1,1)]; box('trim',(.12,.08,1.8),(XB+.02,2.12,c),bev=.005)
        for s in(-1,1):
            zc=c+s*.405; [box('trim',(.042,2.05,.095),(XB+.05,1.03,zc+q*.35),bev=.005) for q in(-1,1)]; [box('trim',(.042,t,.62),(XB+.05,y,zc),bev=.005) for y,t in((.10,.18),(.95,.12),(2.0,.09))]; box('trim',(.016,.70,.62),(XB+.05,.54,zc),bev=.003); quad('glass',[[XB+.05,1.01,zc-.31],[XB+.05,1.01,zc+.31],[XB+.05,1.96,zc+.31],[XB+.05,1.96,zc-.31]],[-1,0,0],[[0,1],[.6,1],[.6,0],[0,0]],lm=False); box('metal',(.03,.22,.025),(XB+.015,1.08,c+s*.06),bev=.005,col=(.8,.7,.4))
        MAP['exit']=[XB-.7,c]
    for k in range(nw):
        zc=za+w*(k+.5)/nw; p,q=zc-ww/2,zc+ww/2; wall(XB,-1,zz,p,0,H,1); wall(XB,-1,p,q,0,wy[0],1); wall(XB,-1,p,q,wy[1],H,1); reveal(XB,-1,p,q,*wy,1); zz=q; hh=wy[1]-wy[0]; box('trim',(TH+.06,.035,ww+.10),(XB+TH/2-.02,wy[0]+.012,zc),bev=.006); [box('trim',(.02,.075,ww+.16),(XB-.010,wy[1]+.035,zc),bev=.004)]; [box('trim',(.02,hh+.05,.075),(XB-.010,(wy[0]+wy[1])/2+.01,zc+s*(ww/2+.037)),bev=.004) for s in(-1,1)]
        ps=[{(c,d):(lambda u:1 if u<.05 else 2 if u<.13 else 3 if u<.22 else 0)(R.random()) for c in range(2) for d in range(3)} for _ in range(2)]; [sash(XB+(.045,.085)[i],zc+s*(ww/4-.012),(wy[0]+wy[1])/2+.01,ww/2+.03,hh-.05,3 if hh>1 else 2,2,panes=ps[i]) for i,s in enumerate((-1,1))]
    if nw: wall(XB,-1,zz,zb,0,H,1)
    quad('night',[[XB+5,-2.2,a-3],[XB+5,-2.2,b+3],[XB+5,8,b+3],[XB+5,8,a-3]],[-1,0,0],[[a*.05,1],[a*.05+.3,1],[a*.05+.3,0],[a*.05,0]],lm=False); col(f,XB,a-.1,XB+.4,b+.1)
    # 형광등, 스위치
    lx=(XA+XB)/2; nl=max(1,int(w/2.6)); [lamp(z,I3,(lx+dx,H-.05,z),(1,1)) for z in np.linspace(za,zb,nl*2+1)[1::2] for dx in((-1.3,1.3) if id_ not in('wc1','wc2','hall') else (0,))]; MAP['lamps'].append(dict(r=id_,f=f,x=round(lx,2),z0=round(za+min(1.2,w/3),2),z1=round(zb-min(1.2,w/3),2)))
    sz=a+1.62 if id_!='hall' else b-.16; box('metal',(.018,.115,.075),(XA+.009,1.28,sz),bev=.004,col=(1.1,1.08,.98)); box('board',(.012,.03,.018),(XA+.022,1.28,sz),rz(-.25),.002,(.5,.48,.42)); tube('metal',[[XA+.012,1.33,sz],[XA+.012,H,sz]],.009,6,(.75,.74,.70)); MAP['sw'].append(dict(r=id_,f=f,x=round(XA+.05,3),y=1.28,z=round(sz,3)))
    FURN[id_](a,b); kit.DS=.5
    for k in range(int(w*2.2)): card('paper' if R.random()<.35 else 'debris',int(R.choice([14,15,9,6])) if R.random()<0 else int(R.integers(0,4)),(XA+R.uniform(.3,5.7),.006+k*.0004,za+R.uniform(.3,w-.3)),.08,.08,ry(R.uniform(0,6.3)),.4,np.ones(3)*R.uniform(.7,1.2),2,seed=k) if R.random()<.6 else card('paper',int(R.choice([14,15,9,6])),(XA+R.uniform(.3,5.7),.006+k*.0004,za+R.uniform(.3,w-.3)),.21,.29,ry(R.uniform(0,6.3)),.14,np.ones(3)*R.uniform(.7,1.),4,seed=k)
    for k in range(int(w*2)): s=R.uniform(.6,1.8); card('decal',int(R.choice([8,9,10,12,13])),(XA+R.uniform(.5,5.5),.0022+k*.0001,za+R.uniform(.5,w-.5)),s,s,ry(R.uniform(0,6.3)),0,np.ones(3)*.9)
    for x,z,sx,sz_ in((XA,za,1,1),(XB,zb,-1,-1)): s=R.uniform(.4,.7); u0,v0=cell(11); quad('decal',[[x+sx*.004,H-.004,z+sz_*.004],[x+sx*s,H-.004,z+sz_*.02],[x+sx*s*.95,H-s*.95,z+sz_*s*.35],[x+sx*.004,H-s,z+sz_*.02]],[0,-.2,sz_],[[u0,v0],[u0+.25,v0],[u0+.25,v0+.25],[u0,v0+.25]],lm=False)
def hide(id_,kind,x,z,yaw): MAP['hide'].append(dict(id=f'h{len(MAP["hide"])}',r=id_,f=FI,k=kind,x=round(x,2),z=round(z,2),yaw=round(yaw,3)))
def lk(id_,u,v,a,yaw): x,z=XA+u,a+v; place(locker,x,z,yaw,(.66,.50,1.9)); hide(id_,'함',x,z,yaw)
def tap(id_,x,y,z): MAP['tap'].append(dict(id=f't{len(MAP["tap"])}',r=id_,f=FI,x=round(x,2),y=y,z=round(z,2)))
def spot(k,id_,x,y,z,yaw=0): MAP[k].append(dict(r=id_,f=FI,x=round(x,3),y=round(y,3),z=round(z,3),yaw=round(yaw,3)))
PIh=np.pi/2
def f_sci(a,b):
    place(bboard,XA+3,a+.05,0,ch=0); place(bench,XA+3,a+1.45,0,(1.72,.82,.85),tap=False)
    for u in(1.95,4.45):
        for v in(3.05,4.95): place(bench,XA+u,a+v,0,(1.72,.82,.85)); tap('sci',XA+u+.55,.85,a+v); [place(stool,XA+u+dx+R.normal()*.06,a+v+s*(.62+R.random()*.1),R.random()) for dx in(-.5,.1) for s in(-1,1) if R.random()<.7]; spot('throw','sci',XA+u-.4,.86,a+v)
    [place(glasscab,XA+u,b-.27,np.pi,(1.3,.40,1.85),seed=i) for i,u in enumerate((2.3,3.65))]; lk('sci',5.6,.34,a,0); lk('sci',5.62,7.62,a,np.pi); sgn(5,(XA+.75,1.60,a+.056),[0,0,1],[1,0,0],[0,1,0],.62,.80); spot('brk','sci',XB-.02,1.5,a+.5,-PIh) if 0 else None; spot('curse','sci',XA+3.2,.845,a+1.45); [bottle((XA+3-.6+k*.14,.841,a+1.4+R.normal()*.08),k,(.3,.2,.1)) for k in range(5)]
def f_staff(a,b):
    for v in(2.2,4.3):
        for u in(2.45,3.70): [place(tdesk,XA+u,a+v+s*.34,0 if s>0 else np.pi,None,seed=int(u*10+v*7+s)) for s in(-1,1)]; [place(ochair,XA+u-.1+R.normal()*.1,a+v+s*(1.0+R.random()*.08),(np.pi if s>0 else 0)+R.normal()*.5) for s in(-1,1) if R.random()<.75]; spot('throw','staff',XA+u,.75,a+v+.3)
        col(FI,XA+1.85,a+v-.68,XA+4.30,a+v+.68,.75)
    [place(fcab,XA+2.0+k*.48,b-.36,np.pi,(.46,.60,1.35),open_=2 if k==1 else -1) for k in range(4)]; place(shelf,XA+4.75,b-.21,np.pi,(1.2,.30,1.9),seed=4); lk('staff',5.62,.34,a,0); place(bboard,XA+3.2,a+.05,0,w=2.2,h=1.,ch=1); spot('brk','staff',XB-.0,1.45,a+w_mid(a,b),-PIh); spot('curse','staff',XA+3.6,.745,a+4.55); place(speaker,XA+5.6,b-.35,np.pi,(.44,.34,.7))
def w_mid(a,b): n=int((b-a-.1)/2.3); return .05+(b-a-.1)/n
def rackz(): rack(-.76,1.52,.0)
def f_hall(a,b):
    [(place(rackz,XA+u,a+.06,PIh,None),col(FI,XA+u-.78,a,XA+u+.78,a+.38,.9)) for u in(1.7,3.4,5.0)]; [(place(rackz,XA+u,b-.06,-PIh,None),col(FI,XA+u-.78,b-.38,XA+u+.78,b,.9)) for u in(3.0,4.7)]
    box('trim',(.62,1.62,.035),(XA+1.45,1.05,b-.068),bev=.006,col=(.8,.72,.6)); quad('mirror',[[XA+1.45-.25,.33,b-.088],[XA+1.45+.25,.33,b-.088],[XA+1.45+.25,1.77,b-.088],[XA+1.45-.25,1.77,b-.088]],[0,0,-1],[[0,1],[.5,1],[.5,0],[0,0]],lm=False); sgn(13,(XA+3.4,1.6,a+.056),[0,0,1],[1,0,0],[0,1,0],.5,.62); B=np.array([[1,0,0],[0,0,1],[0,-1,0]],float); card('paper',5,(XA+4.7,1.62,b-.058),.5,.5,np.array([[-1,0,0],[0,0,-1],[0,-1,0]],float),.03,div=4); card('paper',11,(XA+1.7,1.6,a+.058),.5,.5,B,.03,div=4); spot('brk','hall',XA+5.55,1.45,b-.055,np.pi); spot('curse','hall',XA+3.4,.885,a+.22); lathe('metal',[[.12,0],[.13,.01],[.14,.5],[.13,.5],[.12,.02],[.001,.02]],(XB-.32,0,a+.75),(.3,.32,.3),18); [tube('trim',[[XB-.32+R.normal()*.03,.04,a+.75],[XB-.32+R.normal()*.07,.86,a+.75+R.normal()*.07]],.012,6,(.2,.2,.25)) for _ in range(3)]; col(FI,XB-.48,a+.58,XB-.16,a+.92,.5)
def f_nurse(a,b):
    for i,u in enumerate((2.6,4.6)): place(bed,XA+u,b-1.12,0 if i else 0,(.94,2.0,.7)); 
    place(curtain,XA+3.6,b-1.12,PIh,None,seed=3,w=2.0); place(curtain,XA+2.35,b-2.35,0,None,seed=5,w=1.7,open_=.55); col(FI,XA+3.55,b-2.1,XA+3.65,b-.1,2.1); place(glasscab,XA+3.4,a+.27,0,(1.3,.40,1.85),seed=9); place(tdesk,XA+5.35,a+1.55,-PIh,(1.2,.66,.75),seed=3); place(ochair,XA+4.6,a+1.6,1.2); sgn(4,(XB-.004,1.62,a+w_/2 if 0 else a+2.30),[-1,0,0],[0,0,1],[0,1,0],.55,.70); lk('nurse',5.62,.34,a,0) if 0 else None; lk('nurse',2.15,.34,a,0); spot('brk','nurse',XA+5.0,1.5,a+.055,0); spot('curse','nurse',XA+5.35,.745,a+1.3); spot('throw','nurse',XA+5.3,.76,a+1.8); hide('nurse','침대',XA+4.6,b-1.12,np.pi)
def wc(id_):
    def g(a,b):
        for k in range(3): place(stall,XA+2.35+k*1.02,b-.78,np.pi,None,open_=(.35,1.2,.12)[k])
        col(FI,XA+1.84,b-1.5,XA+4.90,b-.05,1.9); hide(id_,'칸',XA+3.37,b-.85,np.pi); place(sinks,XA+3.3,a+.32,0,(2.2,.55,.85),n=3); [tap(id_,XA+3.3+q*.72,.8,a+.32) for q in(-1,0,1)]; place(crate,XA+5.6,a+.5,.2,(.6,.5,.45)); lathe('metal',[[.001,.004],[.095,.004],[.10,.0],[.128,.25],[.134,.258],[.128,.262],[.122,.25],[.092,.012],[.001,.012]],(XA+5.45,0,b-.4),(.62,.66,.66),20); spot('curse',id_,XA+2.2,.835,a+.3) if 0 else None; spot('throw',id_,XA+5.6,.46,a+.5)
    return g
def f_cafe(a,b):
    for v in(2.35,4.25): [place(ltable,XA+u,a+v,0,(1.9,.74,.72)) for u in(1.95,4.15)]; [place(lbench,XA+u+R.normal()*.05,a+v+s*.56,R.normal()*.06) for u in(1.95,4.15) for s in(-1,1)]; spot('throw','cafe',XA+2.2,.73,a+v)
    [col(FI,XA+1.0,a+v-.70,XA+5.1,a+v+.70,.72) for v in(2.35,4.25)]; place(counter,XA+3.4,b-.40,np.pi,(3.4,.66,.9)); tap('cafe',XA+3.4-1.1,.88,b-.40); sgn(13,(XA+3.0,1.62,a+.056),[0,0,1],[1,0,0],[0,1,0],.6,.75); lk('cafe',5.60,.34,a,0); place(crate,XA+5.6,b-.5,.1,(.6,.5,.45)); [pot((XA+5.6,.43,b-.5),.17,.2)]; spot('brk','cafe',XA+4.6,1.5,a+.055,0); spot('curse','cafe',XA+1.8,.72,a+4.25)
def f_music(a,b):
    place(bboard,XA+3.1,a+.05,0,w=2.6,ch=None); place(organ,XA+1.95,a+1.25,.0,(1.15,.55,1.1)); place(stool,XA+1.95,a+1.85,0); [place(frame_pic,XA+1.2+k*1.05,b-.052,np.pi,None,y=1.86,i=6+k) for k in range(3)]; [place(frame_pic,XA+4.45,b-.052,np.pi,None,y=1.86,i=7)]
    for i in range(4):
        for j in range(3):
            if R.random()<.18: continue
            place(chair,XA+1.6+i*1.1+R.normal()*.06,a+3.4+j*1.1+R.normal()*.06,np.pi+R.normal()*.2,(.36,.36,.8),c=(0,0,0),b=0)
    [place(mstand,XA+3.6+k*.75,a+1.75+R.normal()*.1,np.pi+R.normal()*.3) for k in range(3)]; place(shelf,XA+3.2,b-.21,np.pi,(1.5,.30,1.1),w=1.5,h=1.1,n=3,seed=8,fill=.8); lk('music',5.6,.34,a,0); lk('music',5.62,7.62,a,np.pi); place(speaker,XA+4.75,a+.30,0,(.44,.34,.7)); spot('curse','music',XA+3.2,1.12,b-.22); MAP['organ']=[round(XA+1.95,2),FL+.8,round(a+1.25,2)]; spot('throw','music',XA+1.9,.95,a+1.2)
def f_class(a,b):
    place(bboard,XA+3,a+.05,0,ch=1); place(podium,XA+2.2,a+1.15,0,(1.0,.56,.98)); hide('class','교탁',XA+2.2,a+1.15,0)
    for i in range(4):
        for j in range(3):
            if R.random()<.16: continue
            x,z=XA+1.45+i*1.15+R.normal()*.05,a+2.75+j*1.42+R.normal()*.06; q=R.normal()*.12; place(desk,x,z,q+np.pi,(.62,.42,.72),c=(0,0,0),b=0); R.random()<.8 and place(chair,x+R.normal()*.06,z+.48,np.pi+R.normal()*.3,None,c=(0,0,0),b=0); spot('throw','class',x,.72,z) if R.random()<.3 else None
    lk('class',5.6,.34,a,0); lk('class',5.62,b-a-.38,a,np.pi); place(shelf,XA+3.4,b-.21,np.pi,(1.8,.30,.95),w=1.8,h=.95,n=2,seed=2); globe((XA+2.9,.95,b-.22)); [card('paper',i,(XA+2.2+k*.42,1.7,b-.056),.32,.32,np.array([[-1,0,0],[0,0,-1],[0,-1,0]],float)@ry(R.normal()*.06),.05,div=4,seed=60+k) for k,i in enumerate((0,1,4,3,2,8))]; spot('curse','class',XA+2.2,.98,a+1.12)
def f_lib(a,b):
    for v in(2.45,4.05,5.65):
        for u in(1.95,3.45): place(shelf,XA+u,a+v-.155,np.pi,None,w=1.45,seed=int(u*10+v*3)); place(shelf,XA+u,a+v+.155,0,None,w=1.45,seed=int(u*11+v*5))
        col(FI,XA+1.22,a+v-.31,XA+4.18,a+v+.31,1.95)
    [place(shelf,XA+u,b-.21,np.pi,(1.45,.30,1.9),w=1.45,seed=int(u*9)) for u in(2.3,3.8)]; place(ltable,XA+5.25,a+3.6,PIh,(1.9,.74,.72)); [place(chair,XA+5.25-.62,a+3.6+q,-PIh+np.pi+R.normal()*.3,None,c=(0,0,0),b=0) for q in(-.45,.5)]; place(tdesk,XA+3.2,a+.75,0,(1.2,.66,.75),seed=12); lk('lib',5.6,.34,a,0); spot('curse','lib',XA+5.25,.72,a+3.4); [spot('throw','lib',XA+5.2,.73,a+q) for q in(3.1,4.1)]; hide('lib','책상',XA+3.2,a+.75,np.pi)
def f_cast(a,b):
    place(console,XA+5.15,(a+b)/2+.1,-PIh,(1.7,.72,.9)); place(ochair,XA+4.35,(a+b)/2,1.7); place(speaker,XA+5.65,a+.38,-.3,(.44,.34,.7)); place(shelf,XA+3.0,b-.21,np.pi,(1.4,.30,1.9),w=1.4,seed=14,fill=.7); lk('cast',2.05,.34,a,0); box('board',(1.6,.9,.012),(XA+3.7,1.6,a+.058),bev=.002,col=(.20,.18,.15)); [box('board',(.14,.9,.02),(XA+2.98+k*.24,1.6,a+.07),bev=.004,col=(.26,.23,.18)) for k in range(7)]; spot('brk','cast',XA+4.4,1.5,b-.055,np.pi); spot('curse','cast',XA+5.0,.76,(a+b)/2+.75); spot('throw','cast',XA+3.0,1.95,b-.22)
def f_store(a,b):
    place(shelf,XA+3.9,a+.21,0,(1.6,.30,1.9),w=1.6,seed=21,fill=.6); [place(crate,XA+u,b-v,y_,(.62,.47,h) if h else None,y=yy) for u,v,y_,yy,h in((2.2,.35,.05,0,.85),(2.25,.36,-.12,.43,0),(2.95,.36,.1,0,.45))]; place(drape,XA+4.35,b-.55,0,(.5,.5,1.7),seed=2); place(drape,XA+5.35,b-1.35,0,(.5,.5,1.7),seed=5); place(stackchairs,XA+5.5,a+1.05,-PIh,(.5,.5,1.2)); lk('store',2.05,.34,a,0); globe((XA+2.95,.43,b-.36)); sgn(5,(XA+5.3,1.6,a+.056),[0,0,1],[1,0,0],[0,1,0],.62,.80); spot('curse','store',XA+2.75,.445,b-.40); spot('throw','store',XA+3.9,1.92,a+.2)
FURN=dict(sci=f_sci,staff=f_staff,hall=f_hall,nurse=f_nurse,wc1=wc('wc1'),wc2=wc('wc2'),cafe=f_cafe,music=f_music,**{'class':f_class},lib=f_lib,cast=f_cast,store=f_store)
def stairs(f,id_,za,zb):
    mid=(za+zb)/2; n=11; rh=FL/2/n; tr=(SX1-SX0)/n; c=(.80,.74,.66); top=FL if not f else H
    if not f: MAP['stairs'].append(dict(id=id_,z0=round(za,3),z1=round(zb,3),mid=round(mid,3)))
    for z,nn in((za,1),(zb,-1)): wallz(z,nn,XA,XB,0,top,za*.3); col(f,XA-.1,z,XB+.2,z-nn*.10)
    # 앞마당 바닥
    [quad('floor',[[XA,0,z0],[SX0,0,z0],[SX0,0,z1],[XA,0,z1]],[0,1,0],[[z0/.83,XA/2],[z0/.83,SX0/2],[z1/.83,SX0/2],[z1/.83,XA/2]],(.90,.86,.80)) for z0,z1 in((za,mid),(mid,zb))]
    if not f:
        for lane,(z0,z1) in enumerate(((za+.02,mid-.03),(mid+.03,zb-.02))):
            for k in range(n):
                xk=SX0+tr*k if lane==0 else SX1-tr*(k+1); y=rh*(k+1)+(FL/2 if lane else 0); s=1 if lane==0 else -1
                box('trim',(tr+.03,.032,z1-z0),(xk+tr/2-s*.015,y-.016,(z0+z1)/2),bev=.006,col=np.array(c)*R.uniform(.85,1.1),skip='y-'); box('trim',(.018,rh,z1-z0),(xk+(0 if s>0 else tr)+s*.009,y-rh/2-.016,(z0+z1)/2),bev=0,col=np.array(c)*.75)
        xm=(SX1+XB)/2; [quad('floor',[[SX1-.0,FL/2,z0],[XB,FL/2,z0],[XB,FL/2,z1],[SX1-.0,FL/2,z1]],[0,1,0],[[z0/.83,0],[z0/.83,.85],[z1/.83,.85],[z1/.83,0]],(.90,.86,.80)) for z0,z1 in((za,mid),(mid,zb))]
        for k in range(n):      # 두 계단 사이 벽 : 위 계단 밑을 모두 막는다
            x0,x1_=SX0+tr*k,SX0+tr*(k+1); yt=FL-rh*k-.0; quad('wall',[[x0,0,mid-.03],[x1_,0,mid-.03],[x1_,yt,mid-.03],[x0,yt,mid-.03]],[0,0,-1],[[x/5.8,(FL-y)/FL] for x,y in((x0,0),(x1_,0),(x1_,yt),(x0,yt))]); quad('trim',[[x0,yt-rh,mid+.03],[x1_,yt-rh,mid+.03],[x1_,yt,mid+.03],[x0,yt,mid+.03]],[0,0,1],[[x0,0],[x1_,0],[x1_,.15],[x0,.15]],c); box('trim',(tr+.002,.03,.075),((x0+x1_)/2,yt+.012,mid),bev=0,col=c)
        quad('wall',[[SX0,0,mid-.03],[SX0,0,zb],[SX0,FL,zb],[SX0,FL,mid-.03]],[-1,0,0],[wuv(mid,0),wuv(zb,0),wuv(zb,H),wuv(mid,H)]); quad('trim',[[SX1,0,za],[SX1,0,zb],[SX1,FL/2-.02,zb],[SX1,FL/2-.02,za]],[-1,0,0],[[0,0],[3,0],[3,1.6],[0,1.6]],c)
        # 1층 앞마당 천장과 2층 바닥 두께
        [quad('ceil',[[XA,H,z0],[SX0,H,z0],[SX0,H,z1],[XA,H,z1]],[0,-1,0],[[0,z0],[.7,z0],[.7,z1],[0,z1]],(.9,.9,.88)) for z0,z1 in((za,zb),)]; quad('wall',[[SX0,H,za],[SX0,H,mid],[SX0,FL,mid],[SX0,FL,za]],[1,0,0],[wuv(za,2.2),wuv(mid,2.2),wuv(mid,H),wuv(za,H)])
        wall(XB,-1,za,zb,0,FL,2); shelfz=mid+.4; lamp(0,ry(PIh),(1.9,H-.05,mid),(1,0)); place(crate,XA+.42,zb-.34,.1,(.6,.45,.45)); crd=(XA+.42,zb-.34); sgn(2,(XA+.75 if 0 else 1.95,1.9,za+.006),[0,0,1],[1,0,0],[0,1,0],.40,.12,(.01,.755,.99,.994)); MAP['lamps'].append(dict(r=id_,f=0,x=1.9,z0=round(mid,2),z1=round(mid,2)))
    else:
        wall(XB,-1,za,mid-.6,0,H,2); wall(XB,-1,mid+.6,zb,0,H,2); wall(XB,-1,mid-.6,mid+.6,0,.35,2); wall(XB,-1,mid-.6,mid+.6,1.85,H,2); reveal(XB,-1,mid-.6,mid+.6,.35,1.85,2); [sash(XB+.045,mid+s*.29,1.10,.60,1.46,3,2,panes={(0,1):2 if s>0 else 0,(1,2):1}) for s in(-1,1)]; box('trim',(.22,.035,1.3),(XB+.06,.36,mid),bev=.006); quad('night',[[XB+5,-5.2,za-4],[XB+5,-5.2,zb+4],[XB+5,8,zb+4],[XB+5,8,za-4]],[-1,0,0],[[.4,1],[.7,1],[.7,0],[.4,0]],lm=False)
        [quad('ceil',[[x0,H,za],[x1_,H,za],[x1_,H,zb],[x0,H,zb]],[0,-1,0],[[x0/1.2,za/2.4],[x1_/1.2,za/2.4],[x1_/1.2,zb/2.4],[x0/1.2,zb/2.4]],(.92,.92,.90)) for x0,x1_ in((XA,XA+3),(XA+3,XB))]; lamp(0,ry(PIh),(4.6,H-.05,mid),(1,1)); MAP['lamps'].append(dict(r=id_,f=1,x=4.6,z0=round(mid,2),z1=round(mid,2)))
        # 난간
        hr=lambda x:FL-(x-SX0)/(SX1-SX0)*FL/2-FL
        P=[(SX0,mid),(SX0,za+.02)]; [box('trim',(.035,.86,.035),(SX0+.02,.43,z),bev=.004,col=c) for z in np.linspace(za+.10,mid-.05,9)]; box('trim',(.07,.05,mid-za-.02),(SX0+.02,.89,(za+mid)/2),bev=.012,col=c); box('trim',(.10,1.05,.10),(SX0+.02,.52,mid),bev=.01,col=c)
        for k in range(11): x=SX0+tr*(k+.5); y=hr(x)-.02; box('trim',(.03,.86,.03),(x,y+.43,mid),bev=.003,col=c)
        sl=np.arctan2(FL/2,SX1-SX0); xm=(SX0+SX1)/2; box('trim',(np.hypot(FL/2,SX1-SX0)+.05,.05,.07),(xm,hr(xm)+.88,mid),rz(-sl),.012,c); box('trim',(.10,1.10,.10),(SX1+.05,-FL/2+.54,mid),bev=.01,col=c)
if __name__=='__main__':
    lite='lite' if kit.LB else ''
    for f in(0,1):
        kit.M.clear(); kit.PATCH.clear(); OY=f*FL; FI=f; MAP['rooms'].append(dict(id=f'c{f+1}',name=f'{f+1}층 복도',f=f,x0=X0,x1=X1,z0=Z0,z1=-Z0,st=False)); corridor(f); cwall(f)
        for r_ in RM[f]: room(f,*r_)
        for sw_ in [(-11.4 if 0 else -8.6 if f else -8.6)]: box('metal',(.018,.115,.075),(X1-.009,1.28,-8.6),bev=.004,col=(1.1,1.08,.98)); box('board',(.012,.03,.018),(X1-.022,1.28,-8.6),rz(.25),.002,(.5,.48,.42)); MAP['sw'].append(dict(r=f'c{f+1}',f=f,x=round(X1-.05,3),y=1.28,z=-8.6))
        finish(f'f{f+1}')
    if not lite: json.dump(MAP,open('map.json','w'),ensure_ascii=False,separators=(',',':'))
