import os
import asyncio,sys,json,base64,hashlib;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import h as HH
from h import *
F={};n=0
def put(p,t):
  global n;n+=1;F[p]=(t,hashlib.sha1((str(n)+t).encode()).hexdigest())
async def api(r):
  q=r.request;u=q.url.split('?')[0]
  H={'access-control-allow-origin':'*','access-control-expose-headers':'etag','content-type':'application/json'}
  if q.method=='OPTIONS':return await r.fulfill(status=204,headers={**H,'access-control-allow-headers':'*','access-control-allow-methods':'*'})
  if '/contents/' not in u:return await r.fulfill(status=200,headers=H,body=json.dumps({'private':True,'permissions':{'push':True}}))
  if 'jot-sync' in u:return await r.fulfill(status=404,headers=H,body='{}')
  p=u.split('/contents/')[1]
  if q.method=='PUT':
    b=json.loads(q.post_data);cur=F.get(p)
    if cur and cur[1]!=b.get('sha'):return await r.fulfill(status=409,headers=H,body='{}')
    put(p,base64.b64decode(b['content']).decode());return await r.fulfill(status=200,headers=H,body=json.dumps({'content':{'sha':F[p][1]}}))
  if p not in F:return await r.fulfill(status=404,headers=H,body='{}')
  t,s=F[p]
  if q.headers.get('if-none-match')=='"%s"'%s:return await r.fulfill(status=304,headers={**H,'etag':'"%s"'%s})
  if 'raw' in (q.headers.get('accept') or ''):return await r.fulfill(status=200,headers={**H,'etag':'"%s"'%s},body=t)
  await r.fulfill(status=200,headers={**H,'etag':'"%s"'%s},body=json.dumps({'sha':s,'content':base64.b64encode(t.encode()).decode(),'encoding':'base64','size':len(t)}))
async def main():
  put('hq-sync.json',json.dumps(json.load(open(__import__('os').environ['HQ_DATA']))))
  async with H() as h:
    G=[]
    for w,hh,ph in((1366,768,False),(390,844,True)):
      g=await h.page(w,hh,ph,q='?alert=1#today');await g.context.route('https://api.github.com/**',api);await g.evaluate("localStorage.setItem('hq_sync_token','x')");await g.goto('about:blank');await g.goto(U+'?alert=1#today');G.append(g)
    a,b=G;await a.wait_for_timeout(9000)
    async def both(js,want,t=30):
      for i in range(t*2):
        x,y=await a.evaluate(js),await b.evaluate(js)
        if x==want and y==want:return i/2
        await a.wait_for_timeout(500)
      return ('NOT EQUAL',x,y)
    T="__H().S.tasks"
    f=a.locator('#app form[data-form=task]');await f.locator('input').first.fill('From laptop');await f.locator('button').last.click()
    f=b.locator('#app form[data-form=task]');await f.locator('input').first.fill('From phone');await f.locator('button').last.click()
    print('both add at once',await both(T+".filter(t=>/^From (laptop|phone)$/.test(t.title)).length",2))
    await b.evaluate("(()=>{const t=__H().S.tasks.find(t=>t.title==='From laptop');document.querySelector(`#app [data-act=task][data-id=\"${t.id}\"]`).click()})()")
    print('ticked on phone',await both(T+".find(t=>t.title==='From laptop').done",True))
    await a.evaluate("(()=>{const t=__H().S.tasks.find(t=>t.title==='From phone');document.querySelector(`#app [data-act=tdel][data-id=\"${t.id}\"]`).click()})()")
    print('deleted on laptop',await both(T+".some(t=>t.title==='From phone')",False))
    # a review being typed on the laptop while the phone ticks a habit
    await a.evaluate("(()=>{const {S,TODAY,openJ,render}=__H();S.journal.push({id:'j-Daily-'+TODAY,type:'Daily',date:TODAY,rating:null,done:false,body:{},carry:{},carryNote:''});render();openJ('j-Daily-'+TODAY)})()")
    L=a.locator('#modal textarea').nth(1);await L.click();asyncio.ensure_future(b.evaluate("document.querySelector('#app [data-act=habit]:not(.on)').click()"));await a.keyboard.type('typed slowly while the phone syncs away in the background',delay=170);print('typed',repr(await L.input_value()))
    print('review text on both',await both("Object.values(__H().S.journal.find(j=>j.id==='j-Daily-'+__H().TODAY)?.body||{}).join()",'typed slowly while the phone syncs away in the background'))
    print('counts equal',await both("0+(JSON.stringify(__H().S.log[__H().TODAY].done).length>0)",1),*[await x.evaluate("JSON.stringify([__H().S.tasks.length,__H().S.log[__H().TODAY].done.length,__H().S.journal.length])") for x in G])
    # travel mode set up on the laptop, seen on the phone, ended on the phone (hq-v57)
    await a.evaluate("document.querySelector('#modal').innerHTML='';location.hash='#habits'");await b.evaluate("location.hash='#habits'");await a.wait_for_timeout(1500);await a.keyboard.press('Escape')
    tap=lambda g,q:g.evaluate("q=>document.querySelector(q).click()",q)
    await tap(a,'[data-act=tron]');await a.wait_for_timeout(300);await tap(a,'[data-act=tron]');await a.wait_for_timeout(300);await tap(a,'[data-act=trip]')
    print('travel on, both show 2 habits',await both("document.querySelectorAll('.dojo .fuda button').length+'/'+!!document.querySelector('.trv.on')",'2/true'))
    await tap(b,'[data-act=trip]');print('travel off on phone',await both("__H().S.trips.length+'/'+!!document.querySelector('.trv.on')",'0/false'))
asyncio.run(main())
