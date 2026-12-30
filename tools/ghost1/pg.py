import subprocess,time; from playwright.sync_api import sync_playwright
sv=subprocess.Popen(['python3','-m','http.server','8124','--directory','/home/claude/night-survey'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']); 
    for n,w,h in(('p1',1100,900),('p2',390,800)):
        g=b.new_page(viewport={'width':w,'height':h}); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.goto('http://localhost:8124/art-request.html'); g.wait_for_timeout(500); print(n,g.evaluate('[document.querySelectorAll("pre").length,document.documentElement.scrollWidth]'),er); g.screenshot(path=n+'.png')
    g=b.new_page(viewport={'width':820,'height':600},has_touch=True); er=[]; g.on('pageerror',lambda e:er.append(str(e))); g.goto('http://localhost:8124/ghost.html?q=lite'); g.wait_for_function('window.__ready',timeout=60000); g.click('[data-m=scream]'); g.wait_for_timeout(6000)
    print(er,g.inner_text('#info')); g.screenshot(path='p3.png')
    print('뼈·물리 계산 ms/프레임',g.evaluate("()=>{const G=__v.ghost;__v.R.setAnimationLoop(null);G.setMode('chase');const t=performance.now();for(let i=0;i<300;i++)G.update(1/60,{look:__v.cam.position});return (performance.now()-t)/300}"))
    b.close()
sv.kill()
