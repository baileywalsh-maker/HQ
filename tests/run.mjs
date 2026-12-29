// Quick checks before every push: node tests/run.mjs
import fs from 'fs';
const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const sw = fs.readFileSync(new URL('../sw.js', import.meta.url), 'utf8');
const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
let fail = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail++; };
try { new Function(js); ok(true, 'script parses'); } catch (e) { ok(false, 'script parses: ' + e.message); }
const v = html.match(/HQ_VERSION='([^']+)'/)?.[1], c = sw.match(/CACHE = '([^']+)'/)?.[1];
ok(v && v === c, `version matches in index.html and sw.js (${v} / ${c})`);
ok(html.includes("const KEY='hq_data_v1'"), 'storage key unchanged (saved data stays readable)');
ok(/function migrate\(\)/.test(js), 'upgrade step present');
ok(/function coachDue\(/.test(js) && /const hDue=/.test(js) && !/h\.days\.includes\(DOW\[parse\(d\)/.test(js), 'Gym habit: every due check goes through hDue (follows the COACH plan)');
ok(/weeks=\{\.\.\.\(old\.weeks/.test(js), 'COACH plan: older weeks are kept, never dropped');
ok(/if\(isTick\(g\)\)return;/.test(js), 'Tick-only goals: recalc never un-achieves them');
ok(/function film\(\)/.test(js) && fs.readdirSync(new URL('../art/', import.meta.url)).concat(fs.readdirSync(new URL('../art/x/', import.meta.url)).map(f=>'x/'+f)).filter(f=>f!=='x'&&f!=='film'&&f!=='x/win').every(f=>sw.includes("'./art/"+f+"'")), 'Every scene picture is saved for offline');
{ // honour record: repaired, only ever goes up, survives two devices
  const pick=(a,b)=>js.slice(js.indexOf(a),js.indexOf(b,js.indexOf(a)));
  const fix=new Function(pick('function gameFix(','\n/* best count')+';return gameFix')();
  const a=fix({top:'900',got:['koi'],off:null,hi:{tasks:5,x:'bad'}});
  ok(a.top===900&&a.got.koi&&a.hi.tasks===5&&!('x' in a.hi)&&fix(undefined).top===0&&fix([]).got&&fix('x').top===0, 'Unlocks: a damaged record is repaired, nothing earned is lost');
  const line=js.split('\n').findIndex(l=>l.includes('const lg=gameFix(l.game)')),blk=js.split('\n').slice(line,line+2).join('\n');
  const mg=new Function('gameFix','merge3','toArr','toObj','b','l','r','const o={};'+blk+';return o.game');
  const m3=new Function(pick('function merge3(','\nconst toArr')+';return merge3')(),tA=o=>Object.entries(o||{}).map(([id,v])=>({id,...v})),tO=x=>Object.fromEntries(x.map(({id,...v})=>[id,v]));
  const g=mg(fix,m3,tA,tO,{game:{top:5,got:{},off:{}}},{game:{top:50,got:{koi:{on:'2026-12-02'}},off:{koi:1},hi:{tasks:9}}},{game:{top:70,got:{koi:{on:'2026-12-01'},fire:{on:'2026-12-03'}},off:{},hi:{tasks:4,ms:2}}});
  ok(g.top===70&&g.got.fire&&g.got.koi.on==='2026-12-01'&&g.hi.tasks===9&&g.hi.ms===2&&g.off.koi, 'Unlocks: laptop and phone join up, best of both kept');
  const ids=[...js.slice(js.indexOf('const UNL=['),js.indexOf('const NIGHT')).matchAll(/^\s*(?:const UNL=\[)?\['(\w+)'/gm)].map(m=>m[1]);
  ok(ids.length===24&&ids.every(k=>fs.existsSync(new URL(`../art/x/un_${k}.webp`,import.meta.url))), 'Unlocks: all 24 have their picture');
}


{ const W=['wide','tall','habits','today','goals','settings','library','journal'], base=new URL('../art/x/', import.meta.url), miss=[];
  for(const k of W){ for(const v of ['day','night','lamps','gold','snow','move', ...(k==='wide'||k==='tall'?['over','mask']:[])]){ if(k==='journal'&&v==='snow')continue; const f='win/'+k+'_'+v+(v==='mask'?'.png':'.webp'); if(!fs.existsSync(new URL(f,base)))miss.push(f); }
    if(!fs.existsSync(new URL(k+'_sea.webp',base)))miss.push(k+'_sea.webp'); }
  ok(!miss.length, 'Seasons: every winter picture and every spring/summer map is there'+(miss.length?' ('+miss.slice(0,4).join()+')':'')); }
ok(js.includes("KF='live.json'") && !/hq_live_key'\s*,\s*'/.test(js), 'Live link: the key is only ever read from the private repo');
ok(/WIRE\.over\(next\)/.test(js) && /WIRE\.rebase\(sent,sentAt\)/.test(js), 'Live link: a slow GitHub merge cannot undo a live change');
ok(/copy before going back/.test(js), 'Go back to a day: saves what is there first');
ok(!/hq_film'/.test(js)&&/INTRO\.play\(\)/.test(js),'Opening film: every open, no once-a-day limit');
ok(/registration\.scope/.test(sw)&&/\?alert=1#today/.test(sw),'Alerts: open HQ itself, on the right page');
ok(/'repeats','sits','letters'\]\.forEach\(k=>o\[k\]=merge3/.test(js)&&/'repeats','sits','letters'\],M=/.test(js),'Focus sittings and letters: sync both ways');
ok(/\(S\.letters\|\|\[\]\)\.filter\(x=>x\.read\)\.forEach/.test(js)&&!/body:[^,;]*\.text/.test(js),'Letters: a sealed one is never searched or put in an alert');
ok((js.match(/addEventListener\('keydown',key,true\)/g)||[]).length===(js.match(/removeEventListener\('keydown',key,true\)/g)||[]).length,'Typing: the opening film lets go of the keyboard when it ends');
ok(/includes\('\/film\/sword_60'\)/.test(js),'Sword film: kept when old season films are cleared');
ok(/!halfTyped\(\)&&!WALK/.test(js)&&/hq_upd/.test(js),'Auto-update: never over half-typed words, once per version');
ok(/o\.arm=\(l\.arm/.test(js)&&(js.match(/'a'\+ARMOUR\.now\(\)/g)||[]).length===2,'Armour: the choice syncs, and both picture keys know it');
ok(/o\.guard=\(l\.guard/.test(js)&&/2100-guard/.test(js),'Streak guardian: the switch syncs, the alert is there');
process.exit(fail ? 1 : 0);
