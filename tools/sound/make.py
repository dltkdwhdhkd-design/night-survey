import sys,os,json,subprocess; from sy import *
import scipy.io.wavfile as wf
OUT='/home/claude/night-survey/sound'; os.makedirs(OUT,exist_ok=True); os.makedirs('wav',exist_ok=True); META=json.load(open('meta.json')) if os.path.exists('meta.json') else {}; want=sys.argv[1:]
HALL=ir(3.2,rg(1),3800,.02,14); FAR=ir(6.0,rg(2),1700,.05,6); ROOM=ir(1.1,rg(3),4200,.006,16,.5); OPEN=ir(2.4,rg(4),1500,.09,4,2.)
def save(name,x,db,group,label,loop=False,br=None):
    x=np.asarray(x); x=x-x.mean(0)
    if group=='음악':          # 폰·태블릿의 작은 스피커에서도 들리게 : 아주 낮은 소리를 덜고 배음을 보탠다
        n=len(x); P=int(2*SR); y=np.concatenate([x[-P:],x,x[:P]]); low=lp(y,130); hm=np.tanh(low/(np.sqrt((low**2).mean())+1e-9)*1.6); hm=bp(hm,150,900)*np.sqrt((low**2).mean()); y=y-.74*low+hm*1.5; x=y[P:P+n]
    elif name.startswith('step') or name=='heart' or name.startswith('door_slam'): low=lp(x,110); hm=np.tanh(low/(np.abs(low).max()+1e-9)*4)*np.abs(low).max(); x=x-.45*low+bp(hm,130,800)*1.3
    x=rms(x,db); 
    if np.abs(x).max()>.97: x=x/np.abs(x).max()*.97
    L=len(x)/SR
    if loop: p=int(.3*SR); x=np.concatenate([x[-p:],x,x[:p]])          # 앞뒤 여유를 붙여 어디서 이어도 끊기지 않게
    wf.write(f'wav/{name}.wav',SR,(x*32767).astype(np.int16)); br=br or ('128k' if x.ndim==2 else '72k'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'wav/{name}.wav','-c:a','libmp3lame','-b:a',br,f'{OUT}/{name}.mp3'],check=True); META[name]=dict(g=group,t=label,len=round(L,7),loop=loop); json.dump(META,open('meta.json','w'),ensure_ascii=False)
def S(name):
    def d(f):
        if not want or any(name.startswith(w) for w in want): f(); print(name,flush=True)
        return f
    return d
mono=lambda x:x if x.ndim==1 else x.mean(1)
# ───────────────── 음악
def drone(n,f,r,parts=9,beat=.12,b=1.):      # 이어지는 저음 : 주파수를 길이에 맞춰 맞물리게
    t=np.arange(n)/SR; D=n/SR; o=np.zeros((n,2)); q=lambda x:round(x*D)/D
    for k in range(1,parts+1):
        for c in(0,1):
            for u in(-1,1): o[:,c]+=np.sin(2*np.pi*q(f*k+u*beat*(1+.3*k)*(.7+.6*r.random()))*t+r.random()*6.28)*k**-1.25*slowl(n,.12,r,.25,1.)*b
    return o
def swell(d,r,f,noise_=.4,up=.75):           # 뒤집어 부풀어 오르는 쇳소리
    n=int(d*SR); t=T(d); o=np.zeros((n,2))
    for k in range(26):
        g=f*(1+k*.37+r.random()*.23); o+=np.sin(2*np.pi*g*t*(1+r.normal()*.0006)+r.random()*6.28)[:,None]*np.array([r.random(),r.random()])*(1+k)**-.7*slow(n,3,r,.2,1)[:,None]
    nz=bp(r.normal(size=(n,2)),f*2,f*9)*2.2*noise_; e=np.where(t<d*up,(t/(d*up))**2.6,np.exp(-(t-d*up)/(d*(1-up))*4.5)); return (o/3+nz)*e[:,None]
def flute(notes,r):       # 대금처럼 숨이 많고 크게 떠는 소리. (음, 길이)
    D=sum(q for _,q in notes)+.6; n=int(D*SR); f=np.zeros(n); a=np.zeros(n); i=0; last=notes[0][0]*.94
    for p,q in notes:
        m=int(q*SR); u=np.arange(m)/m; f[i:i+m]=last+(p-last)*np.clip(u*q/.16,0,1)**.6; vb=np.clip((u*q-.45)/.7,0,1)*np.sin(2*np.pi*np.cumsum(4.1+1.6*u)/SR)*.032; f[i:i+m]*=1+vb; a[i:i+m]=np.clip(u*q/.12,0,1)*(1-.45*u)*np.where(u>.9,(1-u)/.1,1)**.7; last=p; i+=m
    f[i:]=last; f*=1+.004*slow(n,9,r,-1,1); a=lp(a,9); ph=2*np.pi*np.cumsum(f)/SR; x=(np.sin(ph)+.42*np.sin(2*ph+.4)+.20*np.sin(3*ph)+.07*np.sin(4*ph))*a; br=reson(r.normal(size=n),f*1.0,np.full(n,9.),SR)*9+bp(r.normal(size=n),1800,5200)*.16; bz=np.tanh(x*2.6)*.10*np.clip(a-.5,0,1); return x*.55+br*a*.42+bz
@S('bgm_out')
def _():
    r=rg(11); D=72.; n=int(D*SR); o=drone(n,36.7,r,8,.10)*.50+drone(n,55.0,r,5,.16)*.20; w=np.stack([lp(np.fft.irfft(np.fft.rfft(r.normal(size=n))*0+np.fft.rfft(r.normal(size=n))),520) for _ in(0,1)],1)*slowl(n,.13,r,.05,1.)[:,None]*.55; o+=w
    for at,d,f in((6,11,210),(27,13,160),(49,12,247)): add(o,swell(d,r,f,.25),at,.16)
    dry=np.zeros((n,2)); A=220.
    add(dry,flute([(A*2,2.2),(A*2*6/5,.5),(A*2,1.0),(A*1.5,3.2)],r),14,.34,-.45); add(dry,flute([(A*2*4/3,1.6),(A*2*6/5,.7),(A*2,.6),(A*2*16/15,3.4)],r),37,.30,.4); add(dry,flute([(A*1.5,1.4),(A*2,3.6),(A*2*.945,2.6)],r),59,.30,-.1)
    for at in(3,24.5,45,66): add(dry,modes(5,[62,93.5,131,187,251],[1,.6,.35,.2,.12],[1.8,1.4,.9,.6,.4],r,.004)*env(int(5*SR),.012,3.5),at,.5)
    save('bgm_out',convl(o,FAR,.25,.9)+convl(dry,FAR,.95,.18),-21,'음악','건물 바깥 배경음악',True)
def reed(f,d,r):          # 낡은 풍금
    n=int(d*SR); t=T(d); o=0; dr=1+.0025*slow(n,1.6,r,-1,1)
    for u,g in((1,1.),(1.0045,.8),(2.003,.35)): ph=2*np.pi*np.cumsum(f*u*dr)/SR; o=o+g*sum(np.sin(k*ph+.3*k)*k**-.95*(1+.5*(k%2)) for k in range(1,14))
    e=np.minimum(1,t/.16)*np.minimum(1,(d-t)/.28); return (lp(o,1900,1)+bp(r.normal(size=n),500,3000)*.10)*e*.3
MEL=[(329.6,2),(392,1),(440,2),(392,1),(329.6,3),(293.7,2),(329.6,1),(261.6,3),(0,1.5),(329.6,2),(392,1),(523.3,2),(466.2,1),(392,2.6),(349.2,.9),(311.1,4)]
@S('bgm_in')
def _():
    r=rg(12); D=80.; n=int(D*SR); t=np.arange(n)/SR; o=drone(n,41.2,r,7,.07)*.55+drone(n,43.65,r,4,.09)*.22; hi=np.zeros((n,2))
    for k,f in enumerate((1975,2093,2217,2960,3136)): hi+=np.sin(2*np.pi*round(f*D)/D*t+k)[:,None]*slowl(n,.09,r,0,1)[:,None]**3*np.array([.5+.5*r.random(),.5+.5*r.random()])
    o+=hi*.035+np.stack([bp(r.normal(size=n),90,260) for _ in(0,1)],1)*slowl(n,.2,r,.05,.7)[:,None]*.35; dry=np.zeros((n,2)); at=9.
    for f,b in MEL:
        if f: add(dry,reed(f*.982,b*.92+.35,r),at,.17,-.35)
        at+=b*.92
    for at in(2,33.5,47,58.3,71): f=r.choice([32.7,34.6,38.9]); add(dry,modes(7,[f*k*(1+.0008*k*k) for k in range(1,15)],[k**-.8 for k in range(1,15)],[3.4/k**.6 for k in range(1,15)],r)*env(int(7*SR),.004,5.),at,.42,r.uniform(-.4,.4))
    for at,f,d in((22,330,9),(41,277,10),(63,392,9)): add(o,swell(d,r,f,.5),at,.13)
    for at in(29.2,52.4,75.6): x=np.concatenate([modes(.5,[f_ for f_ in(1480,2350,3890)],[1,.6,.4],[.06,.04,.03],r)*(1-.2*k) for k in range(3)]); add(dry,x,at,.05,.7)
    save('bgm_in',convl(o,HALL,.3,.85)+convl(dry,FAR,.80,.20),-21,'음악','복도 배경음악 (낡은 풍금)',True)
def strings(n,f,r,trem=0.,gl=None):         # 활로 긋는 소리 하나
    v=1+.0035*np.sin(2*np.pi*np.cumsum(5.2+slow(n,2,r,-.6,.6))/SR+r.random()*6)+.0016*slow(n,24,r,-1,1); ph=np.cumsum(f*(1 if gl is None else gl)*v)/SR+r.random(); s=2*(ph%1)-1; s=lp(s,4200,1); a=1.
    if trem: a=.35+.65*np.abs(np.sin(np.pi*np.cumsum(trem*(1+.12*slow(n,5,r,-1,1)))/SR+r.random()*3))**.7
    return (s*.5+bp(r.normal(size=n),1500,6500)*.045)*a
@S('bgm_tension')
def _():
    r=rg(13); D=36.; n=int(D*SR); o=np.zeros((n,2)); m=int((D+4)*SR)
    for k,f in enumerate((220,233.1,246.9,261.6,277.2,293.7,466.2,493.9,880,932.3)):
        x=strings(m,f*(1+r.normal()*.003),r,trem=r.uniform(8.5,11.5) if k%2 else 0,gl=1+.055*slow(m,.12,r,0,1)); x*=slow(m,.22,r,.10,1)*(.34 if k<6 else .17); x=loopx(x,4.); p=r.uniform(-.9,.9); add(o,x,0,.5,p)
    o+=drone(n,30.9,r,7,.2)*.45; bt=60/60.
    for k in range(int(D/bt)):
        for dt,g in((0,1.),(.27,.62)): t=T(.5); add(o,np.sin(2*np.pi*(44*t+7*(1-np.exp(-t*26))))*np.exp(-t*11)+lp(r.normal(size=len(t)),170)*np.exp(-t*22)*.8,k*bt+dt+r.normal()*.008,1.15*g)
    for at in(7,16.5,29): add(o,swell(6.5,r,520,.6),at,.12)
    save('bgm_tension',convl(o,HALL,.42,.75),-19,'음악','귀신이 가까울 때',True)
def buk(r,f=62,d=.9,g=1.): t=T(d); return (np.sin(2*np.pi*(f*t+f*.35*(1-np.exp(-t*24))/24*6))*np.exp(-t*6.5)+modes(d,[f*1.59,f*2.14,f*2.65,f*3.5],[.5,.36,.25,.14],[.10,.08,.06,.04],r)+lp(r.normal(size=len(t)),900)*np.exp(-t*60)*1.1)*g
def jing(r,f=118,d=6.): x=modes(d,[f*k for k in(1,1.51,2.03,2.74,3.41,4.2,5.13,6.3,7.7)],[1,.7,.8,.5,.45,.35,.3,.22,.16],[3.2,2.4,2.1,1.5,1.2,.9,.7,.5,.4],r,.004); t=T(d); return x*np.minimum(1,t/.03)*(1+.18*np.sin(2*np.pi*3.3*t))
def kkw(r,f=690): return modes(.45,[f*k for k in(1,1.47,2.09,2.56,3.4,4.6)],[1,.9,.8,.6,.5,.4],[.10,.09,.07,.05,.04,.03],r,.01)
@S('bgm_chase')
def _():
    r=rg(14); bp_=152; b=60/bp_; bars=20; D=bars*4*b; n=int(D*SR); o=np.zeros((n,2)); dr=np.zeros((n,2))
    pat=[1,0,.5,.7,0,.8,.5,0,1,.4,.5,.7,.9,.5,.7,.6]
    for bar in range(bars):
        for k,g in enumerate(pat):
            if bar%4==3 and k>7: g=.55+.05*(k-7)
            if g: add(dr,buk(r,58 if k%8==0 else 74 if k%2==0 else 92,.7,g),(bar*4+k/4)*b+r.normal()*.004,.62,r.uniform(-.3,.3))
        if bar%2==0: add(dr,jing(r),bar*4*b,.24)
        if bar%4>1:
            for k in range(16): r.random()<.55 and add(dr,kkw(r),(bar*4+k/4)*b,.06*r.uniform(.5,1.2),.6)
        root=[55,55,58.27,51.9][bar//2%4]
        for k in(0,1.5,3): d=.34; m=int(d*SR); x=sum(strings(m,root*q*(1+r.normal()*.004),r) for q in(1,1.06,2,2.12))*env(m,.008,.28,2.2); add(o,np.tanh(lp(x,1500)*1.8),(bar*4+k)*b,.42)
    m=int((D+3)*SR)
    for f in(622,659,698,740,1397,1480): add(o,loopx(strings(m,f,r,trem=13,gl=1+.10*slow(m,.55,r,-1,1))*slow(m,.5,r,.05,1),3.),0,.13,r.uniform(-1,1))
    for bar in(7,15,19): d=4*b; m=int(d*SR); x=sum(strings(m,f,r,gl=np.linspace(1,2.1,m)**1.2) for f in(311,330,415,440)); add(o,x*np.linspace(.1,1,m)**1.6,bar*4*b,.17)
    o+=drone(n,27.5,r,9,.3)*.35; save('bgm_chase',convl(o,ROOM,.35,.85)+convl(dr,HALL,.22,.95),-15.5,'음악','쫓아올 때',True)
# ───────────────── 바탕 소리
@S('amb_wind')
def _():
    r=rg(21); D=40.; n=int((D+4)*SR); o=np.zeros((n,2))
    for c in(0,1):
        z=r.normal(size=n); g=slow(n,.25,r,.1,1)**1.5; f=220+520*g+60*slow(n,2,r,-1,1); x=lp(z,340)*.9*g+reson(z,f,np.full(n,3.5),SR)*2.2*g+reson(z,f*2.35,np.full(n,14.),SR)*1.3*g**2; x+=bp(z,2600,7500)*.10*slow(n,.7,r,0,1)**3; o[:,c]=x
    save('amb_wind',loopx(o,4.),-24,'배경','바람 (바깥)',True)
@S('amb_room')
def _():
    r=rg(22); D=36.; n=int(D*SR); o=np.stack([lp(r.normal(size=n),150)*1.0+bp(r.normal(size=n),230,480)*.10*slowl(n,.4,r,.2,1) for _ in(0,1)],1); d=np.zeros((n,2))
    for k in range(9): f=r.uniform(900,1700); t=T(.16); add(d,np.sin(2*np.pi*(f*t+f*2.2*t*t))*np.exp(-t*34)*.9,r.random()*D,r.uniform(.12,.4),r.uniform(-.8,.8))        # 물방울
    for k in range(7): x=modes(.25,[r.uniform(180,420),r.uniform(500,900),r.uniform(1100,1900)],[1,.6,.3],[.05,.03,.02],r); add(d,x,r.random()*D,r.uniform(.2,.6),r.uniform(-.9,.9))   # 나무 튀는 소리
    save('amb_room',o+convl(d,HALL,.5,.5),-31,'배경','빈 건물 (물방울, 나무 튀는 소리)',True)
# ───────────────── 발소리·물건
def step(kind,r):
    d=.42; n=int(d*SR); t=T(d); h=lambda at,q,lo,hi,g:np.where(t>at,np.exp(-(t-at)*q),0)*bp(r.normal(size=n),lo,hi)*g
    if kind=='wood': f=r.uniform(88,118); x=modes(d,[f,f*2.3,f*3.7,f*5.9],[.75,.95,.8,.5],[.055,.035,.022,.014],r,.05)*np.minimum(1,t/.002)+h(0,75,220,2600,2.0)+h(.085+r.random()*.03,60,300,2600,.85); x+=(r.random()<.35)*creak(r,d,520)[:n]*.10
    elif kind=='conc': x=h(0,95,150,3200,1.2)+h(.07,70,900,5200,.36)+modes(d,[74,150],[.8,.4],[.03,.02],r)+h(.02,28,2500,7000,.09)
    else:          # 흙과 마른 풀
        x=h(0,42,60,420,1.1); g=np.zeros(n)
        for _ in range(70): i=int(r.beta(1.4,3.2)*n*.8); m=int(r.uniform(.002,.009)*SR); j=min(n,i+m); g[i:j]+=r.normal(size=j-i)*np.exp(-np.arange(j-i)/m*4)*r.uniform(.2,1)
        x+=bp(g,900,7800)*1.25+h(.04,16,1800,6000,.10)
    return fade(x,.001,.05)
def creak(r,d,f0=300,rough=1.):        # 마른 나무·경첩이 걸렸다 풀리는 소리
    n=int(d*SR); f=f0*.09*curve(n,[(0,.6),(.2,1.1),(.45,.8),(.7,1.5),(1,.7)])*(1+.35*slow(n,7,r,-1,1)); ph=np.cumsum(f)/SR; k=np.floor(ph); im=np.diff(k,prepend=0)*(.4+.9*r.random(n)); o=0
    for q,(m,g) in enumerate(((1,1.),(1.83,.9),(2.71,.7),(4.1,.55),(6.3,.35))): o=o+reson(im*60,f0*m*(1+.05*slow(n,3,r,-1,1)),np.full(n,24.),SR)*g
    return fade(o*np.sin(np.pi*np.linspace(0,1,n))**.5*slow(n,5,r,.35,1),.01,.05)
for k,(kd,lb,c) in enumerate((('wood','나무 마루',6),('conc','시멘트',5),('dirt','흙과 마른 풀',6))):
    for i in range(c):
        @S(f'step_{kd}{i+1}')
        def _(kd=kd,lb=lb,i=i): r=rg(300+k*20+i); x=step(kd,r); save(f'step_{kd}{i+1}',mono(conv(x,ROOM if kd!='dirt' else OPEN,.10 if kd!='dirt' else .02))[:int(.8*SR)],-22,'발소리',f'{lb} 발소리 {i+1}')
for i in range(5):
    @S(f'creak{i+1}')
    def _(i=i): r=rg(400+i); save(f'creak{i+1}',mono(conv(creak(r,r.uniform(.7,1.7),r.uniform(240,460)),HALL,.30)),-24,'건물',f'마루 삐걱 {i+1}')
for i in range(3):
    @S(f'door_open{i+1}')
    def _(i=i):
        r=rg(420+i); n=int(2.4*SR); x=np.zeros(n); y=creak(r,1.9,r.uniform(330,560)); x[int(.18*SR):int(.18*SR)+len(y)]+=y; x[:int(.25*SR)]+=modes(.25,[820,1430,2600],[1,.7,.5],[.03,.02,.015],r)*2.2; rl=bp(r.normal(size=n),120,900)*slow(n,14,r,0,1)*np.sin(np.pi*np.linspace(0,1,n))*.55; save(f'door_open{i+1}',mono(conv(x+rl,HALL,.28)),-21,'건물',f'미닫이문 여는 소리 {i+1}')
for i in range(2):
    @S(f'door_slam{i+1}')
    def _(i=i): r=rg(430+i); d=1.; t=T(d); x=buk(r,52+8*i,d)*1.3+modes(d,[128,211,342,560,910],[1,.8,.6,.4,.25],[.09,.07,.05,.03,.02],r)+bp(r.normal(size=len(t)),300,5000)*np.exp(-t*42)*1.4; rt=bp(r.normal(size=len(t)),2500,8000)*np.exp(-t*7)*(np.sin(2*np.pi*31*t)>.5)*.25; save(f'door_slam{i+1}',conv(x+rt,HALL,.55),-14,'건물',f'문이 쾅 닫힘 {i+1}')
for i in range(2):
    @S(f'knock{i+1}')
    def _(i=i):
        r=rg(440+i); o=np.zeros(int(2.6*SR))
        for q in((0,.42,.84) if i==0 else (0,.23,.5,.66,.80)): x=modes(.3,[148,262,455,820],[1,.8,.5,.3],[.045,.03,.02,.012],r,.03)+bp(r.normal(size=int(.3*SR)),500,3500)*np.exp(-T(.3)*140)*.8; a=int(q*SR); o[a:a+len(x)]+=x*r.uniform(.8,1.1)
        save(f'knock{i+1}',mono(conv(o,HALL,.35)),-19,'건물',f'똑똑 두드리는 소리 {i+1}')
for i in range(3):
    @S(f'swing{i+1}')
    def _(i=i): r=rg(450+i); x=creak(r,1.5+.3*i,r.uniform(700,1050)); save(f'swing{i+1}',mono(conv(x,OPEN,.22)),-25,'건물',f'그네 쇠사슬 {i+1}')
@S('glass')
def _():
    r=rg(460); o=np.zeros(int(1.8*SR))
    for k in range(46): a=int(r.beta(1.1,4)*1.2*SR); f=r.uniform(2200,8200); x=modes(.35,[f,f*1.6,f*2.3],[1,.6,.4],[.05,.03,.02],r)*r.uniform(.1,1); o[a:a+len(x)]+=x[:len(o)-a]
    o[:int(.1*SR)]+=hp(r.normal(size=int(.1*SR)),1800)*np.exp(-T(.1)*50)*2; save('glass',conv(o,HALL,.35),-18,'건물','유리 깨지는 소리')
@S('chime')
def _():          # 고장 난 스피커의 학교 종
    r=rg(470); o=np.zeros(int(13*SR)); t0=0
    for f,b in((329.6,1),(261.6,1),(293.7,1),(196,2),(196,1),(293.7,1),(329.6,1),(261.6,2.6)):
        d=2.2; n=int(d*SR); w=1+.018*slow(n,2.4,r,-1,1)-.03*max(0,t0-7)/4*np.linspace(0,1,n); ph=2*np.pi*np.cumsum(f*w)/SR; x=sum(np.sin(ph*k)*g*np.exp(-T(d)*q) for k,g,q in((1,1,1.4),(2,.5,2),(3.01,.35,3),(4.2,.2,4.5),(5.4,.12,6))); a=int(t0*SR); m=min(n,len(o)-a); o[a:a+m]+=x[:m]; t0+=b*.95
    o=np.tanh(bp(o,420,2900,2)*2.2)*(1-.8*(slow(len(o),9,r)>.80)*(slow(len(o),1.5,r)>.4))+bp(r.normal(size=len(o)),600,3500)*.05; save('chime',conv(o,HALL,.5,.7),-20,'건물','고장 난 학교 종')
@S('torch')
def _(): r=rg(480); x=np.zeros(int(.16*SR)); [np.add.at(x,np.arange(int(a*SR),int(a*SR)+int(.05*SR)),modes(.05,[1900,3300,5200],[1,.8,.5],[.006,.004,.003],r)*g) for a,g in((0,1),(.045,.6))]; save('torch',x,-24,'물건','손전등 딸깍')
@S('paper')
def _(): r=rg(481); n=int(.8*SR); g=np.zeros(n); [g.__setitem__(slice(i,i+60),g[i:i+60]+r.normal(size=len(g[i:i+60]))*r.random()) for i in r.integers(0,n-70,420)]; save('paper',bp(g,1200,9000)*np.sin(np.pi*np.linspace(0,1,n))*slow(n,12,r,.2,1),-26,'물건','종이 바스락')
@S('heart')
def _():
    r=rg(482); D=.95; n=int(D*SR); o=np.zeros(n)
    for dt,g in((.02,1.),(.29,.7)): t=T(.32); x=np.sin(2*np.pi*(46*t+1.1*(1-np.exp(-t*30))))*np.exp(-t*15)+lp(r.normal(size=len(t)),140)*np.exp(-t*26)*.9; a=int(dt*SR); o[a:a+len(x)]+=x*g
    save('heart',o,-17,'몸','심장 소리',True)
# ───────────────── 귀신
A_=lambda f1,f2,f3,g=(1,.6,.35):[(f1,95,g[0]),(f2,120,g[1]),(f3,180,g[2]),(3750,260,.16)]
@S('gh_croak')
def _():          # 목구멍 긁는 소리
    for i in range(3):
        r=rg(500+i); d=[2.6,3.4,2.0][i]; n=int(d*SR); f=curve(n,[(0,34),(.25,24),(.6,19),(.85,27),(1,14)])*(1+.45*slow(n,9,r,-1,1)); x=voice(f,A_(curve(n,[(0,640),(.5,760),(1,560)]),curve(n,[(0,1150),(1,1320)]),2500),r,.22,jit=.10,shim=.45,op=.16); x=np.tanh(norm(x)*2.4)*curve(n,[(0,0),(.05,1),(.8,.85),(1,0)]); save(f'gh_croak{i+1}',mono(conv(x,ROOM,.18)),-19,'귀신',f'목 긁는 소리 {i+1}')
@S('gh_breath')
def _():
    for i in range(3):
        r=rg(510+i); d=[1.9,2.3,1.6][i]; n=int(d*SR); z=r.normal(size=n); s=1 if i!=1 else 1.3; x=sum(reson(z,np.full(n,f*s)*curve(n,[(0,.85),(.5,1.05),(1,.8)]),np.full(n,b),SR)*g for f,b,g in((520,160,1.),(1250,220,.9),(2700,380,.7),(4300,600,.35))); fl=1-.55*(np.sin(2*np.pi*np.cumsum(23+9*slow(n,3,r,-1,1))/SR)>.3)*(i==1); x*=curve(n,[(0,0),(.35,1),(.6,.7),(1,0)])**1.4*fl; save(f'gh_breath{i+1}',x,-23,'귀신',f'귓가의 숨소리 {i+1}')
@S('gh_whisper')
def _():
    VW=[(820,1250,2600),(320,2300,3000),(480,900,2500),(360,1500,2400),(560,1900,2700),(330,800,2300)]
    for i in range(4):
        r=rg(520+i); k=r.integers(5,9); d=k*.21+.4; n=int(d*SR); z=r.normal(size=n); q=r.integers(0,6,k+1); u=np.linspace(0,1,k+1); F=[curve(n,list(zip(u,[VW[a][j]*1.12 for a in q]))) for j in range(3)]; e=np.zeros(n)
        for j in range(k): a=int((.1+j*.21+r.normal()*.02)*SR); m=int(r.uniform(.12,.22)*SR); w=np.sin(np.pi*np.linspace(0,1,m))**.7*r.uniform(.5,1); e[a:a+m]=np.maximum(e[a:a+m],w[:len(e[a:a+m])])
        x=sum(reson(z,f,np.full(n,b),SR)*g for f,b,g in zip(F,(130,170,260),(1,.95,.7)))*e; c=bp(z,3200,7000)*np.clip(np.gradient(e)*4000,0,1)*.10; x=lp(x+c,6800); o=conv(np.c_[x,np.roll(x,int(.011*SR))*.8],ROOM,.22); save(f'gh_whisper{i+1}',mono(o),-23,'귀신',f'속삭임 {i+1}')
@S('gh_moan')
def _():
    for i in range(2):
        r=rg(530+i); d=[3.6,4.2][i]; n=int(d*SR); f=curve(n,[(0,212),(.2,248),(.55,196),(.8,176),(1,150)] if i==0 else [(0,180),(.3,186),(.5,262),(.75,205),(1,160)])*(1+.022*np.sin(2*np.pi*np.cumsum(4.6+slow(n,1,r,-1,1))/SR)); x=voice(f,A_(curve(n,[(0,420),(.4,620),(1,360)]),curve(n,[(0,950),(.4,1120),(1,820)]),2650),r,.26,jit=.006,shim=.14,rough=.25); x*=curve(n,[(0,0),(.12,.8),(.5,1),(1,0)]); save(f'gh_moan{i+1}',conv(x,FAR,.7,.35)[:int((d+3.5)*SR)],-21,'귀신',f'멀리서 우는 신음 {i+1}')
@S('gh_weep')
def _():
    for i in range(2):
        r=rg(540+i); D=6.5; o=np.zeros(int(D*SR)); at=.1
        while at<D-1.1:
            d=r.uniform(.16,.34); n=int(d*SR); f0=r.uniform(370,470); f=curve(n,[(0,f0*1.12),(.4,f0),(1,f0*.78)]); x=voice(f,A_(560,1450,2900),r,.36,jit=.008,shim=.2)*np.sin(np.pi*np.linspace(0,1,n))**.8; a=int(at*SR); o[a:a+n]+=x*r.uniform(.5,1)
            at+=d+r.uniform(.04,.14)
            if r.random()<.30: n=int(.5*SR); z=r.normal(size=n); x=sum(reson(z,np.linspace(f_*.9,f_*1.2,n),np.full(n,200.),SR) for f_ in(650,1700,3000))*np.linspace(0,1,n)**1.5*.22; a=int(at*SR); m=min(n,len(o)-a); o[a:a+m]+=x[:m]; at+=.62
        save(f'gh_weep{i+1}',conv(o,FAR,.55,.4)[:int((D+2)*SR)],-23,'귀신',f'흐느끼는 소리 {i+1}')
@S('gh_scream')
def _():
    for i in range(2):
        r=rg(550+i); d=[1.75,2.1][i]; n=int(d*SR); f=curve(n,[(0,430),(.06,980),(.3,1120),(.6,1010),(.85,760),(1,480)] if i==0 else [(0,620),(.05,1240),(.35,1090),(.5,1320),(.8,900),(1,540)])*(1+.05*slow(n,21,r,-1,1)); fm=[(curve(n,[(0,700),(.1,1080),(1,820)]),160,1.),(1720,200,.95),(2950,260,.8),(4100,360,.5)]; x=norm(voice(f,fm,r,.18,jit=.012,shim=.3,rough=.7)); y=norm(voice(f*.252,fm,r,.2,jit=.06,shim=.5,op=.3)); z=norm(voice(f*1.498,fm,r,.3,jit=.05,shim=.4)); nz=bp(r.normal(size=n),1400,7000)*slow(n,40,r,.2,1); x=np.tanh((x*1.4+y*.95+z*.45+nz*.18)*2.0)*curve(n,[(0,0),(.012,1),(.75,.95),(1,0)]); save(f'gh_scream{i+1}',conv(x,HALL,.38),-12,'귀신',f'비명 {i+1}')
@S('gh_crack')
def _():
    for i in range(4):
        r=rg(560+i); o=np.zeros(int(.7*SR)); at=.01
        for k in range(r.integers(3,8)): f=r.uniform(650,1500); x=modes(.07,[f,f*1.9,f*3.1,f*4.6],[1,.9,.7,.4],[.006,.004,.003,.002],r)+hp(r.normal(size=int(.07*SR)),1500)*np.exp(-T(.07)*420)*.9+modes(.07,[140],[.8],[.014],r); a=int(at*SR); o[a:a+len(x)]+=x*r.uniform(.35,1.1); at+=r.exponential(.05)+.012; at=min(at,.6)
        save(f'gh_crack{i+1}',mono(conv(o,ROOM,.15)),-20,'귀신',f'목 꺾이는 소리 {i+1}')
@S('gh_laugh')
def _():
    r=rg(570); o=np.zeros(int(3.4*SR)); at=.05
    for k in range(11): d=.15+.012*k; n=int(d*SR); f0=590-22*k+r.normal()*14; f=curve(n,[(0,f0*.94),(.25,f0*1.1),(1,f0*.84)]); x=voice(f,A_(900,1750,3300),r,.24,jit=.005)*np.sin(np.pi*np.linspace(0,1,n)**.6)**.8; a=int(at*SR); o[a:a+n]+=x*(1-.055*k); at+=d+.045+.008*k
    save('gh_laugh',conv(o,FAR,.6,.4)[:int(5.5*SR)],-22,'귀신','멀리서 웃는 소리')
@S('gh_hum')
def _():
    r=rg(580); q=[(330,.9),(392,.45),(440,.9),(392,.45),(330,1.35),(294,.9),(330,.45),(262,1.6),(0,.5),(330,.9),(392,.45),(494,.9),(440,.45),(392,.9),(349,.5),(311,2.4)]; D=sum(b for _,b in q)+.5; n=int(D*SR); f=np.zeros(n);a=np.zeros(n); i=0; last=330.
    for p,b in q:
        m=int(b*SR); u=np.arange(m)/SR; pp=p or last; f[i:i+m]=last+(pp-last)*np.clip(u/.13,0,1)**.7; a[i:i+m]=(p>0)*np.minimum(1,u/.09)*np.minimum(1,(b-u)/.12); last=pp; i+=m
    f[i:]=last; f*=.97*(1+.013*np.sin(2*np.pi*np.cumsum(5+slow(n,1,r,-.5,.5))/SR)+.006*slow(n,3,r,-1,1)); x=voice(f,[(290,70,1.),(1050,140,.30),(2300,220,.14)],r,.16,jit=.004)*lp(a,14); save('gh_hum',conv(x,FAR,.55,.5)[:int((D+2)*SR)],-23,'귀신','콧노래 (자장가풍, 새로 지은 가락)')
# ───────────────── 깜짝 소리
@S('sting')
def _():
    for i in range(3):
        r=rg(600+i); d=2.6; n=int(d*SR); x=np.zeros(n); e=env(n,.004,1.1,3.2)
        if i==0: x=sum(strings(n,f*(1+r.normal()*.004),r,trem=15) for f in(740,784,831,880,1480,1568,2093))*e*.6+buk(r,48,d)*1.7
        elif i==1: x=jing(r,96,d)*1.5+sum(strings(n,f,r,gl=np.linspace(1,.82,n)) for f in(415,440,466,622))*e*.7+buk(r,42,d)*1.8
        else: k=[27.5*q for q in(1,1.06,1.5,2.12,3.4,4.24)]; x=sum(modes(d,[f*m for m in range(1,9)],[m**-.7 for m in range(1,9)],[1.4/m**.5 for m in range(1,9)],r) for f in k)*.5+hp(r.normal(size=n),900)*np.exp(-T(d)*24)*1.3+buk(r,50,d)*1.3
        save(f'sting{i+1}',conv(np.tanh(norm(x)*1.9),HALL,.45),-12,'깜짝',f'깜짝 놀라는 소리 {i+1}')
@S('riser')
def _(): r=rg(610); d=5.; n=int(d*SR); x=sum(strings(n,f,r,gl=np.linspace(1,1.9,n)**1.1,trem=9) for f in(196,208,233,247)); y=swell(d,r,300,.9,.985); save('riser',conv(np.c_[x,x]*(np.linspace(0,1,n)**2.2)[:,None]*.5+y*.6,HALL,.3),-18,'깜짝','조여 오는 소리')
json.dump(META,open(f'{OUT}/sounds.json','w'),ensure_ascii=False,indent=0); print(len(META),'개',round(sum(os.path.getsize(f'{OUT}/{k}.mp3') for k in META)/1e6,2),'MB')
