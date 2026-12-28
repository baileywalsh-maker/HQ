import re,os
p='/home/claude/hq/sw.js';s=open(p).read()
fs=sorted(f for f in os.listdir('/home/claude/hq/art/x'))
core=[x for x in re.findall(r"'(\./[^']+)'",re.search(r"const ASSETS = \[(.*?)\];",s,re.S).group(1)) if '/art/v/' not in x and '/art/w/' not in x and '/art/x/' not in x] if 'const ASSETS' in s else re.findall(r"'(\./[^']+)'",re.search(r"const CORE = \[(.*?)\];",s,re.S).group(1))
top=lambda l:"["+", ".join(f"'{x}'" for x in l)+"]"
new=f"const CORE = {top(core)};\nconst ART = {top(['./art/x/'+f for f in fs])};\n"
s=re.sub(r"const ASSETS = \[.*?\];\n",lambda m:new,s,flags=re.S) if 'const ASSETS' in s else re.sub(r"const CORE = .*?\];\nconst ART = .*?\];\n",lambda m:new,s,flags=re.S)
a=s.index("self.addEventListener('install'");b=s.index("self.addEventListener('activate'")
s=s[:a].replace('// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.\n','')+"""// The app itself must be saved for the update to go in. Pictures are saved one by one after it, so one slow picture can never block an update.
self.addEventListener('install', e=>{
  const fresh = u => new Request(u, {cache:'reload'});
  e.waitUntil(caches.open(CACHE).then(async c=>{
    await c.addAll(CORE.map(fresh));
    const q = ART.slice(), one = async()=>{ while(q.length){ const u = q.shift(); try{ await c.add(fresh(u)); }catch(x){} } };
    await Promise.all([one(), one(), one(), one()]);
  }).then(()=>self.skipWaiting()));
});
"""+s[b:]
s=s.replace("e.respondWith(caches.match(req).then(hit => hit || fetch(req)));","""e.respondWith(caches.match(req).then(hit => hit || fetch(req).then(res=>{
    if(res && res.ok && req.url.includes('/art/')){ const c = res.clone(); caches.open(CACHE).then(k=>k.put(req, c)); }
    return res;
  })));""")
open(p,'w').write(s)
