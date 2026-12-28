// All files of the game come once, at the very start, with a count of bytes for the progress line. Later every fetch is answered from here.
const net=globalThis.fetch.bind(globalThis),H=new Map,ALL=new Set,path=u=>new URL(u?.url||u,location.href).pathname,wait=s=>new Promise(r=>setTimeout(r,s*1000));
export const has=u=>H.has(path(u));
globalThis.fetch=(u,o)=>{const e=(!o||!o.method||o.method=='GET')&&H.get(path(u));return e?e.then(b=>new Response(b)):ALL.has(path(u))?get(u,0,()=>{}).then(b=>new Response(b)):net(u,o)};
// glb files are stored regrouped and packed (see kit/glbz.mjs): put the bytes back in their places
async function open(b){const u=new Uint8Array(b);if(u[0]!=0x1f||u[1]!=0x8b||u[3]!=0||u[9]!=0x5a)return b;const r=new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()),d=new DataView(r.buffer),n=d.getUint32(0,true),L=JSON.parse(new TextDecoder().decode(r.subarray(4,4+n))),s=r.subarray(4+n),o=new Uint8Array(s.length);
  let q=0;for(const[k,z,m]of L){if(z<2)o.set(s.subarray(q,q+k),q);else{const c=k/z|0;for(let j=0,i=q;j<z;j++){let v=0;for(let p=q+j,e=0;e<c;e++,p+=z)o[p]=v=m?v+s[i++]&255:s[i++]}for(let e=c*z;e<k;e++)o[q+e]=s[q+e]}q+=k}return o.buffer}
async function get(u,size,add){for(let t=0;;t++){let got=0;try{const r=await net(u);if(!r.ok)throw Error(r.status+' '+u);let b;if(r.body){const R=r.body.getReader(),L=[];for(;;){const{done,value}=await R.read();if(done)break;L.push(value);got+=value.length;add(value.length)}b=await new Blob(L).arrayBuffer()}else{b=await r.arrayBuffer();add(got=b.byteLength)}return await open(b)}catch(e){add(-got);if(t>4)throw e;await wait(1+t*2)}}}
// list: {name: bytes}, in the order in which the game will ask for them. need(name) marks the files the menu waits for; tell() counts only those.
// Answers {first, all}: two promises
let N=[];
export function takeAll(base,list,need,tell){N=Object.keys(list);const F=new Set(N.filter(need));N=[...F,...N.filter(n=>!F.has(n))];const all=[...F].reduce((a,n)=>a+list[n],0);let got=0;const go={};for(const n of N)ALL.add(path(base+n)),H.set(path(base+n),new Promise((a,b)=>{go[n]=[a,b]}));
  const lane=async()=>{while(N.length){const n=N.shift(),add=F.has(n)?k=>{got+=k;tell?.(Math.min(1,got/all))}:()=>{};try{go[n][0](await get(base+n,list[n],add))}catch(e){go[n][1](e);if(!F.has(n))H.delete(path(base+n))}}};for(const p of H.values())p.catch(()=>{});const first=Promise.all([...F].map(n=>H.get(path(base+n)))),rest=Promise.all(Array.from({length:6},lane));return{first,all:rest}}
// these files are wanted now: they go to the front of the queue
export const prefer=(names=[])=>{N.sort((a,b)=>names.some(k=>b.startsWith(k))-names.some(k=>a.startsWith(k)))};
// models are on the graphics card now; only sounds are still needed as files
export const letGo=(keep=/\/audio\//)=>{for(const k of H.keys())if(!keep.test(k))H.delete(k)};
