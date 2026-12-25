// Jeu disponible sans connexion : on prend le réseau s'il répond vite, sinon la copie gardée
const C='fleches-1',F=['./','index.html','manifest.webmanifest','icone-192.png','icone-512.png','icone-180.png','icone-masque-512.png'];
self.addEventListener('install',e=>{self.skipWaiting();e.waitUntil(caches.open(C).then(c=>c.addAll(F)))});
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C&&x.indexOf('fleches-')===0).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  const copie=()=>caches.match(r,{ignoreSearch:true}).then(x=>x||(r.mode==='navigate'?caches.match('index.html'):undefined));
  const reseau=fetch(r).then(x=>{if(x.ok){const y=x.clone();e.waitUntil(caches.open(C).then(c=>c.put(r,y)))}return x});
  e.respondWith(Promise.race([reseau,new Promise((_,n)=>setTimeout(n,3000))]).catch(()=>copie().then(x=>x||reseau)))});
