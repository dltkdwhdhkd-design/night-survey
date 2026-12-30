import sys,asyncio,json; from playwright.sync_api import sync_playwright
# 사용: shot.py 이름:모드:초[:bright][:face][:각도][:z]
import subprocess,time
sv=subprocess.Popen(['python3','-m','http.server','8123','--directory','/home/claude/night-survey'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
W,H=(int(x) for x in (sys.argv[1].split('x')))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':W,'height':H}); logs=[]
    pg.on('console',lambda m:logs.append(m.text)); pg.on('pageerror',lambda e:logs.append('ERR '+str(e)))
    q=sys.argv[2]; pg.goto('http://localhost:8123/ghost.html?manual=1&q='+q)
    try: pg.wait_for_function('window.__ready',timeout=90000)
    except Exception as e: print(e)
    print('\n'.join(x for x in logs if 'GPU stall' not in x)[:2500])
    pg.evaluate("document.querySelector('#ui').style.display='none'")
    for a in sys.argv[3:]:
        k=a.split(':'); o=dict(x.split('=') for x in k[3:])
        r=pg.evaluate("""([m,sec,o])=>{const v=__v; v.setBright(!!+o.b); v.face(!!+o.f); v.orb.a=+(o.a||0); v.orb.p=+(o.p||.02); if(o.d)v.orb.d=+o.d; v.set(m); v.probe(o.pr||null); for(const h of ['hairA','hairB'])v.ghost.meshes[h].visible=!(+o.h); v.__o=o;  if(o.z)v.ghost.root.position.z=+o.z; v.ghost.teleport(); const R=v.R.render; const n=Math.round(sec*30); v.R.render=()=>{}; let t=window.__t||0; for(let i=0;i<n;i++){t+=1/30; if(o.z)v.ghost.root.position.z=+o.z; v.step(1/30,t);} v.R.render=R; if(o.z)v.ghost.root.position.z=+o.z; if(+o.s)0; t+=1/30; const s=performance.now(); v.step(1/30,t); window.__t=t; return [v.R.info.render.triangles,v.R.info.render.calls,performance.now()-s]}""",[k[1],float(k[2]),o])
        pg.screenshot(path=f'/home/claude/gh/s_{k[0]}.png'); print(k[0],r)
    print('\n'.join(x for x in logs if x.startswith('ERR'))[:1500]); b.close()
sv.kill()
