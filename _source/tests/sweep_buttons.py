import os
import asyncio,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
P=('hq','today','habits','goals','journal','library','settings')
SK=('syncNow','sypull','jotnow','coachnow','lite|')
async def main(only=None):
  async with H() as h:
    for nm,w,hh,ph in(('laptop',1536,730,False),('phone',390,844,True)):
      if only and nm!=only:continue
      for p in P:
        g=await h.page(w,hh,ph,q='?alert=1#'+p);E=g.evaluate;errs=[];g.on('pageerror',lambda e:errs.append(str(e)[:200]))
        g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.wait_for_timeout(2200)
        await E("""()=>{window.__base=JSON.stringify(__H().S);window.open=()=>null;window.__key=b=>[b.dataset.act||'',b.className,b.dataset.k||'',b.dataset.p||'',b.type,(b.dataset.act?'':b.innerText.slice(0,20)),Object.keys(b.dataset).join()].join('|');
          window.__sig=()=>{const c=document.body.cloneNode(true);c.querySelectorAll('canvas,script,style,.clock').forEach(x=>x.remove());return c.innerHTML.length+'|'+[...c.querySelectorAll('[class]')].map(e=>e.className.baseVal??e.className).join(' ').length+'|'+JSON.stringify(__H().S).length+'|'+location.hash+'|'+document.body.className+'|'+Object.entries(localStorage).map(x=>x[1].length).join()+c.innerText.length}}""")
        seen=await E("()=>{const m=new Map;[...document.querySelectorAll('#app button,#app a,#hero button,#hero a,.top button,.top a,.film button')].forEach(b=>{const k=__key(b);if(!m.has(k)&&!b.disabled)m.set(k,1)});return [...m.keys()]}")
        dead=[];er=[];n=0
        for k in seen:
          if any(s in k for s in SK) or 'Choose' in k:continue
          r=await E("""async k=>{const Q=s=>document.querySelectorAll(s);
            if(location.hash!=='#'+'%s'){location.hash='%s';await new Promise(r=>setTimeout(r,900))}
            const S=__H().S,b0=JSON.parse(__base);for(const x in b0)S[x]=b0[x];__H().render();await new Promise(r=>setTimeout(r,60));
            const b=[...Q('#app button,#app a,#hero button,#hero a,.top button,.top a,.film button')].find(b=>__key(b)===k);if(!b)return 'gone';
            const a=__sig();b.click();await new Promise(r=>setTimeout(r,350));const z=__sig();const same=a===z;
            // inside any drawer that opened, press each kind of button once
            return same?'dead':'ok'}"""%(p,p),k);n+=1
          if errs:er.append((k[:70],errs[:]));errs.clear()
          if r!='ok':dead.append((r,k[:80]))
          for _ in range(2):
            await E("()=>{for(const s of['#modal .btn.sm[data-act]','#yr .ycl','#wlk [data-w=close],#wlk .wkq','#ltr [data-lv=close]','#rcp .rcx,#rcp button','#sit .stx']){}document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))}")
          await E("()=>{const H=__H();try{H.YEAR.close()}catch(e){}try{H.RECAP.close()}catch(e){}try{H.WALK.close()}catch(e){}try{H.SIT.close&&H.SIT.close()}catch(e){}document.getElementById('modal').innerHTML='';H.REWQ.length=0;document.getElementById('rew')?.remove();document.body.classList.remove('wide')}")
          if await E("__H().HALL.on"):
            await g.close();g=await h.page(w,hh,ph,q='?alert=1#'+p);E=g.evaluate;g.on('pageerror',lambda e:errs.append(str(e)[:200]));g.on('dialog',lambda d:asyncio.ensure_future(d.accept()));await g.wait_for_timeout(1500)
            await E("""()=>{window.__base=JSON.stringify(__H().S);window.__key=b=>[b.dataset.act||'',b.className,b.dataset.k||'',b.dataset.p||'',b.type,(b.dataset.act?'':b.innerText.slice(0,20)),Object.keys(b.dataset).join()].join('|');window.__sig=()=>{const c=document.body.cloneNode(true);c.querySelectorAll('canvas,script,style,.clock').forEach(x=>x.remove());return c.innerHTML.length+'|'+[...c.querySelectorAll('[class]')].map(e=>e.className.baseVal??e.className).join(' ').length+'|'+JSON.stringify(__H().S).length+'|'+location.hash+'|'+document.body.className+'|'+Object.entries(localStorage).map(x=>x[1].length).join()+c.innerText.length}}""")
        print(nm,p,'pressed',n,'no change:',dead,'ERR' if er else '',er);await g.close()
asyncio.run(main(sys.argv[1] if len(sys.argv)>1 else None))
