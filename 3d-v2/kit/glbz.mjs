// Smaller .glb for the first download: numbers of one kind are put side by side, then gzip. files.js puts them back, so the model is the same to the last bit
// except for floats, which keep 15 bits of their fraction (0.03 mm on a one metre animal).
import {gzipSync} from 'zlib';const Z={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},C={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT4:16};
export function glbz(b){if(b.toString('latin1',0,4)!='glTF')return b;const jn=b.readUInt32LE(12),J=JSON.parse(b.subarray(20,20+jn)),o=20+jn+8,L=[[o,1,0]];const d=Buffer.from(b),V=J.bufferViews.map((v,i)=>({i,o:o+(v.byteOffset||0),n:v.byteLength})).sort((a,b)=>a.o-b.o);let p=o;
  for(const v of V){if(v.o<p)continue;if(v.o>p)L.push([v.o-p,1,0]);const a=J.accessors.find(a=>a.bufferView==v.i);if(!a||J.bufferViews[v.i].byteStride){L.push([v.n,1,0]);p=v.o+v.n;continue}const z=Z[a.componentType]*C[a.type];
    if(a.componentType==5126&&a.type!='MAT4'&&a.type!='SCALAR')for(let q=v.o;q+4<=v.o+v.n;q+=4){const f=d.readFloatLE(q);const m=Math.abs(f)<1e-6?0:f,e=new DataView(new ArrayBuffer(4));e.setFloat32(0,m,true);let u=e.getUint32(0,true);u=(u+128)>>>0&0xffffff00;d.writeUInt32LE(u>>>0,q)}
    L.push([v.n,z,1]);p=v.o+v.n}
  if(p<b.length)L.push([b.length-p,1,0]);const s=Buffer.alloc(b.length);let q=0;for(const[k,z,m]of L){if(z<2)d.copy(s,q,q,q+k);else{const c=k/z|0;let i=q;for(let j=0;j<z;j++){let v=0;for(let e=0;e<c;e++){const x=d[q+j+e*z];s[i++]=m?x-v&255:x;v=x}}for(let e=c*z;e<k;e++)s[q+e]=d[q+e]}q+=k}
  const h=Buffer.from(JSON.stringify(L)),n=Buffer.alloc(4);n.writeUInt32LE(h.length);const g=gzipSync(Buffer.concat([n,h,s]),{level:9});g[9]=0x5a;return g}
