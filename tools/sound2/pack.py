# 실제 녹음을 골라 자르고 크기를 맞춰 sound/ 에 넣는다. (자르기, 앞뒤 다듬기, 실제 건물 복도에서 잰 울림만 쓴다)
import sys,os,json,re,subprocess,shutil,numpy as np
from scipy.signal import fftconvolve,butter,sosfiltfilt,resample_poly
SR=44100; B='/home/claude/sfx/'; W=B+'h_Web-Based-Horror-Game/public/audio/'; F=B+'ff/a/'; E_=B+'esc/audio/'; OUT='/home/claude/night-survey/sound/'
WC=json.load(open(W+'credits.json')); FC=json.load(open(B+'ff/sel.json')); EC=json.load(open(B+'esc.json'))
def fs(k,i): c=WC[k][i]; return (c['title'],c['author'],f"https://freesound.org/s/{c['freesound']}/",'CC0')
def ff(k): x=FC[k]; return (x['t'],x['a'],x['u'],x['l'])
def esc(k): x=EC.get(k) or [v for q,v in EC.items() if q.startswith(k)][0]; return (x['t'],x['a'],x['u'].replace('http://www.','https://'),x['l'].replace('CC-BY','CC BY 3.0'))
OGA='https://opengameart.org/content/'
def load(f,ch=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float); return x.reshape(-1,2) if ch==2 else x
def hp(x,f): return sosfiltfilt(butter(2,f,'hp',fs=SR,output='sos'),x,axis=0)
def lp(x,f): return sosfiltfilt(butter(2,f,'lp',fs=SR,output='sos'),x,axis=0)
IR=load(B+'ir_Eng.wav',1); IR=IR[np.argmax(np.abs(IR)):][:int(2.6*SR)]; IR=hp(IR,150)*np.linspace(1,0,len(IR))**.6; IR/=np.sqrt((IR**2).sum())
def room(x,w):                      # 대학 건물 복도에서 실제로 잰 울림
    if w<=0: return x
    y=np.concatenate([x,np.zeros(len(IR)-1)]); r=fftconvolve(x,IR); r*=np.sqrt((x**2).sum()/(r**2).sum()); return y*(1-w*.5)+r*w
def env(x,ms=20): n=int(SR*ms/1000); return np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'))
def trim(x,db=-42,pre=.015,post=.12):
    e=env(x if x.ndim==1 else x.mean(1)); k=np.where(e>e.max()*10**(db/20))[0]; return x[max(0,k[0]-int(pre*SR)):k[-1]+int(post*SR)]
def fade(x,a=.006,b=.10): n,m=int(a*SR),min(int(b*SR),len(x)//2); x=x.copy(); s=(slice(None),)+(None,)*(x.ndim-1); x[:n]*=np.linspace(0,1,n)[s]; x[-m:]*=(np.cos(np.linspace(0,np.pi,m))[s]+1)/2; return x
def loud(x): m=x if x.ndim==1 else np.sqrt((x**2).mean(1)); return np.percentile(env(hp(m,90),400 if len(m)>SR else 60),95)     # 가장 큰 대목의 크기
def loopx(x,xf): n=int(xf*SR); u=np.linspace(0,np.pi/2,n)[:,None] if x.ndim==2 else np.linspace(0,np.pi/2,n); y=x[:-n].copy(); y[:n]=x[:n]*np.sin(u)+x[-n:]*np.cos(u); return y
META={}
def save(name,x,db,g,t,src,loop=False,peak=.89):
    x=x-x.mean(0); x=x*10**(db/20)/(loud(x)+1e-9); p=np.abs(x).max()
    if p>peak: k=min(p/peak,1.8); x=x/p*peak*k; a=np.abs(x); x=np.where(a>.6,np.sign(x)*(.6+(peak-.6)*np.tanh((a-.6)/(peak-.6))),x)     # 튀는 끝만 눌러 준다
    L=len(x)/SR
    if loop: p=int(.3*SR); x=np.concatenate([x[-p:],x,x[:p]])
    subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','2' if x.ndim==2 else '1','-i','-','-c:a','libmp3lame','-b:a','128k' if x.ndim==2 else '80k',OUT+name+'.mp3'],input=x.astype(np.float32).tobytes(),check=True)
    META[name]=dict(g=g,t=t,len=round(L,7),loop=loop,src=[list(s) for s in src]); print(name,f'{L:.1f}s pk{np.abs(x).max():.2f} 크기{20*np.log10(loud(x)):.0f}',src[0][0][:40],flush=True)
def one(name,f,db,g,t,src,a=0,d=None,wet=0,cut=70,b=.10,tr=-42,rate=1,top=None):
    x=load(f); x=x[int(a*SR):int((a+d)*SR) if d else None]; x=hp(x,cut)
    if top: x=lp(x,top)
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    x=fade(trim(x,tr),.006,b); save(name,trim(room(x,wet),-50) if wet else x,db,g,t,src)
if __name__=='__main__':
    for f in os.listdir(OUT):
        if f.endswith('.mp3'): os.remove(OUT+f)
    # ── 음악 (오픈게임아트와 프리사운드의 실제 공포 게임용 곡)
    M=[('bgm_out',F+'og/ancient_caverns_drone_loop.ogg','건물 바깥',-22,0,74,('Ancient Caverns','congusbongus',OGA+'ancient-caverns-horror-ambient-loop','CC0')),
       ('bgm_in',W+'ambience_house/ambience_house_2.mp3','복도',-22,30,80,fs('ambience_house',1)),
       ('bgm_tension',F+'og/lurking_evil_tense_loop.ogg','귀신이 가까울 때',-19,0,None,('A Lurking Evil','congusbongus',OGA+'a-lurking-evil-horror-ambience','CC0')),
       ('bgm_chase',W+'chase_loop/chase_loop_1.mp3','쫓아올 때',-15,0,None,fs('chase_loop',0))]
    for n,f,t,db,a,d,s in M:
        x=load(f,2); x=x[int(a*SR):int((a+d)*SR) if d else None]; save(n,loopx(x,6. if d else .6),db,'음악',t,[s],True)
    # ── 바탕
    save('amb_wind',loopx(hp(load(F+'ss_wind_cold.mp3',2),60),4.),-25,'배경','겨울바람 (바깥)',[ff('ss_wind_cold.mp3')],True)
    save('amb_room',loopx(load(W+'ambience_house/ambience_house_1.mp3',2)[int(20*SR):int(66*SR)],5.),-30,'배경','빈 건물 안',[fs('ambience_house',0)],True)
    h=trim(load(F+'bk_heartbeat_1.mp3'),-40,.005,.02); x=np.zeros(int(.95*SR)); h=fade(h[:len(x)-200],.003,.08); x[100:100+len(h)]=h; lo=np.tanh(x/np.abs(x).max()*2.2); save('heart',x/np.abs(x).max()+.35*hp(lo,120),-17,'몸','심장 소리',[ff('bk_heartbeat_1.mp3')],True)
    # ── 발소리
    S=[load(W+f'step_wood/step_wood_{i}.mp3') for i in range(1,11)]; C=[load(W+f'house_creak/house_creak_{i}.mp3') for i in (4,3,1)]
    for i in range(8):
        x=fade(trim(hp(S[i],55),-40),.002,.06); s=[fs('step_wood',0)]
        if i in(1,4,6): c=C[(1,4,6).index(i)]; c=fade(c,.02,.2); c=c/loud(c)*loud(x)*.30; n=max(len(x),len(c)+2200); y=np.zeros(n); y[:len(x)]=x; y[2200:2200+len(c)]+=c; x=y; s+=[fs('house_creak',{1:3,4:2,6:0}[i])]
        save(f'step_wood{i+1}',trim(room(x,.22),-46),-19,'발소리',f'나무 마루 발소리 {i+1}',s)
    for i in range(6): x=fade(trim(hp(load(W+f'step_stone/step_stone_{i+1}.mp3'),55),-40),.002,.06); save(f'step_conc{i+1}',x,-20,'발소리',f'시멘트 발소리 {i+1}',[fs('step_stone',j) for j in range(3)])
    for i in range(6):
        a=load(F+f'ss_step_leaves{i%4+1}.mp3'); b=load(F+f'ss_step_{"dirt" if i<4 else "gravel"}{i%4+1}.mp3'); n=max(len(a),len(b)); y=np.zeros(n); y[:len(a)]+=a/loud(a); y[:len(b)]+=b/loud(b)*.7
        save(f'step_dirt{i+1}',fade(hp(y,60),.002,.05),-21,'발소리',f'흙과 마른 잎 발소리 {i+1}',[ff('ss_step_leaves1.mp3'),ff('ss_step_dirt1.mp3' if i<4 else 'ss_step_gravel1.mp3')])
    # ── 건물
    for i,(k,j) in enumerate(((1,0),(2,1),(3,2),(4,3),(6,5))): one(f'creak{i+1}',W+f'house_creak/house_creak_{k}.mp3',-20,'건물',f'마루 삐걱 {i+1}',[fs('house_creak',j)],wet=.28,rate=(.86,.8,.92,.85,1)[i],tr=-46)
    one('creak6',E_+'4-128659-A-33.wav',-21,'건물','마루 삐걱 6 (길게)',[esc('4-128659-A')],a=.9,d=2.1,wet=.25,b=.25)
    one('door_open1',E_+'5-187444-A-33.wav',-20,'건물','낡은 나무 문 1',[esc('5-187444-A')],a=.5,d=4.3,wet=.3,b=.5,cut=120)
    one('door_open2',W+'door_open/door_open_3.mp3',-20,'건물','낡은 나무 문 2',[fs('door_open',2)],wet=.3)
    one('door_open3',W+'door_open/door_open_4.mp3',-21,'건물','낡은 나무 문 3',[fs('door_open',3)],wet=.3)
    one('door_slam1',W+'door_slam/door_slam_1.mp3',-15,'건물','문이 쾅 닫힘 1',[fs('door_slam',0)],wet=.45,cut=45)
    one('door_slam2',W+'door_slam/door_slam_3.mp3',-15,'건물','문이 쾅 닫힘 2',[fs('door_slam',2)],wet=.45,cut=45)
    one('knock1',W+'knock/knock_3.mp3',-19,'건물','문 두드리는 소리 1',[fs('knock',2)],wet=.3); one('knock2',W+'knock/knock_4.mp3',-19,'건물','문 두드리는 소리 2',[fs('knock',3)],wet=.3); one('knock3',W+'knock/knock_1.mp3',-19,'건물','문 두드리는 소리 3',[fs('knock',0)],wet=.3)
    sw=('Creaky Playground Swing - Rope Friction 1','Valerie-Vivegnis','https://freesound.org/s/862995/','CC0')
    for i in range(3): p=[fade(trim(load(B+f'swg/c{j}.ogg'),-30,.02,.1),.02,.12) for j in(2*i+1,2*i+2)]; y=np.zeros(int(3.3*SR)); [y.__setitem__(slice(int(a*SR),int(a*SR)+len(q)),q/loud(q)*g) for q,a,g in((p[0],.05,1),(p[1],1.65,.75))]; save(f'swing{i+1}',fade(trim(y,-40)),-21,'건물',f'그네 {i+1}',[sw])
    one('glass',W+'glass_break/glass_break_4.mp3',-18,'건물','유리 깨지는 소리',[fs('glass_break',3)],wet=.35)
    one('chime',F+'ss_bell1.mp3',-19,'건물','멀리서 울리는 종',[ff('ss_bell1.mp3')],b=1.2,cut=50)
    one('musicbox',W+'music_box/music_box_1.mp3',-22,'건물','어디선가 도는 오르골',[fs('music_box',0)],d=15,wet=.3,b=3.)
    one('torch',W+'flashlight/flashlight_3.mp3',-22,'물건','손전등 딸깍',[fs('flashlight',2)]); one('paper1',W+'paper/paper_1.mp3',-23,'물건','종이 바스락 1',[fs('paper',0)]); one('paper2',W+'paper/paper_3.mp3',-23,'물건','종이 넘기는 소리',[fs('paper',2)])
    # ── 귀신
    one('gh_croak1',W+'breath_monster/breath_monster_2.mp3',-18,'귀신','목에 걸린 숨 1',[fs('breath_monster',1)],wet=.2,b=.4,cut=90)
    one('gh_croak2',W+'breath_monster/breath_monster_3.mp3',-18,'귀신','목에 걸린 숨 2',[fs('breath_monster',2)],a=.4,d=2.,wet=.2,b=.4,cut=90)
    one('gh_croak3',W+'growl/growl_5.mp3',-18,'귀신','목에 걸린 숨 3',[fs('growl',4)],wet=.2,b=.4,cut=90)
    one('gh_breath1',W+'breath_scared/breath_scared_1.mp3',-21,'귀신','귓가의 숨 1',[fs('breath_scared',0)],a=1.7,b=.3)
    one('gh_breath2',E_+'3-108160-A-23.wav',-23,'귀신','귓가의 숨 2',[esc('3-108160-A')],a=.95,d=2.,b=.3,cut=100); one('gh_breath3',E_+'5-213293-A-23.wav',-23,'귀신','귓가의 숨 3',[esc('5-213293-A')],a=2.4,d=2.55,b=.3,cut=100)
    one('gh_whisper1',W+'ghost_whisper/ghost_whisper_1.mp3',-21,'귀신','속삭임 1',[fs('ghost_whisper',0)],b=.3,cut=110); one('gh_whisper2',F+'ad_whisper_01.mp3',-21,'귀신','속삭임 2 (여럿)',[ff('ad_whisper_01.mp3')],a=2.3,d=3.4,b=.8,cut=110)
    one('gh_whisper3',F+'ad_whisper_03.mp3',-21,'귀신','속삭임 3 (여럿)',[ff('ad_whisper_03.mp3')],a=3.6,d=3.8,b=.8,cut=110); one('gh_whisper4',F+'ad_whisper_01.mp3',-21,'귀신','속삭임 4 (여럿)',[ff('ad_whisper_01.mp3')],a=5.6,d=3.4,b=.6,cut=110)
    one('gh_moan1',W+'wail/wail_1.mp3',-19,'귀신','멀리서 들리는 신음 1',[fs('wail',0)],wet=.35,b=.6); one('gh_moan2',W+'wail/wail_3.mp3',-19,'귀신','멀리서 들리는 신음 2',[fs('wail',2)],wet=.35,b=.6,cut=110)
    one('gh_moan3',F+'og/qub02.mp3',-19,'귀신','멀리서 들리는 신음 3',[('Ghost/Monster Voice (Moaning & Growling)','qubodup',OGA+'ghost-monster-voice-moaning-growling','CC0')],wet=.3,b=.6,cut=110)
    one('gh_weep1',W+'weep/weep_1.mp3',-19,'귀신','여자 울음 1',[fs('weep',0)],wet=.4,b=.4); one('gh_weep2',F+'bk_crying_1.mp3',-19,'귀신','여자 울음 2',[ff('bk_crying_1.mp3')],wet=.4,b=.3)
    one('gh_scream1',W+'scream_ghost/scream_ghost_4.mp3',-12,'귀신','비명 1',[fs('scream_ghost',3)],wet=.2,b=.4); one('gh_scream2',F+'ss_shriek3.mp3',-12,'귀신','비명 2',[ff('ss_shriek3.mp3')],wet=.2,b=.3); one('gh_scream3',W+'scream_ghost/scream_ghost_2.mp3',-12,'귀신','비명 3',[fs('scream_ghost',1)],wet=.25,b=.3)
    for i in range(3): one(f'gh_crack{i+1}',W+f'bone_crack/bone_crack_{i+1}.mp3',-18,'귀신',f'뼈 꺾이는 소리 {i+1}',[fs('bone_crack',i)],wet=.12)
    one('gh_crack4',F+'ad_crack_02.mp3',-18,'귀신','뼈 꺾이는 소리 4',[ff('ad_crack_02.mp3')],wet=.12)
    one('gh_laugh1',W+'giggle/giggle_4.mp3',-20,'귀신','멀리서 웃는 아이 1',[fs('giggle',3)],wet=.5,b=.3,cut=150); one('gh_laugh2',W+'giggle/giggle_1.mp3',-20,'귀신','멀리서 웃는 아이 2',[fs('giggle',0)],wet=.5,b=.2,cut=150)
    one('gh_hum',W+'hum/hum_1.mp3',-21,'귀신','콧노래',[fs('hum',0)],wet=.4,b=.8,cut=110)
    # ── 깜짝
    one('sting1',F+'bk_stinger_1.mp3',-13,'깜짝','깜짝 1 (피아노 줄)',[ff('bk_stinger_1.mp3')],b=.8,cut=40); one('sting2',F+'bk_horror_sting_2.mp3',-13,'깜짝','깜짝 2 (낮은 쾅)',[ff('bk_horror_sting_2.mp3')],a=7.2,b=.6,cut=40); one('sting3',W+'piano_creepy/piano_creepy_3.mp3',-13,'깜짝','깜짝 3 (피아노 줄 긁기)',[fs('piano_creepy',2)],b=.8,cut=40)
    # ── 게임에서 더 쓰는 것
    save('static',loopx(hp(load(F+'bk_radio_static_1.mp3'),150)[int(.3*SR):],.25),-24,'물건','라디오 잡음',[ff('bk_radio_static_1.mp3')],True)
    x=hp(load(W+'water_drip/water_drip_2.mp3'),100); save('water',loopx(x[:int(20*SR)],.5),-23,'건물','떨어지는 수돗물',[fs('water_drip',1)],True); x=hp(load(W+'light_buzz/light_buzz_1.mp3'),80); save('buzz',loopx(x[:int(12*SR)],1.),-30,'건물','형광등 우는 소리',[fs('light_buzz',0)],True)
    one('match',F+'ss_match.mp3',-22,'물건','성냥 긋는 소리',[ff('ss_match.mp3')],b=.3); one('camon',F+'bk_camcorder_1.mp3',-23,'물건','캠코더 단추',[ff('bk_camcorder_1.mp3')])
    for i in(1,2,3): one(f'ring{i}',W+f'bell/bell_{i}.mp3',-19,'물건',f'방울 {i}',[fs('bell',i-1)],d=2.5,wet=.2,b=.4)
    for i in(1,2): one(f'breaker{i}',W+f'lever/lever_{i}.mp3',-17,'건물',f'배전반 {i}',[fs('lever',i-1)],wet=.25)
    one('powerdown',W+'power_down/power_down_3.mp3',-19,'건물','전기가 나감',[fs('power_down',2)],d=3.5,wet=.2,b=.8)
    one('slide1',W+'chair_scrape/chair_scrape_2.mp3',-23,'건물','의자 끌리는 소리 1',[fs('chair_scrape',1)],d=2.5,wet=.35); one('slide2',W+'chair_scrape/chair_scrape_4.mp3',-23,'건물','의자 끌리는 소리 2',[fs('chair_scrape',3)],d=2.5,wet=.35)
    one('locker',W+'wardrobe/wardrobe_3.mp3',-20,'건물','사물함 문',[fs('wardrobe',2)],wet=.12); one('pickup1',W+'pickup/pickup_1.mp3',-24,'물건','집어 드는 소리 1',[fs('pickup',0)]); one('pickup2',W+'pickup/pickup_3.mp3',-24,'물건','집어 드는 소리 2',[fs('pickup',2)])
    one('fall1',W+'object_fall/object_fall_1.mp3',-18,'건물','물건 떨어지는 소리 1',[fs('object_fall',0)],d=2.2,wet=.25); one('fall2',W+'object_fall/object_fall_2.mp3',-18,'건물','물건 떨어지는 소리 2',[fs('object_fall',1)],d=2.2,wet=.25); one('fall3',W+'object_fall/object_fall_4.mp3',-18,'건물','물건 떨어지는 소리 3',[fs('object_fall',3)],d=2.2,wet=.25)
    one('window',W+'glass_tap/glass_tap_1.mp3',-20,'건물','유리창 치는 소리',[fs('glass_tap',0)],wet=.2)
    x=hp(load(F+'ad_step_03.mp3'),60); e=env(x,12); k=[]; i=0; th=np.percentile(e,97)*.45
    while i<len(x):
        if e[i]>th: k.append(i); i+=int(.32*SR)
        else: i+=64
    k=sorted(k,key=lambda i:-e[i:i+int(.1*SR)].max())[:5]
    for n_,i in enumerate(k): save(f'gh_step{n_+1}',trim(room(fade(trim(x[max(0,i-300):i+int(.30*SR)],-38),.003,.08),.25),-46),-18,'귀신',f'맨발 발소리 {n_+1}',[ff('ad_step_03.mp3')])
    json.dump(META,open(OUT+'sounds.json','w'),ensure_ascii=False,indent=0)
