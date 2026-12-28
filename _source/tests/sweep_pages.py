import os
import asyncio,sys,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h import *
P=('hq','today','habits','goals','journal','library','settings')
async def main():
  async with H() as h:
    for nm,w,hh,ph in(('1920',1920,917,False),('1366',1366,768,False),('820',820,1100,False),('phone',390,844,True),('small',360,640,True)):
      for p in P:
        g=await h.page(w,hh,ph,q='?alert=1#'+p);E=g.evaluate;bad=[];g.on('response',lambda r:bad.append((r.status,r.url[-60:])) if r.status>=400 else None)
        await g.wait_for_timeout(2600)
        r=await E("""()=>{const o=[],W=innerWidth;for(const e of document.querySelectorAll('#app *')){if(e.closest('svg,canvas,.film,.stage,#fx'))continue;const s=getComputedStyle(e);if(s.visibility==='hidden'||s.display==='none')continue;const r=e.getBoundingClientRect();if(!r.width)continue;
          const t=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
          if(t&&(r.right>W+2||r.left<-2)&&!e.closest('[style*=overflow],.yrs,.scx')){let q=e.parentElement,sc=false;while(q){if(/auto|scroll/.test(getComputedStyle(q).overflowX)&&q!==document.body){sc=true;break}q=q.parentElement}if(!sc)o.push('off:'+e.className+':'+e.textContent.slice(0,30))}
          if(t&&e.scrollWidth>e.clientWidth+3&&e.clientWidth>0&&/hidden|clip/.test(s.overflowX)&&s.textOverflow!=='ellipsis')o.push('cut:'+e.className+':'+e.textContent.slice(0,30));
          if(e.tagName==='BUTTON'&&!e.disabled&&W<=700&&(r.height<30||r.width<24))o.push('tiny:'+(e.dataset.act||e.className)+':'+Math.round(r.width)+'x'+Math.round(r.height))}
          const im=[...document.images].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.src.slice(-40));return {over:document.documentElement.scrollWidth-W,issues:[...new Set(o)].slice(0,14),im}}""")
        await g.screenshot(path=f'/tmp/t/S_{nm}_{p}.png',full_page=True)
        if r['over']>0 or r['issues'] or r['im'] or bad:print(nm,p,json.dumps(r),bad[:5])
        await g.close()
if __name__=='__main__':asyncio.run(main())
