import os
import asyncio,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
R=[]
def ck(n,ok,x=''):R.append(ok);print(('  ok   ' if ok else 'FAIL   ')+n,'' if ok else str(x)[:300])
async def main():
  async with H() as h:
    for nm,w,hh,ph in(('laptop',1536,730,False),('phone',390,844,True)):
      print(nm);g=await h.page(w,hh,ph,q='?alert=1#library');E=g.evaluate;g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.wait_for_timeout(2500)
      async def go(p):await E("p=>{location.hash=p}",p);await g.wait_for_timeout(1300)
      async def step(n,f):
        try:
          r=await f();ck(n,bool(r) if not isinstance(r,tuple) else r[0],r)
        except Exception as e:ck(n,False,str(e)[:260])
      N="document.querySelectorAll('#app [data-act=openN]').length"
      async def na():
        a=await E(N);await g.locator('#app [data-k=na]').click();await g.wait_for_timeout(300);b=await E(N);c=await E("document.querySelector('#app [data-k=na]').className");await g.locator('#app [data-k=all]').first.click();return ('on' in c and b<=a,a,b,c)
      await step('library "Not applied" filter',na)
      async def form(page,sel,txt,lst):
        await go(page);a=await E(f"__H().S.{lst}.length");f=g.locator(sel).first;await f.locator('input[type=text],input:not([type])').first.fill(txt);await f.locator('button').last.click();await g.wait_for_timeout(350);return (await E(f"__H().S.{lst}.length")==a+1,await E(f"__H().S.{lst}.length"),a)
      fs=[]
      for p in('today','habits','goals','library'):
        await go(p);fs+=[(p,x) for x in await E("[...document.querySelectorAll('#app form')].map(f=>f.dataset.form)")]
      print('  forms',sorted(set(fs)))
      L={'task':'tasks','taskt':'tasks','pool':'tasks','taskd':'tasks','habit':'habits','goal':'goals','ms':'ms','lib':'lib','rep':'repeats','gnext':'tasks','gstep':'tasks','tmrw':'tasks'}
      for p,f in sorted(set(fs)):
        l=L.get(f)
        if not l:
          print('  ? form',p,f);continue
        await step(f'add via {p}/{f}',lambda p=p,f=f,l=l:form(p,f'#app form[data-form={f}]','Test '+f,l))
      async def undo():
        await go('today');a=await E("JSON.stringify(__H().S.tasks)");await E("document.querySelector('#app [data-act=tdel]').click()");await g.wait_for_timeout(300);b=await E("__H().S.tasks.length");await g.locator('.toast.undo button').click();await g.wait_for_timeout(300);return (await E("JSON.stringify(__H().S.tasks)")==a and b<len(json.loads(a)),b)
      await step('delete a task then Undo',undo)
      async def tick():
        await go('habits');a=await E("(__H().S.log[__H().TODAY].done||[]).length");await g.locator('.fuda button:not(.on)').first.click();await g.wait_for_timeout(200);b=await E("__H().S.log[__H().TODAY].done.length");await g.locator('.fuda button.on').last.click();await g.wait_for_timeout(200);return (b==a+1 and await E("__H().S.log[__H().TODAY].done.length")==a,a,b)
      await step('tick and untick a habit',tick)
      async def focus():
        await go('today');await g.locator('.sitb').first.click();await g.wait_for_timeout(700);on=await E("__H().SIT.on");await g.keyboard.press('Escape');await g.wait_for_timeout(600);return (on and not await E("__H().SIT.on"),on)
      await step('focus opens and closes',focus)
      async def find():
        await E("__H().FIND.open()");await g.wait_for_timeout(300);await g.keyboard.type('looksmax');await g.wait_for_timeout(300);t=await E("document.querySelector('.fnl')?.innerText");await g.keyboard.press('Enter');await g.wait_for_timeout(2500);r=await E("[location.hash,!!document.querySelector('#modal .drawer'),__H().FIND.on]");await E("document.querySelector('#modal .btn.sm')?.click()");return (r[0]=='#library' and r[1] and not r[2],r,t)
      await step('search opens a note',find)
      for k,o in(('YEAR','YEAR.open()'),('RECAP','RECAP.open()'),('WALK',"WALK.open()"),('WALK',"WALK.open('week')")):
        async def ov(k=k,o=o):
          await E("__H()."+o);await g.wait_for_timeout(900);a=await E(f"__H().{k}.on");await g.keyboard.press('Escape');await g.wait_for_timeout(700);b=await E(f"__H().{k}.on");
          if b:await E(f"__H().{k}.close()")
          return (a and not b,a,b)
        await step(o+' opens, Escape closes',ov)
      async def rev():
        await go('journal');await E("(()=>{const {S,TODAY,openJ,render}=__H();if(!S.journal.some(j=>j.id==='j-Daily-'+TODAY))S.journal.push({id:'j-Daily-'+TODAY,type:'Daily',date:TODAY,rating:null,done:false,body:{},carry:{},carryNote:''});render();openJ('j-Daily-'+TODAY)})()");await g.wait_for_timeout(500);await g.locator('#modal textarea').nth(1).fill('hello');await g.locator('#modal [data-act=jdone]').click();await g.wait_for_timeout(500);r=await E("(()=>{const j=__H().S.journal.find(j=>j.id==='j-Daily-'+__H().TODAY);return [j.done,j.late,JSON.stringify(j.body)]})()");await g.wait_for_timeout(6000);await g.keyboard.press('Escape');return (r[0] and not r[1] and 'hello' in r[2],r)
      await step('write and file a review (not late today)',rev)
      async def save():
        a=await E("[__H().S.tasks.length,__H().S.lib.length,__H().S.goals.length,__H().S.habits.length]");await g.reload();await g.wait_for_timeout(3000);b=await E("[__H().S.tasks.length,__H().S.lib.length,__H().S.goals.length,__H().S.habits.length]");return (a==b,a,b)
      await step('everything still there after a refresh',save);await g.close()
      # valley: walk into every place and back
      g=await h.page(w,hh,ph);E=g.evaluate;await g.wait_for_function("__H().HALL.on",timeout=60000);await g.wait_for_timeout(3000)
      for i,p in enumerate(('hq','today','habits','goals','journal','library','settings')):
        async def fly(i=i,p=p):
          await E("i=>document.querySelectorAll('#hall .gsign')[i].click()",i);await g.wait_for_function("!__H().HALL.on",timeout=25000);await g.wait_for_timeout(500);a=await E("[location.hash,document.body.className,document.querySelector('#app').innerText.length]");await E("[...document.querySelectorAll('button,a')].find(b=>b.innerText.trim()==='Valley').click()");await g.wait_for_function("__H().HALL.on&&!__H().HALL.busy",timeout=25000);await g.wait_for_timeout(700);return (p in a[0] and a[2]>100,a)
        await step('valley to '+p+' and back',fly)
      await g.close()
    print('PASSED',sum(R),'of',len(R))
asyncio.run(main())
