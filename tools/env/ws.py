import sys,subprocess,time; from playwright.sync_api import sync_playwright; from PIL import Image
# ws.py WxH q 이름:장소:x,z:yaw:pit[:t=0|1][:g=1]
sv=subprocess.Popen(['python3','-m','http.server','8124','--directory','/home/claude/night-survey'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1); W,H=map(int,sys.argv[1].split('x')); ims=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':W,'height':H}); pg.set_default_timeout(280000); logs=[]; pg.on('console',lambda m:logs.append(m.text)); pg.on('pageerror',lambda e:logs.append('ERR '+str(e))); pg.on('requestfailed',lambda r:logs.append('FAIL '+r.url)); pg.on('response',lambda r:r.status>=400 and logs.append(f'{r.status} {r.url}'))
    pl=sys.argv[3].split(':')[1]; pg.goto(f'http://localhost:8124/school.html?manual=1&q={sys.argv[2]}&p={pl}')
    try: pg.wait_for_function('window.__ready',timeout=280000)
    except Exception as e: print(str(e)[:200])
    print('\n'.join(x for x in logs if 'GPU stall' not in x)[:3000]); pg.evaluate("for(const s of ['#ui','.walk','#info'])document.querySelector(s).style.display='none'"); g=0
    for a in sys.argv[3:]:
        k=a.split(':'); o=dict(x.split('=') for x in k[5:]); x,z=map(float,k[2].split(','))
        if k[1]!=pl: pl=k[1]; pg.evaluate("k=>__v.go(k)",pl)
        if o.get('g')=='1' and not g: g=1; pg.evaluate("()=>__v.ghost()")
        r=pg.evaluate("([x,z,y,p,t,g,e])=>{const v=__v;v.torch(t);v.set({at:[x,z],yaw:y,pit:p,eye:e});const R=v.R.render;if(g){v.R.render=()=>{};for(let i=0;i<40;i++)v.step(1/30,i/30);v.R.render=R;}v.set({at:[x,z]});const s=performance.now();v.step(1/30,2);return [v.R.info.render.triangles,v.R.info.render.calls,performance.now()-s|0]}",[x,z,float(k[3]),float(k[4]),o.get('t','1')=='1',g,float(o.get('e',1.62))])
        f=f'/home/claude/env/w_{k[0]}.png'; pg.screenshot(path=f); ims.append(Image.open(f).convert('RGB')); print(k[0],r)
    print('\n'.join(x for x in logs if x.startswith('ERR') or 'rror' in x)[:1500]); b.close()
sv.kill(); n=len(ims); c=2 if n>1 else 1; o=Image.new('RGB',(W*c,H*((n+c-1)//c))); [o.paste(i,(W*(j%c),H*(j//c))) for j,i in enumerate(ims)]; o.save('/home/claude/env/c.png')
