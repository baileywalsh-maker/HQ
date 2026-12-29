const CACHE = 'hq-v56';
const CORE = ['./index.html', './manifest.json', './icon-192.png', './icon-512.png', './icon-180.png', './favicon-32.png', './favicon-64.png', './art/nunito.woff2'];
const ART = ['./art/x/arm_a.webp', './art/x/arm_b.webp', './art/x/goals_day.webp', './art/x/goals_gold.webp', './art/x/goals_lamps.webp', './art/x/goals_move.webp', './art/x/goals_night.webp', './art/x/goals_sea.webp', './art/x/goals_snow.webp', './art/x/habits_day.webp', './art/x/habits_day_cape.webp', './art/x/habits_day_man.webp', './art/x/habits_gold.webp', './art/x/habits_gold_cape.webp', './art/x/habits_gold_man.webp', './art/x/habits_lamps.webp', './art/x/habits_move.webp', './art/x/habits_night.webp', './art/x/habits_night_cape.webp', './art/x/habits_night_man.webp', './art/x/habits_sea.webp', './art/x/habits_snow.webp', './art/x/hq_day.webp', './art/x/hq_gold.webp', './art/x/hq_lamps.webp', './art/x/hq_move.webp', './art/x/hq_night.webp', './art/x/hq_paper.webp', './art/x/hq_steel_day.webp', './art/x/hq_steel_gold.webp', './art/x/hq_steel_night.webp', './art/x/journal_day.webp', './art/x/journal_gold.webp', './art/x/journal_lamps.webp', './art/x/journal_move.webp', './art/x/journal_night.webp', './art/x/journal_sea.webp', './art/x/library_day.webp', './art/x/library_gold.webp', './art/x/library_lamps.webp', './art/x/library_move.webp', './art/x/library_night.webp', './art/x/library_sea.webp', './art/x/library_snow.webp', './art/x/mount_day.webp', './art/x/mount_gold.webp', './art/x/mount_night.webp', './art/x/settings_day.webp', './art/x/settings_gold.webp', './art/x/settings_lamps.webp', './art/x/settings_move.webp', './art/x/settings_night.webp', './art/x/settings_sea.webp', './art/x/settings_snow.webp', './art/x/sh_bamboo.webp', './art/x/sh_branch.webp', './art/x/sh_twig.webp', './art/x/sn_autumn.webp', './art/x/sn_spring.webp', './art/x/sn_summer.webp', './art/x/sn_winter.webp', './art/x/sn_year.webp', './art/x/sp_crane.webp', './art/x/sp_koi.webp', './art/x/sp_lan.webp', './art/x/tall_day.webp', './art/x/tall_day_banners.webp', './art/x/tall_day_blossom.webp', './art/x/tall_day_boat.webp', './art/x/tall_day_bridge.webp', './art/x/tall_day_cape.webp', './art/x/tall_day_fire.webp', './art/x/tall_day_streamers.webp', './art/x/tall_gold.webp', './art/x/tall_gold_banners.webp', './art/x/tall_gold_blossom.webp', './art/x/tall_gold_boat.webp', './art/x/tall_gold_bridge.webp', './art/x/tall_gold_cape.webp', './art/x/tall_gold_fire.webp', './art/x/tall_gold_streamers.webp', './art/x/tall_lamps.webp', './art/x/tall_lamps_banners.webp', './art/x/tall_lamps_blossom.webp', './art/x/tall_lamps_boat.webp', './art/x/tall_lamps_bridge.webp', './art/x/tall_lamps_cape.webp', './art/x/tall_lamps_fire.webp', './art/x/tall_lamps_streamers.webp', './art/x/tall_mask.png', './art/x/tall_move.webp', './art/x/tall_move_banners.webp', './art/x/tall_move_blossom.webp', './art/x/tall_move_boat.webp', './art/x/tall_move_bridge.webp', './art/x/tall_move_cape.webp', './art/x/tall_move_fire.webp', './art/x/tall_move_streamers.webp', './art/x/tall_night.webp', './art/x/tall_night_banners.webp', './art/x/tall_night_blossom.webp', './art/x/tall_night_boat.webp', './art/x/tall_night_bridge.webp', './art/x/tall_night_cape.webp', './art/x/tall_night_fire.webp', './art/x/tall_night_streamers.webp', './art/x/tall_over.webp', './art/x/tall_over_banners.webp', './art/x/tall_over_blossom.webp', './art/x/tall_over_boat.webp', './art/x/tall_over_bridge.webp', './art/x/tall_over_cape.webp', './art/x/tall_over_fire.webp', './art/x/tall_over_streamers.webp', './art/x/tall_sea.webp', './art/x/tall_snow.webp', './art/x/today_day.webp', './art/x/today_gold.webp', './art/x/today_lamps.webp', './art/x/today_move.webp', './art/x/today_night.webp', './art/x/today_sea.webp', './art/x/today_snow.webp', './art/x/un_aurora.webp', './art/x/un_banners.webp', './art/x/un_blossom.webp', './art/x/un_boat.webp', './art/x/un_bridge.webp', './art/x/un_cape.webp', './art/x/un_comet.webp', './art/x/un_cranes.webp', './art/x/un_drums.webp', './art/x/un_fire.webp', './art/x/un_fireworks.webp', './art/x/un_floats.webp', './art/x/un_flute.webp', './art/x/un_foxfire.webp', './art/x/un_jade.webp', './art/x/un_koi.webp', './art/x/un_lanterns.webp', './art/x/un_meteors.webp', './art/x/un_mist.webp', './art/x/un_moon.webp', './art/x/un_petals.webp', './art/x/un_rainbow.webp', './art/x/un_stars.webp', './art/x/un_streamers.webp', './art/x/wide_day.webp', './art/x/wide_day_banners.webp', './art/x/wide_day_blossom.webp', './art/x/wide_day_boat.webp', './art/x/wide_day_bridge.webp', './art/x/wide_day_cape.webp', './art/x/wide_day_fire.webp', './art/x/wide_day_streamers.webp', './art/x/wide_gold.webp', './art/x/wide_gold_banners.webp', './art/x/wide_gold_blossom.webp', './art/x/wide_gold_boat.webp', './art/x/wide_gold_bridge.webp', './art/x/wide_gold_cape.webp', './art/x/wide_gold_fire.webp', './art/x/wide_gold_streamers.webp', './art/x/wide_lamps.webp', './art/x/wide_lamps_banners.webp', './art/x/wide_lamps_blossom.webp', './art/x/wide_lamps_boat.webp', './art/x/wide_lamps_bridge.webp', './art/x/wide_lamps_cape.webp', './art/x/wide_lamps_fire.webp', './art/x/wide_lamps_streamers.webp', './art/x/wide_mask.png', './art/x/wide_move.webp', './art/x/wide_move_banners.webp', './art/x/wide_move_blossom.webp', './art/x/wide_move_boat.webp', './art/x/wide_move_bridge.webp', './art/x/wide_move_cape.webp', './art/x/wide_move_fire.webp', './art/x/wide_move_streamers.webp', './art/x/wide_night.webp', './art/x/wide_night_banners.webp', './art/x/wide_night_blossom.webp', './art/x/wide_night_boat.webp', './art/x/wide_night_bridge.webp', './art/x/wide_night_cape.webp', './art/x/wide_night_fire.webp', './art/x/wide_night_streamers.webp', './art/x/wide_over.webp', './art/x/wide_over_banners.webp', './art/x/wide_over_blossom.webp', './art/x/wide_over_boat.webp', './art/x/wide_over_bridge.webp', './art/x/wide_over_cape.webp', './art/x/wide_over_fire.webp', './art/x/wide_over_streamers.webp', './art/x/wide_sea.webp', './art/x/wide_snow.webp', './art/x/win'];
// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
self.addEventListener('install', e=>{
  const fresh = u => new Request(u, {cache:'reload'});
  e.waitUntil(caches.open(CACHE).then(async c=>{
    await c.addAll(CORE.map(fresh));
    const q = ART.slice(), one = async()=>{ while(q.length){ const u = q.shift(); try{ await c.add(fresh(u)); }catch(x){} } };
    await Promise.all([one(), one(), one(), one()]);
  }).then(()=>self.skipWaiting()));
});
self.addEventListener('activate', e=>{
  e.waitUntil(caches.keys()
    .then(keys=>Promise.all(keys.filter(k=>k!==CACHE&&k!=='hq-rem'&&k!=='hq-film').map(k=>caches.delete(k))))
    .then(()=>self.clients.claim()));
});
self.addEventListener('fetch', e=>{
  const req = e.request;
  if(req.method !== 'GET' || !req.url.startsWith(self.location.origin) || req.headers.has('range')) return; // range = the film streaming
  // The page: network first so a new version shows on next open; saved copy when offline.
  if(req.mode === 'navigate' || req.destination === 'document'){
    // no-cache: always asks GitHub if there is a newer page, so a refresh never shows yesterday's version
    e.respondWith(fetch(req.url, {cache:'no-cache', credentials:'same-origin'}).then(res=>{
      if(res && res.ok){ const c = res.clone(); caches.open(CACHE).then(k=>k.put(req, c)); }
      return res;
    }).catch(()=> caches.match(req).then(h=> h || caches.match('./index.html'))));
    return;
  }
  e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res=>{
    if(res && res.ok && req.url.includes('/art/')){ const c = res.clone(); caches.open(CACHE).then(k=>k.put(req, c)); }
    return res;
  })));
});
// Alerts from the helper. It only sends an id: d-YYYY-MM-DD[-w][-m] = review, t-… = task with a time, a-YYYY-MM-DD = today's tasks (9am).
// Task words come from the small on-device list HQ keeps in cache 'hq-rem'.
self.addEventListener('push', e=>{
  let d = {}; try{ d = e.data ? e.data.json() : {}; }catch(x){}
  e.waitUntil((async()=>{
    let title = 'HQ', body = 'Open HQ to see it', url = './index.html?alert=1#journal';
    if(d.kind === 'test') body = 'Alerts are working';
    else if(d.id && /^[ta]-/.test(d.id)){
      url = './index.html?alert=1#today'; title = 'HQ task'; body = 'You have a task due';
      // newest words first (locked box on hq-live, opened with the key kept on this device), else the list saved here
      try{ const c = await caches.open('hq-rem'); let w = null;
        try{ const k = await (await c.match('./hq-key.json')).json(), b = s => Uint8Array.from(atob(s), x => x.charCodeAt(0)), ab = new AbortController(); setTimeout(() => ab.abort(), 4000);
          const u = b((await (await fetch(k.u, {signal: ab.signal, cache: 'no-store'})).json()).d), key = await crypto.subtle.importKey('raw', b(k.k), 'AES-GCM', false, ['decrypt']);
          w = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({name: 'AES-GCM', iv: u.subarray(0, 12)}, key, u.subarray(12))))[d.id];
        }catch(x){}
        if(!w){ const r = await c.match('./hq-rem.json'); w = r ? (await r.json())[d.id] : null; }
        if(w){ title = w.title; body = w.body; } }catch(x){}
    }
    else if(d.id){
      const parts = ['Daily']; if(/-w(-|$)/.test(d.id)) parts.push('weekly'); if(/-m$/.test(d.id)) parts.push('monthly');
      body = parts.join(' + ') + ' review is ready';
    }
    await self.registration.showNotification(title, {body, tag: d.id || 'hq', icon: 'icon-192.png', data:{url}});
  })());
});
self.addEventListener('notificationclick', e=>{
  e.notification.close();
  e.waitUntil(clients.matchAll({type:'window', includeUncontrolled:true}).then(ws=>{
    const url = (e.notification.data&&e.notification.data.url)||'./index.html?alert=1#journal';
    // Jot, TRADER and the rest share this web address: only an HQ window counts
    for(const c of ws){ if(c.url.startsWith(self.registration.scope) && 'focus' in c){ c.postMessage({go: '#'+url.split('#')[1]}); return c.focus(); } }
    return clients.openWindow(url);
  }));
});
