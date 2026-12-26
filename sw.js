// Travesía Grazalema v12. La app se abre siempre desde la copia guardada; una versión nueva espera a que pulses "Actualizar".
const C='grazalema-app-v12';
const FICHEROS=['./','./index.html','./manifest.webmanifest','./icon-192.png','./icon-512.png','./Travesia_Ronda_Benaojan.gpx'];
self.addEventListener('install',e=>{e.waitUntil((async()=>{
  const c=await caches.open(C);
  await Promise.all(FICHEROS.map(async f=>{const r=await fetch(f,{cache:'reload'});if(!r.ok)throw new Error(f+' '+r.status);await c.put(f,r)}));
  // Las versiones v1 a v9 no sabían esperar y la v10 tenía un fallo en el botón Actualizar: se sustituyen al momento.
  if((await caches.keys()).some(k=>k.startsWith('grazalema-shell-')||k==='grazalema-app-v10'))await self.skipWaiting();
})())});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{
  for(const k of await caches.keys())if(k.startsWith('grazalema-')&&k!==C)await caches.delete(k);
  await self.clients.claim();
})())});
self.addEventListener('message',e=>{if(e.data==='actualizar')self.skipWaiting()});
self.addEventListener('fetch',e=>{
  const r=e.request,u=new URL(r.url);
  if(r.method!=='GET'||u.origin!==location.origin)return;
  e.respondWith((async()=>{
    const c=await caches.open(C);
    const m=r.mode==='navigate'?await c.match('./index.html'):await c.match(r,{ignoreSearch:true});
    return m||fetch(r);
  })());
});
