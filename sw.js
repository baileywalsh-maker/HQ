const CACHE = 'hq-v37';
const ASSETS = ['./index.html', './manifest.json', './icon-192.png', './icon-512.png', './icon-180.png', './favicon-32.png', './favicon-64.png', './art/nunito.woff2', './art/v/goals_day.webp', './art/v/goals_gold.webp', './art/v/goals_lamps.webp', './art/v/goals_night.webp', './art/v/habits_day.webp', './art/v/habits_day_cape.webp', './art/v/habits_day_man.webp', './art/v/habits_gold_cape.webp', './art/v/habits_gold_man.webp', './art/v/habits_night_cape.webp', './art/v/habits_night_man.webp', './art/v/habits_gold.webp', './art/v/habits_lamps.webp', './art/v/habits_night.webp', './art/v/hq_day.webp', './art/v/hq_gold.webp', './art/v/hq_lamps.webp', './art/v/hq_night.webp', './art/v/journal_day.webp', './art/v/journal_gold.webp', './art/v/journal_lamps.webp', './art/v/journal_night.webp', './art/v/library_day.webp', './art/v/library_gold.webp', './art/v/library_lamps.webp', './art/v/library_night.webp', './art/v/settings_day.webp', './art/v/settings_gold.webp', './art/v/settings_lamps.webp', './art/v/settings_night.webp', './art/v/tall_day.webp', './art/v/tall_day_banners.webp', './art/v/tall_day_blossom.webp', './art/v/tall_day_boat.webp', './art/v/tall_day_fire.webp', './art/v/tall_gold.webp', './art/v/tall_gold_banners.webp', './art/v/tall_gold_blossom.webp', './art/v/tall_gold_boat.webp', './art/v/tall_gold_fire.webp', './art/v/tall_lamps.webp', './art/v/tall_lamps_banners.webp', './art/v/tall_lamps_blossom.webp', './art/v/tall_lamps_boat.webp', './art/v/tall_lamps_fire.webp', './art/v/tall_mask.png', './art/v/tall_night.webp', './art/v/tall_night_banners.webp', './art/v/tall_night_blossom.webp', './art/v/tall_night_boat.webp', './art/v/tall_night_fire.webp', './art/v/tall_over.webp', './art/v/tall_over_banners.webp', './art/v/tall_over_blossom.webp', './art/v/tall_over_boat.webp', './art/v/tall_over_fire.webp', './art/v/today_day.webp', './art/v/today_gold.webp', './art/v/today_lamps.webp', './art/v/today_night.webp', './art/v/wide_day.webp', './art/v/wide_day_banners.webp', './art/v/wide_day_blossom.webp', './art/v/wide_day_boat.webp', './art/v/wide_day_fire.webp', './art/v/wide_gold.webp', './art/v/wide_gold_banners.webp', './art/v/wide_gold_blossom.webp', './art/v/wide_gold_boat.webp', './art/v/wide_gold_fire.webp', './art/v/wide_lamps.webp', './art/v/wide_lamps_banners.webp', './art/v/wide_lamps_blossom.webp', './art/v/wide_lamps_boat.webp', './art/v/wide_lamps_fire.webp', './art/v/wide_mask.png', './art/v/wide_night.webp', './art/v/wide_night_banners.webp', './art/v/wide_night_blossom.webp', './art/v/wide_night_boat.webp', './art/v/wide_night_fire.webp', './art/v/wide_over.webp', './art/v/wide_over_banners.webp', './art/v/wide_over_blossom.webp', './art/v/wide_over_boat.webp', './art/v/wide_over_fire.webp'];
self.addEventListener('install', e=>{
  e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()));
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
  e.respondWith(caches.match(req).then(hit => hit || fetch(req)));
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
