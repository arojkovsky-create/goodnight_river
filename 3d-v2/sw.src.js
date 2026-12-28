/* Спокойной ночи, река (3D): keeps the game on the device, so it opens at once and plays without the internet. Made by site.mjs, do not edit sw.js by hand. */
const F=/*FILES*/{},VER='/*VERSION*/',SHELL='gnr3-shell',DATA='gnr3-data',OLD=['gnr-shell','gnr-art'],BASE=new URL(self.registration.scope).pathname;
const key=p=>BASE+p+'?h='+F[p],full=p=>new URL(key(p),location.origin).href;
// on the server the files of a version have the version in their name; here a file that did not change is kept from one version to the next
const web=p=>BASE+p.replace(/^data\//,'data-'+VER+'/').replace(/^game\.js$/,'game-'+VER+'.js'),name=p=>p.replace(/^data-[0-9a-f]+\//,'data/').replace(/^game-[0-9a-f]+\.js$/,'game.js'),mine=p=>!/^(data|game)-/.test(p)||p.startsWith('data-'+VER+'/')||p=='game-'+VER+'.js';
self.addEventListener('install',e=>{e.waitUntil(fetch(BASE,{cache:'reload'}).then(r=>r.ok?caches.open(SHELL).then(c=>c.put(BASE,r)):0).catch(()=>{}).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil((async()=>{const c=await caches.open(DATA),ok=new Set(Object.keys(F).map(full));for(const r of await c.keys())if(!ok.has(r.url))await c.delete(r);await self.clients.claim()})())});
// the page: from the network, but after three seconds of waiting the saved copy
async function nav(req){const c=await caches.open(SHELL),old=await c.match(BASE);
  const net=fetch(req).then(r=>{if(r.ok&&r.status===200)c.put(BASE,r.clone());return r});if(!old)return net;
  return Promise.race([net.catch(()=>old),new Promise(res=>setTimeout(()=>res(old),3000))])}
async function file(p){const c=await caches.open(DATA),k=key(p);let r=await c.match(k);if(r)return r;r=await fetch(web(p),{cache:'no-cache'});if(r.ok&&r.status===200)c.put(k,r.clone()).catch(()=>{});return r}
// the painted game that is still open while this worker takes over finishes its evening from its own cache
async function painted(q){for(const n of OLD)if(await caches.has(n)){const r=await (await caches.open(n)).match(q,{ignoreSearch:true});if(r)return r}return fetch(q)}
self.addEventListener('fetch',e=>{const q=e.request;if(q.method!=='GET')return;const u=new URL(q.url);if(u.origin!==location.origin||!u.pathname.startsWith(BASE))return;const at=decodeURIComponent(u.pathname.slice(BASE.length)),p=mine(at)?name(at):at;
  if(p===''||p==='index.html')e.respondWith(nav(q));else if(F[p])e.respondWith(file(p).catch(()=>Response.error()));else if(p.startsWith('art/'))e.respondWith(painted(q).catch(()=>Response.error()))});
// one file after another, so that the game itself never waits for this
let filling=null;
async function fill(){for(const n of OLD)await caches.delete(n);const c=await caches.open(DATA),have=new Set((await c.keys()).map(r=>r.url));for(const p of Object.keys(F))if(!have.has(full(p)))try{const r=await fetch(web(p),{cache:'no-cache'});if(r.ok&&r.status===200)await c.put(key(p),r)}catch(e){}}
self.addEventListener('message',e=>{if(e.data==='fill3d'){filling||=fill().finally(()=>{filling=null});e.waitUntil(filling)}});
