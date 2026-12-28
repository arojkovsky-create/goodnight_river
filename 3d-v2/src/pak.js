// Loads a packed set (see kit/pack.py) into plain BufferGeometries.
import * as T from 'three/webgpu';
export async function loadPak(url){const r=await fetch(url);let buf=new Uint8Array(await r.arrayBuffer());if(buf[0]==0x1f&&buf[1]==0x8b)buf=new Uint8Array(await new Response(new Blob([buf]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const n=new DataView(buf.buffer).getUint32(0,true),H=JSON.parse(new TextDecoder().decode(buf.subarray(4,4+n))),b=buf.subarray(4+n),out={};
  const u8=(o,c,k)=>{const a=new Uint8Array(c*k);for(let q=0;q<k;q++){let v=0,s=o+q*c;for(let i=0;i<c;i++){v=v+b[s+i]&255;a[i*k+q]=v}}return a};
  const u16=(o,c,k,f)=>{const a=new Float32Array(c*k);for(let q=0;q<k;q++){let v=0,s=o+q*c*2;for(let i=0;i<c;i++){v=v+b[s+i]+b[s+c+i]*256&65535;a[i*k+q]=f(v/65535,q)}}return a};
  for(const m of H){const g=new T.BufferGeometry,A=m.a,c=m.n,set=(k,x,s,nn)=>g.setAttribute(k,new T.BufferAttribute(x,s,nn));
    set('position',u16(A.p,c,3,(v,q)=>m.lo[q]+v*(m.hi[q]-m.lo[q])),3);const N=u8(A.n,c,3),nf=new Float32Array(c*3);for(let i=0;i<c*3;i++)nf[i]=N[i]/127.5-1;set('normal',nf,3);
    const C=u8(A.c,c,3),cf=new Float32Array(c*3);for(let i=0;i<c*3;i++)cf[i]=(C[i]/255)**2;set('color',cf,3);
    set('uv',A.u!=null?u16(A.u,c,2,(v,q)=>m.uv[0][q]+v*(m.uv[1][q]-m.uv[0][q])):new Float32Array(c*2),2);
    if(A.A!=null){set('_bakea',u8(A.A,c,4),4,true);const q=u8(A.B,c,3),w=new Uint8Array(c*4);for(let i=0;i<c;i++){w[i*4]=q[i*3];w[i*4+1]=q[i*3+1];w[i*4+2]=q[i*3+2]}if(A.W!=null){const q=u8(A.W,c,1);for(let i=0;i<c;i++)w[i*4+3]=q[i]}set('_bakeb',w,4,true)}
    g.userData.fur=A.f!=null?u8(A.f,c,1):null;if(A.x!=null)set('_extra',u16(A.x,c,4,v=>v*4),4);
    const I=new Uint32Array(m.i);let p=0;for(let i=0;i<m.i;i++){const o=A.i,z=(b[o+i]|b[o+m.i+i]<<8|b[o+2*m.i+i]<<16|b[o+3*m.i+i]<<24)>>>0;p+=z>>>1^-(z&1);I[i]=p}g.setIndex(new T.BufferAttribute(I,1));
    const o=new T.Mesh(g);o.name=m.name;out[m.name]=o}return out}
