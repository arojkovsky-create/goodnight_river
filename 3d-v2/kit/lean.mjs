// Smaller sets (.bin of pack.py) for the first download: numbers are rounded to the precision that an eye can see, the format stays the same.
// Rounded numbers repeat more often, so gzip makes them much shorter.
import {gzipSync,gunzipSync} from 'zlib';
export const TOL={pos:.0003,bitsN:6,bitsBake:6,bitsC:6};
export function lean(z,o=TOL){if(z[0]!=0x1f)return z;const raw=Buffer.from(gunzipSync(z)),n=raw.readUInt32LE(0);let H;try{H=JSON.parse(raw.toString('utf8',4,4+n))}catch{return z}if(!Array.isArray(H)||!H[0]?.a||H[0].a.p==null)return z;const b=raw.subarray(4+n);
  const u8=(at,c,k,bits)=>{const s=255/((1<<bits)-1);for(let q=0;q<k;q++){let v=0,w=0;for(let i=at+q*c,e=i+c;i<e;i++){v=v+b[i]&255;const r=Math.round(Math.round(v/s)*s);b[i]=r-w&255;w=r}}};
  const u16=(at,c,k,sh)=>{for(let q=0;q<k;q++){const s=sh(q),t=at+q*c*2;let v=0,w=0;for(let i=0;i<c;i++){v=v+b[t+i]+b[t+c+i]*256&65535;const r=Math.min(65535-65535%s,Math.round(v/s)*s),d=r-w&65535;b[t+i]=d&255;b[t+c+i]=d>>8;w=r}}};
  const step=x=>{let s=1;while(s*2<=x&&s<64)s*=2;return s};
  for(const m of H){const A=m.a,c=m.n,big=Math.max(...m.hi.map((h,q)=>h-m.lo[q]));const tol=Math.min(o.pos,big/1500);u16(A.p,c,3,q=>step(tol/Math.max(1e-9,(m.hi[q]-m.lo[q])/65535)));u8(A.n,c,3,o.bitsN);u8(A.c,c,3,o.bitsC);
    if(A.u!=null)u16(A.u,c,2,q=>step(.0006/Math.max(1e-9,(m.uv[1][q]-m.uv[0][q])/65535)));if(A.A!=null){u8(A.A,c,4,o.bitsBake);u8(A.B,c,3,o.bitsBake)}if(A.W!=null)u8(A.W,c,1,o.bitsBake);if(A.f!=null)u8(A.f,c,1,4)}
  return gzipSync(raw,{level:9})}
if(process.argv[1]?.endsWith('lean.mjs')){const fs=await import('fs');let a=0,b=0;for(const f of process.argv.slice(2)){const x=fs.readFileSync(f),y=lean(x);a+=x.length;b+=y.length;console.log(f,x.length>>10,'->',y.length>>10)}console.log(a>>10,'->',b>>10)}
