const CACHE = 'hq-v10';
const ASSETS = ['./index.html', './manifest.json', './icon-192.png', './icon-512.png', './icon-180.png', './favicon-32.png', './favicon-64.png'];
self.addEventListener('install', e=>{
  e.waitUntil(caches.open(CACHE).then(c=>c.addAll(ASSETS)).then(()=>self.skipWaiting()));
});
self.addEventListener('activate', e=>{
  e.waitUntil(caches.keys()
    .then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k))))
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
// Review alerts from the helper. It only sends an id like d-2026-11-30-w (w = weekly too, m = monthly too).
self.addEventListener('push', e=>{
  let d = {}; try{ d = e.data ? e.data.json() : {}; }catch(x){}
  let body = 'Open HQ to see it';
  if(d.kind === 'test') body = 'Alerts are working';
  else if(d.id){
    const parts = ['Daily']; if(/-w(-|$)/.test(d.id)) parts.push('weekly'); if(/-m$/.test(d.id)) parts.push('monthly');
    body = parts.join(' + ') + ' review is ready';
  }
  e.waitUntil(self.registration.showNotification('HQ', {body, tag: d.id || 'hq', icon: 'icon-192.png'}));
});
self.addEventListener('notificationclick', e=>{
  e.notification.close();
  e.waitUntil(clients.matchAll({type:'window', includeUncontrolled:true}).then(ws=>{
    for(const c of ws){ if('focus' in c) return c.focus(); }
    return clients.openWindow('./index.html#journal');
  }));
});
