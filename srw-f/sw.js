// 離線快取：頁面和資料先試網絡（拿到最新版），失敗才用快取；字體先用快取。
const CACHE='srwf-v1';
const CORE=['./','index.html','manifest.webmanifest','icon-192.png','icon-180.png',
 'zenpen/','zenpen/index.html','zenpen/data.json',
 'kanketsu/','kanketsu/index.html','kanketsu/data.json',
 'novel/','novel/index.html','novel/story.json'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);
  if(/fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)){
    e.respondWith(caches.open(CACHE).then(async c=>{const hit=await c.match(r);if(hit)return hit;try{const res=await fetch(r);c.put(r,res.clone());return res}catch(err){return new Response('',{status:504})}}));return;
  }
  if(u.origin!==location.origin)return;
  e.respondWith((async()=>{
    const c=await caches.open(CACHE);
    try{const res=await fetch(r,{cache:'no-cache'});if(res.ok)c.put(r,res.clone());return res}
    catch(err){const hit=await c.match(r,{ignoreSearch:true});if(hit)return hit;if(r.mode==='navigate'){const h=await c.match(new URL('index.html',u).href)||await c.match('./');if(h)return h}return new Response('離線中，這個檔案尚未快取。',{status:503,headers:{'Content-Type':'text/plain; charset=utf-8'}})}
  })());
});
