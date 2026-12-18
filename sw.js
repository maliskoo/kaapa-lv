// kaapa offline support: pages and data work offline; prices refresh whenever online.
const V='kaapa-v2',CORE=['./','index.html','favicon.svg','icon.svg','manifest.webmanifest'];
self.addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(CORE)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>/^kaapa-v\d+$/.test(x)&&x!==V).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const u=new URL(e.request.url);if(e.request.method!=='GET'||u.origin!==location.origin)return;
 if(/\/data\/(list|delta|products|history)\.json$/.test(u.pathname))return; // large: the page keeps its own copy of the list, so the worker does not copy them again
 // network first, so prices are always fresh when online; cache as fallback
 e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(V).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request)))});
