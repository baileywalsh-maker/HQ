import asyncio,subprocess,time,datetime,json,sys
from playwright.async_api import async_playwright
log={}
T0=datetime.date.today()
import random
for i in range(40):
    d=(T0-datetime.timedelta(days=i)).isoformat();log[d]={"done":["h1","h2"] if i%9 else ["h1"],"missed":[] if i%9 else ["h2"],"reviewed":True}
D=["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
def state(game):return json.dumps({"v":3,"dream":{"title":"Demo","tags":[],"line":""},"habits":[{"id":"h1","name":"Read","days":D,"active":True},{"id":"h2","name":"Stretch","days":D,"active":True}],"log":log,"goals":[{"id":"g1","name":"Demo goal","status":"Active"}],"ms":[{"id":"m%d"%i,"goal":"g1","name":"Step %d"%i,"order":i,"complete":1 if i<4 else 0,"gate":"Cleared" if i<4 else "Open"} for i in range(8)],"tasks":[{"id":"t%d"%i,"name":"Task %d"%i,"done":i<60,"date":"2026-12-24"} for i in range(63)],"journal":[],"lib":[],"game":game})
async def run(shots,out='/tmp/x',url='http://localhost:8765/'):
    srv=subprocess.Popen(['python3','-m','http.server','8765','-d','/home/claude/hq'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    try:
        async with async_playwright() as p:
            b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
            for name,vp,game,w,sunel,hsh,js,wait in shots:
                ph=vp[0]<700;c=await b.new_context(viewport={'width':vp[0],'height':vp[1]},service_workers='block',is_mobile=ph,has_touch=ph);g=await c.new_page()
                g.on('pageerror',lambda e:print(name,'ERR',e));g.on('console',lambda m:m.type in('error','warning') and 'ERR_' not in m.text and '404' not in m.text and 'GPU stall' not in m.text and print(name,m.text[:300]))
                async def rt(r):
                    t=open('/home/claude/hq/index.html').read().replace("const VDIR='art","window.__H=()=>({SKY,HALL,SND});const VDIR='art",1);await r.fulfill(body=t,content_type='text/html')
                await g.route(lambda u:u.split('#')[0].endswith('8765/'),rt)
                await g.add_init_script(f"localStorage.setItem('hq_data_v1',{json.dumps(state(game))})")
                await g.goto(url+hsh);await g.wait_for_timeout(3600)
                await g.evaluate(f"__H().SKY.test={{el:{sunel},w:{json.dumps(w)}}}")
                if js:await g.evaluate(js)
                await g.wait_for_timeout(wait);await g.screenshot(path=f'{out}_{name}.png');await c.close()
            await b.close()
    finally:srv.kill()
G0={"top":3000,"got":{"koi":{"on":"2026-12-01"}},"off":{}};ALL={"top":999999,"got":{k:{"on":"2026-12-20"} for k in 'koi cape blossom aurora banners streamers fire cranes bridge lanterns fireworks meteors floats boat stars'.split()},"off":{}}
CL=dict(code=1,cloud=15,wind=15,temp=6)
