exec(open('/tmp/t1.py').read())
import re
ids='koi cape blossom aurora banners streamers fire cranes bridge lanterns fireworks meteors floats boat stars'.split()
WAIT={'cranes':17000,'fireworks':12000,'lanterns':9000}
async def go():
    srv=subprocess.Popen(['python3','-m','http.server','8765','-d','/home/claude/hq'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']);c=await b.new_context(viewport={'width':1440,'height':810},service_workers='block');g=await c.new_page();g.on('pageerror',lambda e:print('ERR',e))
        async def rt(r):
            t=open('/home/claude/hq/index.html').read().replace("const VDIR='art","window.__H=()=>({SKY,HALL,SND,FACTS:facts()});const VDIR='art",1).replace('slow>24&&q>.55','slow>24&&q>9');await r.fulfill(body=t,content_type='text/html')
        await g.route(lambda u:u.split('#')[0].endswith('8765/'),rt);await g.add_init_script(f"localStorage.setItem('hq_data_v1',{json.dumps(state(dict(top=999999,got={k:{'on':'2026-12-01'} for k in ids},off={k:1 for k in ids})))})")
        await g.goto('http://localhost:8765/');await g.wait_for_timeout(7000);await g.evaluate("__H().SKY.test={el:30,w:{code:1,cloud:15,wind:15}}")
        for k in ids:
            if k in('fire','boat'):await g.evaluate("__H().SKY.test={el:-1,w:{code:1,cloud:10,wind:15}}")
            else:await g.evaluate("__H().SKY.test={el:30,w:{code:1,cloud:15,wind:15}}")
            await g.evaluate(f"__H().HALL.peek('{k}')");await g.wait_for_selector('#hall.look',timeout=20000);await g.wait_for_timeout(1500)
            r=await g.evaluate("(()=>{const r=document.querySelector('.halo').style;return [r.left,r.top,r.width].map(parseFloat)})()")
            if k in('banners',):await g.screenshot(path='/tmp/peek.png')
            await g.wait_for_timeout(WAIT.get(k,4500));await g.add_style_tag(content='#hall>*:not(canvas){visibility:hidden!important}.top,.dock,nav{visibility:hidden!important}');
            if k in('meteors','fireworks','cranes'):
                import io,numpy as np;from PIL import Image as I;best=(-1,)
                for n in range(26):
                    d=await g.screenshot();im=I.open(io.BytesIO(d)).convert('RGB');A=np.asarray(im,float)[60:330,100:900]
                    sc=(A.max(2)>150).sum() if k=='fireworks' else 0
                    if k=='meteors':L=A.mean(2);sc=(L-np.asarray(im.filter(__import__('PIL.ImageFilter',fromlist=['x']).MedianFilter(9)).convert('L'),float)[60:330,100:900]).clip(18).sum()
                    if k=='cranes':t=await g.evaluate('performance.now()/1000%20');sc=-abs(t-11.5)
                    if n==0 or sc>best[0]:best=(sc,d)
                    await g.wait_for_timeout(500 if k=='cranes' else 60)
                open(f'/tmp/u_{k}.png','wb').write(best[1])
            else:await g.screenshot(path=f'/tmp/u_{k}.png')
            await g.evaluate("[...document.querySelectorAll('style')].pop().remove()");print(k,[round(x) for x in r])
            json.dump(r,open(f'/tmp/u_{k}.json','w'));await g.mouse.click(720,20) if 0 else await g.keyboard.press('Escape');await g.wait_for_timeout(500)
        await b.close()
    srv.kill()
asyncio.run(go())
from PIL import Image
S=Image.new('RGB',(1600,630))
for i,k in enumerate(ids):
    a=Image.open(f'/tmp/u_{k}.png').convert('RGB');x,y,w=json.load(open(f'/tmp/u_{k}.json'));cx,cy=x+w/2,y+w/2;
    if k=='koi':cx,cy,w=850,545,250
    if k=='cranes':cx,cy=830,190
    if k=='cape':w=170
    if k=='streamers':cy,w=430,250
    W=max(210,min(620,w*1.25)) if k not in('aurora','stars','cranes','meteors','lanterns','fireworks') else 640
    W=min(W,1440);H=W/1.6;x0=min(max(0,cx-W/2),1440-W);y0=min(max(0,cy-H/2),810-H);t=a.crop((round(x0),round(y0),round(x0+W),round(y0+H))).resize((480,300),Image.LANCZOS);t.save(f'/home/claude/hq/art/w/un_{k}.webp',quality=82,method=6);S.paste(t.resize((320,200)),(i%5*320,i//5*210))
S.save('/tmp/q.png')
