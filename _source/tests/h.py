import asyncio,json,subprocess,time,sys
from playwright.async_api import async_playwright
D=json.load(open(__import__('os').environ['HQ_DATA']))['data']
U='http://localhost:8767/'
class H:
  async def __aenter__(s):
    s.srv=subprocess.Popen(['python3','-m','http.server','8767','-d','/home/claude/hq'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
    s.p=await async_playwright().start();s.b=await s.p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']);return s
  async def page(s,w,h,phone=False,ls={},q='',data=None,film=False):
    c=await s.b.new_context(viewport={'width':w,'height':h},is_mobile=phone,has_touch=phone,service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:print('ERR',e));g.on('console',lambda m:print('CON',m.text[:300]) if m.type in('error','warning') and 'ERR_FAILED' not in m.text and 'GL Driver' not in m.text and 'GPU stall' not in m.text else None)
    async def rt(r):
      u=r.request.url
      if not u.startswith(U) and u.startswith('http'):return await r.abort()
      if u.split('#')[0].split('?')[0] in(U,U+'index.html'):
        t=open('/home/claude/hq/index.html').read().replace("const VDIR='art","window.__H=()=>({SKY,HALL,SND,SIT,S,REWQ,rewNext,LIVE,FIND,UPD,sendOff,openJ,render,TODAY,YEAR,WALK,RECAP,FEST,GUARD,ARMOUR,setArm:v=>{ARMP=v}});const VDIR='art",1).replace('slow>24&&q>.55','slow>24&&q>9').replace('++slow>30&&q>.5','++slow>30&&q>9');return await r.fulfill(body=t,content_type='text/html')
      await r.continue_()
    await c.route('**/*',rt);L={'hq_data_v1':json.dumps(data or D),**({} if film else {'hq_film_off':'1'}),**ls}
    await g.add_init_script("if(!localStorage.getItem('__i')){const o=%s;for(const k in o)localStorage.setItem(k,o[k]);localStorage.setItem('__i','1')}"%json.dumps(L));await g.goto(U+q);return g
  async def __aexit__(s,*a):
    await s.b.close();await s.p.stop();s.srv.kill()
