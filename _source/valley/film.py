exec(open('/tmp/t1.py').read())
import base64,os,sys
CK="""(()=>{let T=1000,q=[];const cb=[];window.requestAnimationFrame=f=>{cb.push(f);return cb.length};window.cancelAnimationFrame=()=>{};performance.now=()=>T;const real=window.setTimeout;window.__tick=d=>{T+=d;const L=cb.splice(0);L.forEach(f=>f(T))};window.__auto=real(function a(){if(window.__auto){__tick(33);real(a,30)}},30)})()"""
async def go():
    srv=subprocess.Popen(['python3','-m','http.server','8765','-d','/home/claude/hq'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1);n=0;os.makedirs('/tmp/fm',exist_ok=True)
    [os.remove('/tmp/fm/'+f) for f in os.listdir('/tmp/fm')]
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);c=await b.new_context(viewport={'width':1280,'height':720},service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:print('ERR',e))
        async def rt(r):
            t=open('/home/claude/hq/index.html').read().replace("const VDIR='art","window.__H=()=>({SKY,HALL,LIVE});const VDIR='art",1).replace('slow>24&&q>.55','slow>9e9').replace('++slow>30&&q>.5','++slow>9e9');await r.fulfill(body=t,content_type='text/html')
        await g.route(lambda u:u.split('#')[0].endswith('8765/'),rt);await g.add_init_script(CK);await g.add_init_script(f"localStorage.setItem('hq_data_v1',{json.dumps(state(ALL))})")
        await g.goto('http://localhost:8765/#habits');await g.wait_for_timeout(5000);await g.evaluate("__H().SKY.test={el:-1,w:{code:1,cloud:15,wind:22}}");await g.wait_for_timeout(5000);t0=time.time()
        await g.evaluate("window.__auto=0");await g.add_style_tag(content='.full,.fullb{}')
        async def shot(k):
            nonlocal n
            for i in range(k):
                await g.evaluate("__tick(1000/24)");await g.screenshot(path=f'/tmp/fm/{n:04d}.jpg',type='jpeg',quality=90);n+=1
        await shot(84);print('page',time.time()-t0,flush=True)
        await g.evaluate("__H().HALL.open()");await g.wait_for_timeout(2500);await shot(150);print('all',time.time()-t0)
        await b.close()
    srv.kill()
asyncio.run(go())
