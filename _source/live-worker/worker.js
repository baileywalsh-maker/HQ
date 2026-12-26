// HQ live link: a Cloudflare Worker (free plan). Passes changes between Bailey's devices the moment they happen.
// It never sees what is in them: every message is locked (AES-GCM) with a key that only lives in the private HQ-sync repo and on his devices.
//   GET  /room/<64 hex>   (websocket)  whatever one device sends, the others in the room get
//   POST /words/<64 hex>  {d}          keeps the locked alert words, so a closed phone can show the right text
//   GET  /words/<64 hex>  -> {d}
// Nothing else is stored. GitHub (HQ-sync) stays the real copy of the data.
import { DurableObject } from 'cloudflare:workers';
const ORIGIN = 'https://baileywalsh-maker.github.io', MAX = 900000, MAX_SOCKETS = 12;
const cors = {'access-control-allow-origin': ORIGIN, 'access-control-allow-methods': 'GET,POST,OPTIONS', 'access-control-allow-headers': 'content-type', 'access-control-max-age': '86400'};
const json = (o, s = 200) => new Response(JSON.stringify(o), {status: s, headers: {...cors, 'content-type': 'application/json', 'cache-control': 'no-store'}});
export default {
  async fetch(req, env){
    if(req.method === 'OPTIONS') return new Response(null, {status: 204, headers: cors});
    if(new URL(req.url).pathname === '/cal') return cal(req);
    const m = new URL(req.url).pathname.match(/^\/(room|words)\/([a-f0-9]{64})$/);
    if(!m) return json({ok: true, name: 'hq-live'});
    const origin = req.headers.get('origin');
    if(origin && origin !== ORIGIN) return json({error: 'origin'}, 403);
    if(m[1] === 'room' && (req.headers.get('upgrade') || '').toLowerCase() !== 'websocket') return json({error: 'websocket only'}, 426);
    return env.ROOM.get(env.ROOM.idFromName(m[2])).fetch(req);
  }
};
// POST /cal {u}: fetches his published Outlook calendar (Outlook refuses web pages) and hands it straight back. Only Outlook .ics links, only for HQ, nothing kept.
const okCal = s => { try{ const u = new URL(s); return u.protocol === 'https:' && !u.port && !u.username && /^outlook\.(live|office365|office)\.com$/.test(u.hostname) && /\.ics$/i.test(u.pathname) ? u.href : ''; }catch(e){ return ''; } };
async function cal(req){
  if(req.method !== 'POST' || req.headers.get('origin') !== ORIGIN) return json({error: 'no'}, 403);
  let u; try{ const t = await req.text(); if(t.length > 3000) throw 0; u = okCal(JSON.parse(t).u); }catch(e){ u = ''; }
  if(!u) return json({error: 'link'}, 400);
  try{ let r; for(let i = 0; i < 3; i++){ r = await fetch(u, {redirect: 'manual', headers: {accept: 'text/calendar'}}); if(r.status < 300 || r.status > 399) break; u = okCal(new URL(r.headers.get('location') || '', u).href); if(!u) return json({error: 'moved'}, 502); }
    if(!r.ok) return json({error: 'outlook'}, r.status === 404 || r.status === 410 ? 404 : 502);
    const t = await r.text(); if(t.length > 6000000 || !t.includes('BEGIN:VCALENDAR')) return json({error: 'not a calendar'}, 502);
    return new Response(t, {headers: {...cors, 'content-type': 'text/calendar; charset=utf-8', 'cache-control': 'no-store'}});
  }catch(e){ return json({error: 'outlook'}, 502); }
}
export class Room extends DurableObject {
  constructor(ctx, env){ super(ctx, env); ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); }
  async fetch(req){
    if(new URL(req.url).pathname.startsWith('/words/')){
      if(req.method === 'GET') return json({d: (await this.ctx.storage.get('words')) || null});
      if(req.method !== 'POST') return json({error: 'method'}, 405);
      let b; try{ const t = await req.text(); if(t.length > MAX) return json({error: 'too big'}, 413); b = JSON.parse(t); }catch(e){ return json({error: 'bad json'}, 400); }
      if(!b || typeof b.d !== 'string') return json({error: 'd'}, 400);
      await this.ctx.storage.put('words', b.d); return json({ok: true});
    }
    if(this.ctx.getWebSockets().length >= MAX_SOCKETS) return json({error: 'full'}, 429);
    const [a, b] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(b); this.count();
    return new Response(null, {status: 101, webSocket: a});
  }
  count(gone){ const all = this.ctx.getWebSockets().filter(w => w !== gone); for(const w of all) try{ w.send('n' + all.length); }catch(e){} }
  webSocketMessage(ws, m){ if(typeof m !== 'string' || m.length > MAX) return; for(const w of this.ctx.getWebSockets()) if(w !== ws) try{ w.send(m); }catch(e){} }
  webSocketClose(ws, code){ try{ ws.close(1000); }catch(e){} this.count(ws); }
  webSocketError(ws){ this.count(ws); }
}
