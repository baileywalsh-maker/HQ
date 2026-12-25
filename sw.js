const CACHE = 'hq-v38';
const CORE = ['./index.html', './manifest.json', './icon-192.png', './icon-512.png', './icon-180.png', './favicon-32.png', './favicon-64.png', './art/nunito.woff2'];
const ART = ['./art/w/goals_day.webp', './art/w/goals_gold.webp', './art/w/goals_lamps.webp', './art/w/goals_night.webp', './art/w/goals_snow.webp', './art/w/habits_day.webp', './art/w/habits_day_cape.webp', './art/w/habits_day_man.webp', './art/w/habits_gold.webp', './art/w/habits_gold_cape.webp', './art/w/habits_gold_man.webp', './art/w/habits_lamps.webp', './art/w/habits_night.webp', './art/w/habits_night_cape.webp', './art/w/habits_night_man.webp', './art/w/habits_snow.webp', './art/w/hq_day.webp', './art/w/hq_gold.webp', './art/w/hq_lamps.webp', './art/w/hq_night.webp', './art/w/journal_day.webp', './art/w/journal_gold.webp', './art/w/journal_lamps.webp', './art/w/journal_night.webp', './art/w/library_day.webp', './art/w/library_gold.webp', './art/w/library_lamps.webp', './art/w/library_night.webp', './art/w/library_snow.webp', './art/w/settings_day.webp', './art/w/settings_gold.webp', './art/w/settings_lamps.webp', './art/w/settings_night.webp', './art/w/settings_snow.webp', './art/w/sp_crane.webp', './art/w/sp_koi.webp', './art/w/sp_lan.webp', './art/w/tall_day.webp', './art/w/tall_day_banners.webp', './art/w/tall_day_blossom.webp', './art/w/tall_day_boat.webp', './art/w/tall_day_bridge.webp', './art/w/tall_day_cape.webp', './art/w/tall_day_fire.webp', './art/w/tall_day_streamers.webp', './art/w/tall_gold.webp', './art/w/tall_gold_banners.webp', './art/w/tall_gold_blossom.webp', './art/w/tall_gold_boat.webp', './art/w/tall_gold_bridge.webp', './art/w/tall_gold_cape.webp', './art/w/tall_gold_fire.webp', './art/w/tall_gold_streamers.webp', './art/w/tall_lamps.webp', './art/w/tall_lamps_banners.webp', './art/w/tall_lamps_blossom.webp', './art/w/tall_lamps_boat.webp', './art/w/tall_lamps_bridge.webp', './art/w/tall_lamps_cape.webp', './art/w/tall_lamps_fire.webp', './art/w/tall_lamps_streamers.webp', './art/w/tall_mask.png', './art/w/tall_night.webp', './art/w/tall_night_banners.webp', './art/w/tall_night_blossom.webp', './art/w/tall_night_boat.webp', './art/w/tall_night_bridge.webp', './art/w/tall_night_cape.webp', './art/w/tall_night_fire.webp', './art/w/tall_night_streamers.webp', './art/w/tall_over.webp', './art/w/tall_over_banners.webp', './art/w/tall_over_blossom.webp', './art/w/tall_over_boat.webp', './art/w/tall_over_bridge.webp', './art/w/tall_over_cape.webp', './art/w/tall_over_fire.webp', './art/w/tall_over_streamers.webp', './art/w/tall_snow.webp', './art/w/today_day.webp', './art/w/today_gold.webp', './art/w/today_lamps.webp', './art/w/today_night.webp', './art/w/today_snow.webp', './art/w/un_aurora.webp', './art/w/un_banners.webp', './art/w/un_blossom.webp', './art/w/un_boat.webp', './art/w/un_bridge.webp', './art/w/un_cape.webp', './art/w/un_cranes.webp', './art/w/un_fire.webp', './art/w/un_fireworks.webp', './art/w/un_floats.webp', './art/w/un_koi.webp', './art/w/un_lanterns.webp', './art/w/un_meteors.webp', './art/w/un_stars.webp', './art/w/un_streamers.webp', './art/w/wide_day.webp', './art/w/wide_day_banners.webp', './art/w/wide_day_blossom.webp', './art/w/wide_day_boat.webp', './art/w/wide_day_bridge.webp', './art/w/wide_day_cape.webp', './art/w/wide_day_fire.webp', './art/w/wide_day_streamers.webp', './art/w/wide_gold.webp', './art/w/wide_gold_banners.webp', './art/w/wide_gold_blossom.webp', './art/w/wide_gold_boat.webp', './art/w/wide_gold_bridge.webp', './art/w/wide_gold_cape.webp', './art/w/wide_gold_fire.webp', './art/w/wide_gold_streamers.webp', './art/w/wide_lamps.webp', './art/w/wide_lamps_banners.webp', './art/w/wide_lamps_blossom.webp', './art/w/wide_lamps_boat.webp', './art/w/wide_lamps_bridge.webp', './art/w/wide_lamps_cape.webp', './art/w/wide_lamps_fire.webp', './art/w/wide_lamps_streamers.webp', './art/w/wide_mask.png', './art/w/wide_night.webp', './art/w/wide_night_banners.webp', './art/w/wide_night_blossom.webp', './art/w/wide_night_boat.webp', './art/w/wide_night_bridge.webp', './art/w/wide_night_cape.webp', './art/w/wide_night_fire.webp', './art/w/wide_night_streamers.webp', './art/w/wide_over.webp', './art/w/wide_over_banners.webp', './art/w/wide_over_blossom.webp', './art/w/wide_over_boat.webp', './art/w/wide_over_bridge.webp', './art/w/wide_over_cape.webp', './art/w/wide_over_fire.webp', './art/w/wide_over_streamers.webp', './art/w/wide_snow.webp'];
// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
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
    .then(keys=>Promise.all(keys.filter(k=>k!==CACHE&&k!=='hq-rem').map(k=>caches.delete(k))))
    .then(()=>self.clients.claim()));
});
self.addEventListener('fetch', e=>{
  const req = e.request;
  if(req.method !== 'GET' || !req.url.startsWith(self.location.origin)) return;
  // The page: network first so a new version shows on next open; saved copy when offline.
  if(req.mode === 'navigate' || req.destination === 'document'){
    e.respondWith(fetch(req).then(res=>{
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
    let title = 'HQ', body = 'Open HQ to see it', url = './index.html#journal';
    if(d.kind === 'test') body = 'Alerts are working';
    else if(d.id && /^[ta]-/.test(d.id)){
      url = './index.html#today'; title = 'HQ task'; body = 'You have a task due';
      try{ const c = await caches.open('hq-rem'); const r = await c.match('./hq-rem.json'); const w = r ? (await r.json())[d.id] : null;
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
    for(const c of ws){ if('focus' in c) return c.focus(); }
    return clients.openWindow((e.notification.data&&e.notification.data.url)||'./index.html#journal');
  }));
});
