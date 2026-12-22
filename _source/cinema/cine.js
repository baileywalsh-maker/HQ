
/* ================= CINEMATIC SKIN (preview): the film frame + the moments. Reads state, never writes it. ================= */
const KJ=__KJ__;
const kj=(s,h)=>`<svg viewBox="0 -880 ${s.length*1000} 1000" aria-hidden="true">${[...s].map((c,i)=>`<path transform="translate(${i*1000} 0) scale(1 -1)" d="${KJ[c]||''}"/>`).join('')}</svg>`;
const LX=[14.2,22.8,33.6,44.9,55.6,66.4,75.6,88.3],CALM=matchMedia('(prefers-reduced-motion: reduce)');
let HR='',HL=-1;
const art=n=>`art/${n}.webp`,pic=(n,c='',s='')=>`<img src="${art(n)}" class="${c}" style="${s}" alt="" decoding="async">`;
function mainGoal(){return S.goals.find(g=>g.status==='Active'&&!isTick(g))}
function heroCopy(r){
  const t=liveToday(),open=S.tasks.filter(x=>!x.done&&x.date&&x.date<=TODAY).length,w=S.journal.filter(j=>!j.done).length,g=mainGoal(),gp=g?goalProg(g):0,ms=g?S.ms.filter(m=>m.goal===g.id):[];
  const tod=S.tasks.filter(x=>x.date===TODAY),H=(k,h,l,x='')=>`<span class="kj">${kj(k)}</span><h1>${h}</h1><p class="lead">${l}</p>${x}`;
  if(r==='hq'){const a=(h,b,l,c='')=>`<a href="#${h}" class="${c}"><b>${b}</b><span>${l}</span></a>`;
    return `${S.dream&&S.dream.title?`<h1>${esc(S.dream.title)}</h1><div class="tags">${(S.dream.tags||[]).map(x=>`<span class="tag">${esc(x)}</span>`).join('')}</div>${S.dream.line?`<p class="lead">${esc(S.dream.line)}</p>`:''}`:`<h1>Set up HQ</h1><p class="lead">Go to <a href="#settings" style="color:inherit">Settings</a> and connect sync to load your data.</p>`}
    ${g?`<div class="edge" style="top:var(--et)"><b>${pct(gp)}</b>${esc(g.name)}</div>`:''}
    <div class="now">${a('today',t.done.length+'/'+t.dh.length,'habits done')}${a('today',open,open===1?'task open':'tasks open')}${a('journal',w,w===1?'review waiting':'reviews waiting',w?'hot1':'')}${a('habits',streak(),'day streak')}${a('journal',avgRating(7),'average day')}</div>`}
  if(r==='today')return H('今日',nice(TODAY),`${t.done.length} of ${t.dh.length} habits, ${tod.filter(x=>x.done).length} of ${tod.length} tasks`);
  if(r==='habits')return H('習慣','Habits',`${streak()} perfect days in a row`);
  if(r==='goals')return H('目標','Goals',g?`${esc(g.name)} is at ${pct(gp)}, ${ms.filter(m=>m.complete).length} of ${ms.length} milestones cleared`:'Add a goal below');
  if(r==='journal')return H('日記','Journal',w?`${w} ${w===1?'review':'reviews'} waiting, the candle is lit`:'All square, the candle is out');
  if(r==='library')return H('書庫','Library',`${S.lib.length} notes, ${S.lib.filter(x=>!x.applied).length} not applied yet`);
  return H('設定','Settings',syncState.last?'Last synced '+esc(syncState.last):'')}
function film(){
  const r0=(location.hash||'#hq').slice(1),r=ROUTES.some(x=>x[0]===r0)?r0:'hq',el=document.getElementById('hero'),t=liveToday(),g=mainGoal(),gp=g?goalProg(g):0,w=S.journal.some(j=>!j.done);
  const n=t.dh.length,k=n?(t.done.length>=n?8:Math.min(7,Math.round(t.done.length*8/n))):0;
  if(r!==HR){el.className=r+'h';
    const L={hq:pic('hq')+`<div class="hot l" style="position:absolute;inset:0;--p:0">${pic('hq_hot')}</div><div class="tip" style="--p:0"></div>`,today:pic('today_off')+LX.map((x,i)=>pic('today_on','lamp'+(i<k?' on':''),`--x:${x}%`)).join('')+pic('today_on','full'+(k===8?' on':'')),habits:pic('habits'),goals:pic('goals_off')+`<div class="path l" style="position:absolute;inset:0;--p:0">${pic('goals_on')}</div>`,journal:pic('journal_off')+pic('journal_on','full'+(w?' on':'')),library:pic('library'),settings:pic('settings')}[r];
    el.innerHTML=`<div class="film swap"><div class="stage">${L}</div><canvas></canvas></div><div class="copy"></div>`;HR=r;embers(el.querySelector('canvas'));if(HL>=0)scrollTo(0,0)}
  else if(r==='today')el.querySelectorAll('.lamp').forEach((e,i)=>{const on=i<k;if(on&&!e.classList.contains('on'))e.classList.add('lit');if(!on)e.classList.remove('lit');e.classList.toggle('on',on)});
  if(r==='today'){el.querySelector('.full').classList.toggle('on',k===8)}
  if(r==='journal')el.querySelector('.full').classList.toggle('on',w);
  if(r==='hq'||r==='goals')requestAnimationFrame(()=>requestAnimationFrame(()=>el.querySelectorAll('.hot,.tip,.path').forEach(e=>e.style.setProperty('--p',gp.toFixed(3)))));
  el.querySelector('.copy').innerHTML=heroCopy(r);HL=k}
/* embers drifting up through the frame: about 30 dots, stops when off screen */
let EM=0;
function embers(cv){cancelAnimationFrame(EM);if(CALM.matches)return;const x=cv.getContext('2d'),P=[...Array(innerWidth<700?16:32)].map(()=>({x:Math.random(),y:Math.random(),v:.012+Math.random()*.03,s:.5+Math.random()*1.5,p:Math.random()*6}));let l=0;
  const f=t=>{EM=requestAnimationFrame(f);if(t-l<33||document.hidden||scrollY>innerHeight)return;const dt=Math.min(.06,(t-l)/1000);l=t;const W=cv.clientWidth,H=cv.clientHeight,d=Math.min(2,devicePixelRatio);if(cv.width!==W*d){cv.width=W*d;cv.height=H*d}x.setTransform(d,0,0,d,0,0);x.clearRect(0,0,W,H);
    for(const q of P){q.y-=q.v*dt*1.4;q.x+=Math.sin(t/1700+q.p)*.00035+.0002;if(q.y<-.02){q.y=1.02;q.x=Math.random()}const a=(.25+.55*Math.abs(Math.sin(t/900+q.p)))*Math.min(1,q.y*4);x.fillStyle=`rgba(255,${120+q.s*30|0},60,${a*.16})`;x.beginPath();x.arc(q.x*W,q.y*H,q.s*4,0,7);x.fill();x.fillStyle=`rgba(255,${160+q.s*30|0},100,${a})`;x.beginPath();x.arc(q.x*W,q.y*H,q.s,0,7);x.fill()}};EM=requestAnimationFrame(f)}
/* ---- moments: small films that play over a tick ---- */
const fxEl=(c,s,h='')=>{const d=document.createElement('div');d.className='fx '+c;d.style.cssText=s;d.innerHTML=h;document.body.appendChild(d);return d},gone=(e,ms)=>setTimeout(()=>e.remove(),ms);
function slash(r,html){ /* the finished row is cut clean in two */
  for(const k of 'ab'){const d=document.createElement('div');d.className='half item '+k;d.style.cssText=`left:${r.left}px;top:${r.top}px;width:${r.width}px;height:${r.height}px`;d.innerHTML=html;document.body.appendChild(d);gone(d,1100)}
  const a=Math.atan2(-r.height*.42,r.width),L=Math.hypot(r.width,r.height)*1.12;gone(fxEl('slash',`left:${r.left+r.width/2-L/2}px;top:${r.top+r.height/2-1}px;width:${L}px;rotate:${a}rad`),560)}
function flyLight(from,i){ /* a spark leaves the tick and lights the next lantern */
  const st=document.querySelector('#hero .stage');if(!st||HR!=='today')return;const b=st.getBoundingClientRect(),tx=b.left+b.width*LX[i]/100,ty=Math.max(70,b.top+b.height*.70),s=fxEl('spark',`left:0;top:0`),x0=from.left+13,y0=from.top+13;
  s.animate([...Array(13)].map((_,k)=>{const u=k/12;return {transform:`translate(${x0+(tx-x0)*u-6}px,${y0+(ty-y0)*u-Math.sin(u*3.14)*90-6}px) scale(${1-.4*u})`,opacity:u>.95?0:1}}),{duration:620,easing:'cubic-bezier(.4,0,.6,1)'}).onfinish=()=>s.remove()}
function sealFx(k,txt){const d=fxEl('dim',''),s=fxEl('seal','',kj(k)),t=fxEl('sealt','',esc(txt));document.getElementById('app').classList.add('shake');setTimeout(()=>document.getElementById('app').classList.remove('shake'),800);[d,s,t].forEach(e=>gone(e,2500))}
const snap=()=>({t:liveToday(),ms:new Set(S.ms.filter(m=>m.complete).map(m=>m.id)),g:new Set(S.goals.filter(x=>x.status==='Achieved').map(x=>x.id)),j:S.journal.filter(j=>!j.done).length});
document.addEventListener('click',e=>{const el=e.target.closest('[data-act]');if(!el||CALM.matches)return;const a=el.dataset.act;if(!['habit','task','goaltick','mscomp','finish','review','fileJ','saveJ'].includes(a)&&!/file|done/i.test(a))return;
  const id=el.dataset.id,T=S.tasks.find(x=>x.id===id),wasT=T&&T.done,b=snap(),row=el.closest('.item')||el,r=row.getBoundingClientRect(),c=(el.querySelector('.chk')||el).getBoundingClientRect(),html=row.innerHTML;
  setTimeout(()=>{const n=snap();
    if(a==='task'&&T&&T.done&&!wasT)slash(r,html);
    if(a==='habit'&&n.t.done.length>b.t.done.length){const N=n.t.dh.length;flyLight(c,Math.min(7,Math.max(0,Math.round(n.t.done.length*8/N)-1)));if(n.t.done.length===N)setTimeout(()=>sealFx('達成','Every habit done today'),900)}
    const g=[...n.g].find(x=>!b.g.has(x)),m=[...n.ms].find(x=>!b.ms.has(x));
    if(g)setTimeout(()=>sealFx('達成','Goal achieved: '+S.goals.find(x=>x.id===g).name),a==='task'?700:0);else if(m)setTimeout(()=>sealFx('済','Milestone cleared: '+S.ms.find(x=>x.id===m).name),a==='task'?700:0);
    else if(n.j<b.j)sealFx('済','Review filed')},0)},true);
addEventListener('scroll',()=>document.querySelector('.top').classList.toggle('solid',scrollY>90),{passive:true});
