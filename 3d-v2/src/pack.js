// Small footprints: twelve homes stay on the graphics card at once, so big still meshes are stored in short numbers.
import * as T from 'three/webgpu';import {has} from './files.js';
const BIG=1500;
const wide=(a,f)=>{const n=a.count,k=a.itemSize,A=a.array,o=new f(n*4);return{n,k,A,o}};
const range=A=>{let lo=1/0,hi=-1/0;for(let i=0;i<A.length;i++){const v=A[i];if(v<lo)lo=v;if(v>hi)hi=v}return[lo,hi]};
export function packGeometry(g){if(g.userData.packed)return;g.userData.packed=true;const P=g.attributes.position;if(!P||P.count<BIG)return;
  // four bone numbers as four bytes: lone byte buffers would be widened to four words, a woven one is not
  const J=g.attributes.skinIndex;if(J&&!J.isInterleavedBufferAttribute&&range(J.array)[1]<256){const o=new Uint8Array(J.array),B=J.isInstancedBufferAttribute?new T.InstancedInterleavedBuffer(o,4):new T.InterleavedBuffer(o,4);g.setAttribute('skinIndex',new T.InterleavedBufferAttribute(B,4,0,false))}
  for(const k in g.attributes){const a=g.attributes[k];if(a.isInterleavedBufferAttribute||a.isInstancedBufferAttribute||a.isStorageBufferAttribute||a.usage!=T.StaticDrawUsage||!(a.array instanceof Float32Array)||k=='position'||k=='skinWeight'||g.morphAttributes[k])continue;
    if(k=='normal'&&a.itemSize==3){const{n,A,o}=wide(a,Int8Array);for(let i=0;i<n;i++)for(let j=0;j<3;j++)o[i*4+j]=Math.max(-127,Math.min(127,Math.round(A[i*3+j]*127)));g.setAttribute(k,new T.BufferAttribute(o,4,true));continue}
    if(k=='uv'||a.itemSize>2){const[lo,hi]=range(a.array);if(!(lo>=0&&hi<=1))continue;const s=a.itemSize==2?2:4,A=a.array,n=a.count,z=a.itemSize,o=new Uint16Array(n*s);for(let i=0;i<n;i++)for(let j=0;j<z;j++)o[i*s+j]=Math.round(A[i*z+j]*65535);g.setAttribute(k,new T.BufferAttribute(o,s,true))}}
  const I=g.index;if(I&&I.array instanceof Uint32Array&&P.count<65535&&I.usage==T.StaticDrawUsage)g.setIndex(new T.BufferAttribute(new Uint16Array(I.array),1))}
export function packScene(s){s.traverse(m=>{if(m.isMesh&&!m.userData.alive)packGeometry(m.geometry)})}

// Only one place is on the screen at a time, so all places draw their shadows into the same few maps. Two lamps of one place never share a map.
const pool=[];const rootOf=o=>{while(o.parent)o=o.parent;return o};
for(const C of[T.ShadowNode,T.PointShadowNode]){const make=C.prototype.setupRenderTarget;C.prototype.setupRenderTarget=function(shadow,builder){const key=C.prototype.constructor.name+shadow.mapSize.width+'x'+shadow.mapSize.height,l=this.light,root=rootOf(l);
    let e=pool.find(e=>e.key==key&&(e.by.get(root)||l)==l);if(!e){const m=make.call(this,shadow,builder);m.shadowMap.dispose=()=>{};pool.push(e={key,m,by:new WeakMap})}e.by.set(root,l);return e.m}}
// The same picture (wood, soil, rock) is used by many homes: load it once
const seen=new Map,loadT=T.TextureLoader.prototype.loadAsync;T.TextureLoader.prototype.loadAsync=function(u,f){if(!seen.has(u)){const p=has(u)?fetch(u).then(r=>r.blob()).then(b=>{const o=URL.createObjectURL(b);return loadT.call(this,o,f).finally(()=>URL.revokeObjectURL(o))}):loadT.call(this,u,f);seen.set(u,p);p.catch(()=>seen.delete(u))}return seen.get(u)};
// The graphics card has its copy now: numbers that only it reads leave the memory. Roots and triangles of plain meshes stay for touches and floors.
export function slim(s){s.traverse(m=>{const g=m.isMesh&&!m.userData.alive&&m.geometry;if(!g||g.userData.slim||!g.attributes.position||g.attributes.position.count<BIG)return;g.userData.slim=true;const only=g.userData.many||g.userData.blades;const cut=a=>{if(a?.isInterleavedBufferAttribute){if(a.data.usage==T.StaticDrawUsage&&a.data.array.length)a.data.array=new a.data.array.constructor(0);return}if(a&&a.array?.length&&!a.isInterleavedBufferAttribute&&!a.isStorageBufferAttribute&&a.usage==T.StaticDrawUsage){const n=a.count;a.array=new a.array.constructor(0);a.count=n}};for(const k in g.attributes)if(only||k!='position')cut(g.attributes[k]);if(only)cut(g.index)})}
