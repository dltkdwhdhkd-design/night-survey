# 얼굴·몸 정밀 조각. 그림과 UV 는 조각 전 위치(P0)를 쓰고, 여기서 나온 변위만 더한다 (단위 dm)
import numpy as np
from scipy.spatial import cKDTree as KD
nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def cr(pts,n=14):          # 부드러운 곡선
    p=np.array(pts,float); q=np.r_[2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]]; o=[]
    for i in range(1,len(q)-2):
        t=np.linspace(0,1,n,endpoint=False)[:,None]; a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.r_[np.concatenate(o),p[-1:]]
class Surf:                # 정면·옆에서 곡선을 살갗에 붙인다
    def __init__(s,P,N): s.P=P;s.N=N; k=(N[:,2]>.12)&(P[:,2]>.75); s.f=np.where(k)[0]; s.kf=KD(P[s.f][:,:2]); s.k=KD(P)
    def front(s,xy):
        xy=np.array(xy,float); d,i=s.kf.query(xy,k=12); z=s.P[s.f][i][...,2]; w=1/(d+.004)**2; zm=z.max(1,keepdims=True); w=w*(z>zm-.09); z=(z*w).sum(1)/w.sum(1); p=np.c_[xy,z]; _,j=s.k.query(p); return p,s.N[j]
    def snap(s,p):
        p=np.array(p,float); d,i=s.k.query(p,k=8); w=1/(d+.01)**2; w/=w.sum(1,keepdims=True); return (s.P[i]*w[...,None]).sum(1),nrm((s.N[i]*w[...,None]).sum(1))
class Lines:               # 선 묶음 : 가까운 선까지의 거리와 어느 쪽인지
    def __init__(s): s.p=[];s.t=[];s.n=[];s.a=[]
    def add(s,c,n,*at,taper=.5):
        c=np.array(c); t=nrm(np.gradient(c,axis=0)); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u/=u[-1]+1e-9; e=np.sin(np.pi*np.clip(u*.94+.03,0,1))**taper; s.p.append(c);s.t.append(t);s.n.append(n);s.a.append(np.c_[e,np.tile(at,(len(c),1))])
    def q(s,P,r):
        p,t,n,a=(np.concatenate(x) for x in(s.p,s.t,s.n,s.a)); d,i=KD(p).query(P,distance_upper_bound=r,workers=-1); ok=np.isfinite(d); i=np.where(ok,i,0); v=P-p[i]; v=v-t[i]*(v*t[i]).sum(1)[:,None]; sd=(v*np.cross(n[i],t[i])).sum(1); return np.where(ok,np.linalg.norm(v,axis=1),9.),sd,a[i],ok
def jit(r,xy,k): xy=np.array(xy,float); return xy+r.normal(size=xy.shape)*k
def face_lines(S,E,r,scale=1.):
    """주름 목록. (이름, 곡선, 깊이, 너비, 안쪽 둔덕, 바깥 둔덕). E: 눈높이"""
    L=[]
    def sym(nm,xy,*a,j=.008,side=(1,-1),tp=.5):
        for s in side: q=jit(r,xy,j)*[s,1]; q[:,1]+=E; c=cr(q); L.append((nm,c,np.array(a)*r.uniform(.85,1.18),s,tp))
    def mid(nm,xy,*a,j=.008,tp=.5): q=jit(r,xy,j); q[:,1]+=E; L.append((nm,cr(q),np.array(a),1,tp))
    # 깊이, 너비, 위(+)쪽 둔덕, 아래쪽 둔덕
    sym('lidfold',[(.130,.045),(.20,.128),(.31,.158),(.42,.122),(.505,.035),(.545,-.03)],.030,.020,.020,.004)
    sym('lidfold2',[(.15,.105),(.22,.188),(.33,.218),(.45,.175),(.54,.085)],.014,.022,.010,.003)
    sym('bag1',[(.150,-.085),(.21,-.148),(.31,-.172),(.41,-.145),(.49,-.075)],.016,.016,.012,.004)
    sym('bag2',[(.135,-.105),(.19,-.205),(.29,-.262),(.40,-.250),(.50,-.170),(.55,-.10)],.026,.024,.022,.004)
    sym('trough',[(.125,-.07),(.155,-.17),(.23,-.275),(.33,-.345),(.43,-.375)],.026,.040,.006,.008)
    for a,b in(((.53,.0),(.66,.075)),((.54,-.03),(.68,-.005)),((.53,-.06),(.665,-.09)),((.51,-.095),(.62,-.17))): m=((a[0]+b[0])/2,(a[1]+b[1])/2+.006); sym('crow',[a,m,b],.006,.012,.003,.003,tp=.7)
    sym('glab',[(.045,.100),(.062,.19),(.052,.30),(.070,.38)],.010,.022,.005,.006)
    mid('nasion',[(-.085,.055),(0,.040),(.085,.055)],.010,.022,.006,.002); mid('nasion2',[(-.070,.005),(0,-.012),(.070,.005)],.006,.016,.003,.002)
    for k,(y,am) in enumerate(((.40,.85),(.505,1.),(.615,.9),(.725,.65),(.83,.4))): mid('fore',[(-.60,y-.09),(-.42,y-.035),(-.22,y+.045),(-.08,y+.015),(0,y-.004),(.08,y+.02),(.22,y+.055),(.42,y-.03),(.60,y-.10)],.0062*am,.022,.0036*am,.003*am,j=.011)
    sym('alar',[(.080,-.295),(.112,-.335),(.140,-.395),(.134,-.450),(.098,-.478)],.022,.015,.003,.010)
    sym('naso',[(.125,-.335),(.178,-.405),(.232,-.50),(.285,-.62),(.318,-.735),(.325,-.85)],.027,.030,.003,.024,tp=.45)
    sym('naso2',[(.27,-.48),(.335,-.60),(.375,-.73),(.385,-.86)],.015,.026,.004,.012)
    sym('marion',[(.262,-.742),(.288,-.82),(.285,-.92),(.250,-1.01)],.013,.022,.003,.008)
    mid('mento',[(-.175,-.845),(-.10,-.885),(0,-.900),(.10,-.885),(.175,-.845)],.020,.032,.006,.012)
    for k in range(5): x=.44+.055*k; sym('cheek',[(x+.02,-.30-.02*k),(x+.012,-.46),(x-.03,-.62),(x-.085,-.78)],.013,.020,.007,.007,j=.013)
    return L
def bumps(P,c,s,ax=None):
    q=P-np.asarray(c)
    if ax is not None: q=q@np.asarray(ax).T
    return np.exp(-((q/np.asarray(s))**2).sum(1))
def ridge(P,c,w,taper=.5,flat=None):      # 곡선을 따라가는 둔덕(0~1)
    k=KD(c); d,i=k.query(P,distance_upper_bound=w*3.2,workers=-1); ok=np.isfinite(d); u=np.where(ok,i,0)/(len(c)-1); return np.where(ok,np.exp(-(np.where(ok,d,0)/w)**2),0)*np.sin(np.pi*np.clip(u*.94+.03,0,1))**taper
def vn(P,F):
    F=np.asarray(F); N=np.zeros_like(P); n=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]); [np.add.at(N,F[:,k],n) for k in range(4)]; return nrm(N)
def smoother(n,F):
    import scipy.sparse as sp
    F=np.asarray(F); a=np.concatenate([F[:,k] for k in range(4)]); b=np.concatenate([F[:,(k+1)%4] for k in range(4)]); A=sp.coo_matrix((np.ones(len(a)*2),(np.r_[a,b],np.r_[b,a])),(n,n)).tocsr(); A.data[:]=1; return sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def sculpt(P,F,E,B,it=8):       # 자국 메우기 → 법선 다시 → 세부 조각
    A=smoother(len(P),F); D0=undent(P,E); P1=P+D0
    k=(sst(E-1.0,E-.8,P[:,1])*sst(E+.95,E+.6,P[:,1])*sst(.33,.42,abs(P[:,0]))*sst(1.72,1.6,P[:,2])*sst(.80,.95,P[:,2]))[:,None]
    for _ in range(it*4): P1=P1*(1-.6*k)+(A@P1)*.6*k           # 옆얼굴을 고르게
    N=vn(P1,F)
    for _ in range(it): N=nrm(N+A@N)
    D=sculpt2(P1,N,E,B); y=P1[:,1]-E; x=abs(P1[:,0]); z=P1[:,2]
    ks=(sst(-1.05,-.9,y)*sst(-.20,-.30,y)*sst(.40,.50,x)*sst(1.66,1.56,z)*sst(.70,.85,z))[:,None]; kn=(sst(-1.05,-1.2,y)*sst(-1.80,-1.62,y))[:,None]
    for i in range(26): D=D*(1-.55*ks)+(A@D)*.55*ks; D=D if i>5 else D*(1-.5*kn)+(A@D)*.5*kn
    D=.5*D+.5*(A@D); return P1+D-P
def undent(P,E):
    D=np.zeros_like(P); m0=9.885
    for s in(1,-1): c=[s*.45,m0+.20,1.45]; D[:,0]+=s*.070*bumps(P,c,(.20,.21,.3)); D[:,2]+=.046*bumps(P,c,(.17,.21,.3)); D[:,0]+=s*.080*bumps(P,[s*.66,E+.22,1.1],(.2,.2,.35))
    return D
def sculpt2(P,N,E,B,seed=5):
    r=np.random.default_rng(seed); S=Surf(P,N); D=np.zeros_like(P); h=np.zeros(len(P)); y=P[:,1]-E; x=P[:,0]; z=P[:,2]; hd=sst(-1.55,-1.25,y); F=hd*sst(1.02,.72,y)*sst(.55,.85,z); m0=9.885
    # 1. 어색하게 눌린 자국을 메우고 뼈 모양으로 다시
    for s in(1,-1):
        a=.94 if s>0 else 1.0
        X=s*x; fr=lambda xy:S.front(cr(np.array(xy)*[s,1]+[0,E]))[0]; sn=lambda q:S.snap(cr(np.array(q)*[s,1,1]+[0,E,0]))[0]
        # 눈구멍 뼈 : 눈썹뼈에서 바깥테, 광대 아래테까지
        h+=.019*ridge(P,fr([(.115,.135),(.20,.235),(.34,.292),(.48,.262),(.575,.150)]),.062,.35); h+=.020*ridge(P,sn([(.565,.16,1.55),(.615,.02,1.50),(.605,-.14,1.52)]),.050,.4)
        h+=.026*ridge(P,fr([(.60,-.13),(.52,-.285),(.40,-.365),(.27,-.345)]),.060,.4)
        h-=.040*ridge(P,fr([(.145,.075),(.23,.175),(.35,.198),(.47,.145)]),.042,.4)          # 윗눈꺼풀 위 골
        D[:,2]-=.040*bumps(P,[s*.150,E+.055,1.70],(.055,.075,.2))                             # 눈머리 깊은 곳
        # 광대에서 귀로 가는 활 뼈와 그 아래 꺼짐
        zy=sn([(.40,-.300,1.68),(.55,-.235,1.55),(.66,-.215,1.35),(.71,-.19,1.10),(.72,-.16,.88)]); h+=.046*ridge(P,zy,.085,.35)
        hol=sn([(.70,-.40,.98),(.645,-.46,1.20),(.545,-.545,1.38),(.435,-.655,1.50),(.375,-.77,1.58)]); h-=.082*a*ridge(P,hol,.125,.45); h-=.018*ridge(P,hol,.070,.6)
        # 관자놀이 : 넓고 얕게, 앞쪽에 뼈 능선
        D[:,0]-=s*.034*bumps(P,[s*.68,E+.24,1.22],(.25,.30,.26)); h+=.009*ridge(P,sn([(.600,.17,1.50),(.625,.34,1.44),(.62,.55,1.32),(.58,.75,1.15)]),.045,.5)
        # 씹는 힘줄, 턱선
        for q,am in(((.60,-.36,1.28),.020),((.655,-.36,1.10),.026),((.68,-.36,.95),.018)): h+=.55*am*ridge(P,sn([q,(q[0]-.035,-.58,q[2]-.03),(q[0]-.10,-.80,q[2]-.08)]),.036,.6)
        jl=sn([(.10,-1.085,1.62),(.25,-1.05,1.50),(.40,-.97,1.28),(.53,-.86,1.03),(.61,-.68,.82),(.655,-.50,.72)]); h+=.030*ridge(P,jl,.075,.35); h-=.050*ridge(P,jl+[0,-.135,-.07],.085,.4)
        # 코 : 콧등 뼈, 옆면, 콧방울
        D[:,0]-=s*.012*bumps(P,[s*.075,E-.20,1.86],(.05,.13,.10)); h-=.020*ridge(P,fr([(.095,-.06),(.108,-.17),(.112,-.27)]),.034,.5)
        ala=S.front(np.array([[s*.098,E-.415]]))[0][0]; D[:,0]+=s*.013*bumps(P,ala,(.052,.058,.12)); D[:,2]+=.010*bumps(P,ala,(.045,.050,.12))
        nos=S.front(np.array([[s*.047,E-.468]]))[0][0]; q=bumps(P,nos+[0,-.004,.0],(.026,.017,.10)); D[:,1]+=.050*q; D[:,2]-=.035*q
        # 인중 기둥, 입가 웅덩이, 입꼬리
        h+=.007*ridge(P,fr([(.036,-.512),(.041,-.565),(.050,-.622)]),.018,.5); h+=.012*bumps(P,S.front([[s*.315,E-.765]])[0][0],(.04,.07,.09))
        # 볼 앞쪽 처진 살
        h+=.018*ridge(P,fr([(.30,-.42),(.355,-.56),(.40,-.70),(.40,-.86)]),.050,.6)
        # 입술 : 가장자리 선과 도톰한 살
        h+=.009*ridge(P,fr([(.0,-.654),(.045,-.632),(.12,-.662),(.20,-.700),(.252,-.724)]),.0165,.2); h+=.009*ridge(P,fr([(.0,-.690),(.08,-.683),(.17,-.703),(.225,-.718)]),.026,.25)
        h+=.016*ridge(P,fr([(.0,-.776),(.08,-.772),(.16,-.755),(.22,-.735)]),.030,.25); h-=.012*ridge(P,fr([(.0,-.828),(.10,-.818),(.18,-.782)]),.018,.3)
        # 목 : 굵은 힘줄, 안쪽 골
        for q,am,wd in(([(.60,-.62,.42),(.50,-1.00,.62),(.36,-1.38,.80),(.23,-1.70,.93),(.15,-1.93,1.02)],.056,.072),([(.60,-.75,.28),(.62,-1.15,.36),(.66,-1.55,.45),(.70,-1.82,.55)],.034,.070)): c=sn(q); h+=am*ridge(P,c,wd,.35); h-=.024*ridge(P,c+[-s*.105,0,.02],.055,.4)
        for x0,am in((.10,.024),(.19,.020),(.29,.014)): h+=am*ridge(P,sn([(x0*.9+.02,-1.18,1.25),(x0,-1.45,1.0),(x0*1.15,-1.75,.95),(x0*1.5,-1.98,1.0)]),.024,.5)
    h-=.008*ridge(P,S.front(cr(np.array([(0,-.505),(0,-.56),(0,-.618)])+[0,E]))[0],.017,.4)
    D[:,2]+=.030*bumps(P,[0,E-.155,1.88],(.045,.060,.14)); D[:,2]-=.020*bumps(P,[0,E+.01,1.83],(.07,.05,.14))     # 콧등 뼈마디
    tip=S.front([[0,E-.392]])[0][0]; D[:,1]-=.016*bumps(P,tip,(.07,.05,.10)); D[:,0]+=np.sign(x)*.012*bumps(P,tip,(.045,.05,.08))*np.minimum(abs(x)/.02,1)
    h+=.036*bumps(P,S.front([[0,E-1.005]])[0][0],(.115,.080,.14)); h-=.008*bumps(P,S.front([[0,E-1.0]])[0][0],(.016,.050,.14)); h+=.012*(bumps(P,S.front([[.07,E-.985]])[0][0],(.04,.04,.1))+bumps(P,S.front([[-.07,E-.985]])[0][0],(.04,.04,.1)))
    for s in(1,-1): D[:,0]-=s*.032*bumps(P,[s*.26,E-1.02,1.5],(.16,.16,.35))
    for s in(1,-1): h+=.030*bumps(P,S.front([[s*.24,E+.56]])[0][0],(.17,.14,.3))                 # 이마 뼈
    D[:,2]-=.034*np.exp(-((x/.30)**2+((y+.66)/.20)**2)**1.3)*F      # 주둥이처럼 나오지 않게
    # 목 앞 : 울대와 숨통 마디
    nk=(z>.5)*sst(.20,.05,abs(x)); ty=P[:,1]; D[:,2]+=nk*(.085*np.exp(-((ty-(E-1.44))/.075)**2)*np.exp(-(x/.085)**2)+.034*np.exp(-((ty-(E-1.62))/.05)**2)*np.exp(-(x/.10)**2)); D[:,2]+=nk*.030*np.exp(-(x/.095)**2)*sst(E-2.05,E-1.9,ty)*sst(E-1.62,E-1.72,ty)*np.maximum(np.sin((ty-E)*2*np.pi/.085),-.35); D[:,2]-=.045*bumps(P,[0,E-2.02,1.02],(.13,.10,.22))
    for y_ in(-1.30,-1.56,-1.80): c=S.snap(cr([(-.52,E+y_+.10,.75),(-.26,E+y_+.02,.98),(0,E+y_-.02,1.0),(.26,E+y_+.02,.98),(.52,E+y_+.09,.75)]))[0]; h-=.013*ridge(P,c,.018,.6); h+=.006*ridge(P,c+[0,.03,0],.02,.6)
    # 2. 주름
    G={}
    for nm,c2,a,s,tp in face_lines(S,E,r): G.setdefault(nm,Lines()); c,n=S.front(c2); G[nm].add(c,n,*a,s*(1 if c2[-1,0]>c2[0,0] else -1),taper=tp)
    for nm,l in G.items():
        d,sd,a,ok=l.q(P,.20); e,dp,w,u1,u2,sg=a.T; w=np.maximum(w,.016); t=sd/w; up=np.where((sd*sg if nm not in('fore',) else sd)>0,u1,u2); h+=ok*e*(-dp*np.exp(-np.abs(d/w)**1.45)+up*np.exp(-((d/w-1.9)/1.0)**2))
    for s in(1,-1): c=S.front([[s*.250,E-.724]])[0][0]; k=1-.97*np.exp(-(np.linalg.norm((P-c)*[1,1,.5],axis=1)/.058)**4); h*=k; D*=k[:,None]
    # 3. 몸
    bd=sst(E-1.75,E-2.0,P[:,1])
    for s in(1,-1):
        sn=lambda q:S.snap(cr(np.array(q)*[s,1,1]))[0]; cl=sn([(.20,8.62,1.02),(.40,8.665,1.05),(.72,8.74,.92),(1.05,8.86,.70),(1.38,8.90,.55)]); h+=.088*ridge(P,cl,.075,.3); h-=.085*ridge(P,cl+[0,.17,-.04],.10,.35); h-=.030*ridge(P,cl+[0,-.15,.02],.075,.4)
        for k in range(9): y1=8.34-.300*k; c=sn([(.11,y1+.015,1.2),(.42,y1-.035,1.22),(.82,y1-.01,1.05),(1.15,y1+.11,.75),(1.35,y1+.26,.35)]); h+=.040*ridge(P,c,.066,.35); h-=.030*ridge(P,c+[0,-.150,0],.055,.4); h+=.020*bumps(P,c[2],(.05,.05,.1))
        # 날개뼈, 어깨 끝
        h+=.055*ridge(P,sn([(.42,8.15,-.35),(.95,8.42,-.42),(1.45,8.72,-.12)]),.075,.4); h+=.050*ridge(P,sn([(.42,8.10,-.35),(.46,7.55,-.42),(.62,7.05,-.45)]),.075,.4); h+=.035*bumps(P,S.snap([[s*1.62,8.78,.15]])[0][0],(.14,.12,.16))
    h-=.030*ridge(P,S.snap(cr([(0,8.42,1.15),(0,7.9,1.2),(0,7.2,1.25)]))[0],.055,.3)
    for k in range(19): h+=.042*bumps(P,S.snap([[0,9.35-.27*k,-.2 if k>3 else .0]])[0][0],(.060,.070,.10))       # 등뼈 마디
    # 4. 팔·손·발
    for sd,s in(('L',1),('R',-1)):
        b=lambda n:B[f'{n}.{sd}']['head']; t=lambda n:B[f'{n}.{sd}']['tail']; w,el=b('wrist'),b('lowerarm01'); kn=[b(f'finger{f}-1') for f in range(1,6)]
        ax=nrm(w-el); up=nrm(np.cross(nrm(kn[2]-w),kn[4]-kn[1])); up=up if up[1]>0 else -up; sdv=nrm(np.cross(ax,up)); arm=bumps(P,(w+el)/2,(3,3,3))
        for o,am in((-.10,.018),(-.035,.024),(.035,.022),(.10,.018)): c=S.snap(cr([w-ax*1.35+up*.28+sdv*o*2.0,w-ax*.7+up*.25+sdv*o*1.6,w-ax*.12+up*.20+sdv*o*1.2]))[0]; h+=am*ridge(P,c,.030,.5)
        for o,am in((-.05,.026),(.05,.026)): c=S.snap(cr([w-ax*1.1-up*.28+sdv*o*1.3,w-ax*.5-up*.22+sdv*o,w-ax*.02-up*.20+sdv*o]))[0]; h+=am*ridge(P,c,.026,.5)
        cu=max((w-ax*.06+sdv*q*.30+up*.10 for q in(1,-1)),key=lambda p:np.linalg.norm(p-kn[1])); h+=.055*bumps(P,S.snap([cu])[0][0],(.085,.085,.085)); h+=.060*bumps(P,S.snap([el-up*.35])[0][0],(.13,.13,.13))
        for f in range(1,5):
            a0,a1=w+up*.16,kn[f]+up*.14; side=nrm(np.cross(nrm(kn[f]-w),up)); c=S.snap(cr([a0*.92+a1*.08+side*0,a0*.45+a1*.55,a1]))[0]; h+=.036*ridge(P,c,.030,.45); h+=.026*bumps(P,c[-1],(.075,.06,.075))
            if f<4: a2=kn[f+1]+up*.14; c=S.snap(cr([a0*.45+(a1+a2)/2*.55,a0*.2+(a1+a2)/2*.8,(a1+a2)/2]))[0]; h-=.034*ridge(P,c-up*.02,.036,.5)
        for f in range(1,6):
            j=[b(f'finger{f}-{q}') for q in(1,2,3)]+[t(f'finger{f}-3')]; fa=nrm(j[3]-j[0]); fu=nrm(up-fa*(up@fa)); 
            for q in(1,2): c=S.snap([j[q]+fu*.09])[0][0]; h+=.017*bumps(P,c,(.05,.05,.05)); sd_=nrm(np.cross(fa,fu)); 
            for q in(1,2):
                for o in(-.028,0,.028): c=S.snap(np.array([j[q]+fa*o+fu*.09*np.cos(k)+sd_*.09*np.sin(k) for k in np.linspace(-1.1,1.1,9)]))[0]; h-=.0085*ridge(P,c,.010,.5)
        # 손바닥 : 굵은 금 네 줄, 엄지 두덩, 마디 안쪽 금
        pal=lambda q:S.snap(np.array(q)-up*.30)[0]; mid=(w+kn[2])/2; ld=nrm(kn[2]-w); sg=np.sign((kn[1]-kn[4])@np.cross(ld,up)); la=np.cross(ld,up)*sg; ln_=np.linalg.norm(kn[2]-w); at=lambda u,v:w+ld*ln_*u+la*v
        for q in([(.88,-.36),(.80,-.16),(.80,.06),(.90,.20)],[(.72,.36),(.66,.14),(.54,-.10),(.44,-.32)],[(.74,.36),(.58,.16),(.36,.07),(.10,.06)],[(.70,.0),(.45,-.02),(.18,-.06)]): c=pal(cr([at(*p) for p in q])); h-=.024*ridge(P,c,.020,.5); h+=.007*ridge(P,c+ld*.035,.022,.5)
        h+=.030*bumps(P,pal([at(.32,.24)])[0],(.16,.12,.16)); h+=.020*bumps(P,pal([at(.35,-.26)])[0],(.12,.12,.18))
        for f in range(2,6):
            fa=nrm(b(f'finger{f}-3')-b(f'finger{f}-1')); fu=nrm(up-fa*(up@fa)); sd_=nrm(np.cross(fa,fu))
            for q in(1,2,3): c=S.snap(np.array([b(f'finger{f}-{q}')-fu*.09*np.cos(k)+sd_*.09*np.sin(k) for k in np.linspace(-1.1,1.1,9)]))[0]; h-=.013*ridge(P,c,.012,.5)
        ft=b('foot'); toe=[b(f'toe{f}-1') for f in range(1,6)]
        for f in range(5): c=S.snap(cr([ft+[0,.05,.35],ft*.55+toe[f]*.45+[0,.35,0],toe[f]+[0,.14,0]]))[0]; h+=.030*ridge(P,c,.034,.45)
        for o in(-1,1): h+=.065*bumps(P,S.snap([ft+[o*.40,.10,-.02]])[0][0],(.10,.11,.10))
        h-=.045*(ridge(P,S.snap(cr([ft+[-.22,.75,-.35],ft+[-.22,.25,-.40]]))[0],.09,.4)+ridge(P,S.snap(cr([ft+[.22,.75,-.35],ft+[.22,.25,-.40]]))[0],.09,.4))
    return D+N*h[:,None]
