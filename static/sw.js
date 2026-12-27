const CACHE='krikbuzz-final-2', SHELL=["/", "/styles.css", "/app.js", "/v4-ui.js", "/v41-ui.js", "/startup.js", "/final-update.js", "/icon.svg", "/icon-192.png", "/icon-512.png", "/manifest.webmanifest", "/flags/AUS.png", "/flags/ENG.png", "/flags/IND.png", "/flags/NZ.png", "/flags/SA.png", "/flags/PAK.png", "/flags/SL.png", "/flags/AFG.png", "/flags/BAN.png", "/flags/WI.png", "/flags/credits.json"];
self.addEventListener('install',event=>event.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting())));
self.addEventListener('activate',event=>event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',event=>{
 const req=event.request,url=new URL(req.url);if(req.method!=='GET'||url.origin!==location.origin||url.pathname.startsWith('/api/')||url.pathname.startsWith('/docs')||url.pathname.startsWith('/openapi'))return;
 event.respondWith(fetch(req).then(res=>{if(res.ok&&SHELL.includes(url.pathname)){const copy=res.clone();caches.open(CACHE).then(c=>c.put(req,copy));}return res;}).catch(()=>caches.match(req).then(res=>res||(req.mode==='navigate'?caches.match('/'):Response.error()))));
});
self.addEventListener('push',event=>{let data={title:'Krikbuzz Live',body:'A wicket has fallen!'};try{data={...data,...event.data.json()}}catch{}event.waitUntil(self.registration.showNotification(data.title,{body:data.body,icon:'/icon.svg',tag:'krikbuzz-wicket',data:{url:'/'}}))});
self.addEventListener('notificationclick',event=>{event.notification.close();event.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(cs=>cs.length?cs[0].focus():self.clients.openWindow('/')))});
