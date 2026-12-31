// The children: smooth sculpted heads with expression morphs, strand hair, cloth, live eyes, finger bones.
// loadHero(base,'mat'|'eva') -> character for HeroRig (same interface as character.js + rig.js).
import * as T from 'three/webgpu';
import {attribute,color,float,vec2,vec3,vec4,mix,smoothstep,uniform,pow,saturate,dot,normalize,length,atan,sin,cos,abs,max,min,mx_noise_float,varying,normalWorld,normalLocal,cameraPosition,positionWorld,positionGeometry,modelWorldMatrix,transformNormalToView,bumpMap,mod,step,fract,sqrt,hash,fwidth} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {rim,rng} from './character.js';import {Rig} from './rig.js';import {poses} from './heropose.js';
// key light seen by skin and hair highlights; a scene points it at its main light
export const LIT={dir:uniform(new T.Vector3(.5,.6,.65).normalize()),col:uniform(new T.Color(1,.8,.6)),hair:uniform(.55),skin:uniform(.22)};
const Vd=()=>normalize(cameraPosition.sub(positionWorld));
const rimN=(k=1,p=2.6)=>{const f=pow(saturate(float(1).sub(saturate(dot(normalWorld,Vd())))),p),c=saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.7).add(.3)),w=saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.7).add(.3));return rim.cool.mul(rim.coolAmt).mul(f).mul(c).add(rim.warm.mul(rim.warmAmt).mul(f).mul(w)).mul(k)};
const vc=()=>attribute('color','vec4');
function skinMat(){const m=new T.MeshPhysicalNodeMaterial({roughness:.50,clearcoat:.12,clearcoatRoughness:.45});const c=vc(),u=attribute('uv','vec2'),fr=smoothstep(1.05,.35,length(u)),pn=mx_noise_float(positionGeometry.mul(150));
  const base=mix(c.rgb,c.rgb.mul(vec3(.66,.42,.30)),fr.mul(.62)).mul(pn.mul(.035).add(1));const ao=mix(vec3(.46,.20,.17),vec3(1),smoothstep(.2,1,c.a));m.colorNode=base.mul(ao);
  const nl=dot(normalWorld,normalize(LIT.dir)),wrap=saturate(nl.mul(.55).add(.45)),term=wrap.mul(float(1).sub(saturate(nl))).mul(1.7);// red glow where light turns to shadow
  m.emissiveNode=base.mul(ao).mul(LIT.col).mul(vec3(1,.30,.17).mul(term).add(vec3(.16,.10,.08))).mul(LIT.skin).add(rimN(.62).mul(mix(vec3(1),c.rgb,.5)));return m}
const star=p=>{const a=atan(p.x,p.y),k=float(6.28318/5),q=abs(mod(a.add(k.mul(.5)),k).sub(k.mul(.5))),r=length(p);return r.mul(cos(q)).add(r.mul(sin(q)).mul(1.38)).sub(.80)};// soft five-pointed star
function baseMat(){const m=new T.MeshStandardNodeMaterial({roughness:.8,side:T.DoubleSide}),b=vc().rgb,k=mix(float(.45),float(1),smoothstep(-.1,.6,dot(normalize(varying(normalWorld)),Vd())));m.colorNode=b.mul(k).mul(mx_noise_float(positionGeometry.mul(vec3(130,9,130))).mul(.28).add(1));m.emissiveNode=b.mul(LIT.col).mul(k).mul(LIT.hair).mul(.10);return m}
export const cloths=[];
function clothMat(o={}){const m=new T.MeshStandardNodeMaterial({roughness:.92});const c=vc(),p=positionGeometry,w=sin(p.x.mul(1500)).mul(sin(p.y.mul(1500))).mul(.05),n=mx_noise_float(p.mul(38)).mul(.07),f=mx_noise_float(p.mul(420)).mul(.10);let b=c.rgb.mul(w.add(n).add(f).add(1));
  if(o.motif){const u=attribute('uv','vec2'),d=o.motif=='star'?star(u):length(u).sub(.8),s=smoothstep(.07,-.05,d),th=sin(u.x.mul(26).add(u.y.mul(9))).mul(.10).add(1);b=mix(b.mul(mix(float(.80),float(1),smoothstep(.0,.30,d))),color(o.col).mul(th),s)}
  const ao=mix(b.mul(.55).add(.02),vec3(1),smoothstep(.15,1,c.a));m.colorNode=b.mul(ao);const fz=pow(float(1).sub(saturate(dot(normalWorld,Vd()))),2.2);
  m.emissiveNode=b.mul(LIT.col).mul(fz.mul(.30).add(.035)).add(rimN(.55));return m}
function knitMat(o){const m=new T.MeshStandardNodeMaterial({roughness:.95});const c=vc(),u=attribute('uv','vec2'),x=u.x,y=u.y;// x: rows along the cap, y: stitches around
  const col=fract(y),row=fract(x.add(abs(col.sub(.5)).mul(.9))),h=sin(col.mul(3.1416)).mul(sin(row.mul(3.1416)).mul(.45).add(.55));const st=mod(x.div(o.rows).floor(),float(o.cols.length));let b=color(o.cols[0]);o.cols.forEach((k,i)=>{if(i)b=mix(b,color(k),step(.5,float(1).sub(abs(st.sub(i)))))});b=mix(b,c.rgb,step(x,-.5));b=mix(b,c.rgb,smoothstep(.8,1.8,fwidth(x)));
  const f=mx_noise_float(positionGeometry.mul(260)).mul(.14).add(1);const on=step(-.5,x).mul(smoothstep(.55,.25,max(fwidth(x),fwidth(y))));m.colorNode=b.mul(mix(float(1),h.mul(.75).add(.42),on)).mul(f).mul(smoothstep(-.1,1,c.a));m.emissiveNode=b.mul(LIT.col).mul(pow(float(1).sub(saturate(dot(normalWorld,Vd()))),2.).mul(.35).add(.03)).add(rimN(.6));return m}
function eyeMat(look,[c1,c2,ring],glint){const m=new T.MeshPhysicalNodeMaterial({roughness:.16,clearcoat:1,clearcoatRoughness:.04});const d=normalize(attribute('position','vec3')),L=normalize(look),ang=float(1).sub(dot(d,L)).mul(2).max(0).sqrt(),rx=normalize(vec3(0,1,0).cross(L)),ry=L.cross(rx),x=dot(d,rx),y=dot(d,ry),th=atan(y,x);
  const ri=.66,rp=.30,fib=mx_noise_float(vec3(th.mul(8),ang.mul(5),1)).mul(.35).add(sin(th.mul(38)).mul(.10));let ir=mix(color(c1),color(c2),smoothstep(rp,ri,ang.add(fib.mul(.12)))).mul(fib.mul(.9).add(1));
  ir=ir.mul(mix(1.75,.60,smoothstep(float(-ri*.9),float(ri*.8),y)));ir=mix(ir,color(ring),smoothstep(ri*.80,ri*.985,ang));ir=mix(vec3(.006,.005,.008),ir,smoothstep(rp*.92,rp*1.08,ang));
  const scl=mix(vec3(.86,.83,.82),vec3(.62,.38,.34),smoothstep(.80,1.35,ang));let c=mix(ir,scl,smoothstep(ri*.97,ri*1.05,ang));c=c.mul(mix(.42,1,smoothstep(.62,.10,d.y))).mul(mix(.75,1,smoothstep(-.75,-.35,d.y)));m.colorNode=c;
  const g1=smoothstep(.155,.12,length(vec2(x.add(.19),y.sub(.25)))),g2=smoothstep(.075,.045,length(vec2(x.sub(.20),y.add(.22))));m.emissiveNode=vec3(1,.97,.93).mul(g1.mul(.95).add(g2.mul(.40))).mul(glint).mul(smoothstep(0,.4,d.z)).add(c.mul(.09));return m}
export async function gz(u){const b=new Uint8Array(await(await fetch(u)).arrayBuffer());return b[0]==0x1f&&b[1]==0x8b?new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()):b}
function strands(buf,pal,o={}){// centre lines -> softly rounded ribbons
  const D=new DataView(buf.buffer,buf.byteOffset),n=D.getUint32(4,true),K=D.getUint32(8,true);let a=12;const lo=[0,1,2].map(i=>D.getFloat32(a+i*4,true)),hi=[3,4,5].map(i=>D.getFloat32(a+i*4,true));a+=24;const W=new Float32Array(buf.slice(a,a+n*4).buffer);a+=n*4;const Q=new Uint16Array(buf.slice(a,a+n*K*6).buffer);a+=n*K*6;const N=new Int8Array(buf.slice(a,a+n*K*3).buffer);a+=n*K*3;const B=buf.slice(a,a+n*K*3);a+=n*K*3;const Tn=buf.slice(a,a+n*4);
  const keep=o.hair??1,list=[];{let a_=0;for(let i=0;i<n;i++){a_+=keep;if(a_>=1){a_-=1;list.push(i)}}}const wk=1/Math.sqrt(keep),n2=list.length,nv=n2*K*2,pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),col=new Uint8Array(nv*4),tan=new Int8Array(nv*4),si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4),ix=new Uint32Array(n2*(K-1)*6);const p=new T.Vector3,q=new T.Vector3,t=new T.Vector3,m=new T.Vector3,s=new T.Vector3,C=pal.map(g=>g.map(c=>new T.Color(c))),c=new T.Color;const at=(j,v)=>v.set(lo[0]+Q[j*3]/65535*(hi[0]-lo[0]),lo[1]+Q[j*3+1]/65535*(hi[1]-lo[1]),lo[2]+Q[j*3+2]/65535*(hi[2]-lo[2]));let k=0;
  // two strands of every five stand first in the list: far away on the map only they are drawn
  let r0=0,r1=Math.floor(n2/5)*2+Math.min(2,n2%5);const far=r1;
  for(let z=0;z<n2;z++){k=(z%5<2?r0++:r1++)*(K-1)*6;const i=list[z];const g=C[Math.round(Tn[i*4]/255*8)]||C[0],tint=Tn[i*4+1]/255,lay=Tn[i*4+2]/255,rn=Tn[i*4+3]/255;for(let j=0;j<K;j++){const b=i*K+j,u=j/(K-1);at(i*K+Math.max(0,j-1),p);at(i*K+Math.min(K-1,j+1),q);t.subVectors(q,p).normalize();at(b,p);m.set(N[b*3],N[b*3+1],N[b*3+2]).normalize();s.crossVectors(t,m).normalize();const w=W[i]*wk*.5*Math.min(1,.25+u*7)*Math.max(.04,1-Math.pow(u,2.6));
      c.copy(g[0]).lerp(g[1],Math.min(1,Math.max(0,tint*.75+(u-.35)*.45)));const sh=(.42+.58*Math.min(1,u*3.2+.15))*(.62+.55*lay)*(.90+.2*rn);
      for(let e=0;e<2;e++){const v=(z*K+j)*2+e,d=e?1:-1;pos.set([p.x+s.x*w*d,p.y+s.y*w*d,p.z+s.z*w*d],v*3);nor.set([m.x+s.x*d*.45,m.y+s.y*d*.45,m.z+s.z*d*.45],v*3);col.set([c.r,c.g,c.b].map(x=>Math.min(255,Math.sqrt(x*sh)*255)),v*4);col[v*4+3]=rn*255;tan.set([t.x*127,t.y*127,t.z*127,0],v*4);si[v*4]=B[b*3];si[v*4+1]=B[b*3+1];sw[v*4]=255-B[b*3+2];sw[v*4+1]=B[b*3+2]}
      if(j<K-1){const v=(z*K+j)*2;ix[k++]=v;ix[k++]=v+1;ix[k++]=v+2;ix[k++]=v+1;ix[k++]=v+3;ix[k++]=v+2}}}
  const G=new T.BufferGeometry;G.userData.far=far*(K-1)*6;for(const [nm,x,z,nn] of [['position',pos,3],['normal',nor,3],['hc',col,4,1],['ht',tan,4,1],['skinIndex',si,4],['skinWeight',sw,4,1]])G.setAttribute(nm,new T.BufferAttribute(x,z,!!nn));G.setIndex(new T.BufferAttribute(ix,1));
  const M=new T.MeshStandardNodeMaterial({roughness:.72,side:T.DoubleSide}),h=attribute('hc','vec4'),b=h.rgb.mul(h.rgb),tw=normalize(modelWorldMatrix.mul(vec4(attribute('ht','vec4').xyz,0)).xyz),V=Vd(),H=normalize(V.add(normalize(LIT.dir))),nw=normalize(varying(normalWorld));const sp=(sft,e)=>{const x=dot(normalize(tw.add(nw.mul(h.a.sub(.5).mul(.22).add(sft)))),H);return pow(sqrt(saturate(float(1).sub(x.mul(x)))),e)};
  const nl=saturate(dot(normalWorld,normalize(LIT.dir)).mul(.6).add(.4));const inn=mix(float(.40),float(1),smoothstep(-.25,.35,dot(nw,V)));M.colorNode=b.mul(inn);M.normalNode=normalize(varying(transformNormalToView(normalLocal)));M.emissiveNode=LIT.col.mul(nl).mul(vec3(1,.92,.85).mul(sp(-.10,110)).mul(.20).add(b.mul(sp(.12,26)).mul(1.15))).mul(LIT.hair).mul(inn).add(rimN(.8,2.4).mul(b.mul(1.5).add(.05)).mul(inn));return new T.Mesh(G,M)}
export async function loadHero(base,name,o={}){// o.hair: share of strands to keep (1 close up, .4 on the map)
  const [glb,meta,hb]=await Promise.all([gz(base+name+'.glb'),fetch(base+name+'.json').then(r=>r.json()),gz(base+name+'.hair.bin')]);const gl=await new GLTFLoader().parseAsync(glb.buffer.slice(glb.byteOffset,glb.byteOffset+glb.byteLength),''),root=new T.Group;root.add(gl.scene);root.name=name;
  const B={},parts={};gl.scene.traverse(x=>{if(x.isBone)B[x.name]=x;if(x.isMesh)parts[x.name]=x});const cl=meta.cloth||{};
  for(const n in parts){const m=parts[n];m.frustumCulled=false;m.castShadow=!/lash|teeth|tongue/.test(n);m.receiveShadow=true;
    m.material=n=='skin'||n=='hands'||n=='feet'?skinMat():n=='lash'?new T.MeshStandardNodeMaterial({roughness:.5}):n=='teeth'?new T.MeshPhysicalNodeMaterial({roughness:.25,clearcoat:.6}):n=='tongue'?new T.MeshPhysicalNodeMaterial({roughness:.35,clearcoat:.4}):n=='hairbase'?baseMat():n=='cap'?knitMat(cl.cap):clothMat(cl[n]||{});if(/lash|teeth|tongue/.test(n))m.material.colorNode=vc().rgb.mul(n=='teeth'?.85:1)}
  const pal=[meta.hair,meta.brow||meta.hair.map(c=>new T.Color(c).multiplyScalar(.62)),...(meta.pal||[])],hair=strands(hb,pal,o);const hs=new T.SkinnedMesh(hair.geometry,hair.material);hs.bind(parts.skin.skeleton,parts.skin.bindMatrix);hs.frustumCulled=false;hs.castShadow=hs.receiveShadow=true;hs.name='hair';parts.skin.parent.add(hs);
  gl.scene.updateMatrixWorld(true);const hp=B.head.getWorldPosition(new T.Vector3),eyes=[],glint=uniform(1);
  for(const s of[1,-1]){const look=uniform(new T.Vector3(0,0,1)),e=new T.Mesh(new T.SphereGeometry(meta.eye.r,48,32),eyeMat(look,meta.eye.col,glint));e.material.colorNode;e.position.set(meta.eye.c[0]*s,meta.eye.c[1],meta.eye.c[2]).sub(hp);e.receiveShadow=true;B.head.add(e);eyes.push({look,m:e,s})}
  const rest={};for(const k in B)rest[k]=B[k].position.clone();const mm=['skin','lash'].map(n=>parts[n]).filter(Boolean);
  const ch={name,gl,root,B,rest,parts,hair:hs,eyes,glint,meta,lid:0,lidLow:0,lidTilt:0,wink:[0,0],face:{smile:0,open:0,laugh:0,ooh:0,squint:0},look:new T.Vector3(0,0,1),
    applyFace(){const f=this.face,I={};for(const k in f)I[k]=f[k];const mx=1-.30*Math.min(1,f.squint*.6+f.laugh*.5);['L','R'].forEach((S,i)=>{const c=Math.min(1,Math.max(this.lid,this.wink[i]))*mx;I['blink'+S+'1']=c<.5?c*2:2-2*c;I['blink'+S+'2']=c<.5?0:2*c-1});for(const m of mm)for(const k in I){const j=m.morphTargetDictionary[k];if(j!=null)m.morphTargetInfluences[j]=I[k]}
      if(parts.tongue)parts.tongue.visible=Math.max(f.open,f.laugh,f.ooh)>.05;
      B.jaw.position.copy(rest.jaw);const op=Math.max(0,f.open)*.0235+Math.max(0,f.laugh)*.0185+Math.max(0,f.ooh)*.004;B.jaw.position.y-=op*.72*meta.hs;for(const e of eyes)e.look.value.copy(this.look).normalize()}};
  ch.applyFace();return ch}
// ---- rig: adds fingers, wrists, mouth, winks and everything that dangles
const AX=(a,s)=>new T.Vector3(a[0]*s,a[1],a[2]),_v=new T.Vector3,_g=new T.Vector3,_q=new T.Quaternion,_r=new T.Quaternion;
export const softHero={root:[5,.9],rootRot:[4.5,.9],hips:[5,.9],spine:[5,.85],chest:[5.4,.82],neck:[6,.8],head:[6.4,.72],hand:[7,.78],foot:[9,.95],elbow:[6,1],knee:[6,1],wrist:[9,.7],grip:[10,.85],smile:[8,.9],open:[13,.8],laugh:[10,.85],ooh:[11,.9],squint:[9,.9],lid:[13,1],brow:[10,.7],browL:[10,.7],browR:[10,.7],browLY:[10,.7],browRY:[10,.7],look:[15,1],wink:[14,1]};
export class HeroRig extends Rig{
  constructor(ch,base){super(ch,base,softHero);this.breath={rate:.27,amt:.8};const A=ch.meta.axes;this.ax=[1,-1].map(s=>({curl:AX([A.curl[0]*s,A.curl[1]*s,A.curl[2]*s],1).multiply(new T.Vector3(s,1,1)),spread:AX(A.spread,s),dir:AX(A.dir,s)}));this.ax[1].curl.set(A.curl[0],-A.curl[1],-A.curl[2]).multiplyScalar(1);this.ax[1].spread.set(-A.spread[0],A.spread[1],A.spread[2]);
    this.ch_=(ch.meta.chains||[]).map(n=>({b:[1,2,3,4,5].map(i=>ch.B[n+i]).filter(Boolean),n,x:[],v:[]}));for(const c of this.ch_){c.x=c.b.map(()=>[0,0]);c.v=c.b.map(()=>[0,0])}this.stretch=0}
  // walking: speed in the parent's units per second; feet do not slide at any speed or scale
  walk(speed=0,o){this.spd=speed;if(o)this.wo=o}
  update(dt){const h=Math.min(dt,.05),P=this.P;this.ww=this.ww||0;const on=(this.spd||0)>.01?1:0;this.ww+=(on-this.ww)*(1-Math.exp(-h*7));if(on)this.sv=this.spd;if(P&&this.ww>.003){const o=this.wo||{},st=P.hip*(o.stride??.62),k=this.ch.root.getWorldScale(_v).x||1;this.wu=((this.wu||0)+h*(this.sv/k)*.58/st)%1}super.update(dt)}
  apply(dt=0){const keep={},w=this.ww||0;if(w>.003&&this.P){const p=this.P.walk(this.wu,{torch:this.torch&&this.torch.g,...(this.wo||{})});for(const k in p)if(this.x[k]&&!/grip|wrist|elbow/.test(k)){keep[k]=this.x[k];this.x[k]=this.x[k].map((v,i)=>v+((p[k][i]??0)-v)*w)}}
    this.pose_(dt);for(const k in keep)this.x[k]=keep[k];if(this.torch)this.torch.update(dt,this.t)}
  pose_(dt=0){super.apply(dt);const ch=this.ch,B=ch.B,f=ch.face;
    for(const k in f)f[k]=this.g(k)[0];ch.wink[0]=this.g('winkL')[0];ch.wink[1]=this.g('winkR')[0];ch.applyFace();
    ['L','R'].forEach((S,i)=>{const a=this.ax[i],g=this.g('grip'+S),w=this.g('wrist'+S),t=this.t+i*2.1,j=.05*Math.sin(t*1.1);const cu=(b,ang,ax=a.curl)=>b.quaternion.setFromAxisAngle(ax,ang);// g: index, other fingers, thumb, spread
      cu(B['idx1'+S],-(g[0]+j)*1.35);cu(B['idx2'+S],-(g[0]+j)*1.55);cu(B['fin1'+S],-(g[1]+j)*1.45);cu(B['fin2'+S],-(g[1]+j)*1.6);cu(B['thb1'+S],(i?1:-1)*g[2]*.55,a.dir);B['thb1'+S].quaternion.multiply(_q.setFromAxisAngle(a.spread,(i?-1:1)*g[2]*.35));cu(B['thb2'+S],(i?-1:1)*g[2]*.6,a.spread);
      const h=B['hand'+S].quaternion;h.multiply(_q.setFromAxisAngle(a.curl,-w[0])).multiply(_q.setFromAxisAngle(a.spread,(i?-1:1)*w[1])).multiply(_q.setFromAxisAngle(a.dir,(i?-1:1)*(w[2]||0)))});
    if(this.ch_.length&&dt>0){ch.root.updateMatrixWorld(true);B.head.getWorldQuaternion(_q);const p=B.head.getWorldPosition(_v);this.hp0=this.hp0||p.clone();const vel=_g.copy(p).sub(this.hp0).divideScalar(dt);this.hp0.copy(p);if(vel.length()>6)vel.set(0,0,0);this.hv=(this.hv||new T.Vector3).lerp(vel,1-Math.exp(-dt*12));
      // gravity plus drag, seen from the head
      const wd=this.wind||0,gw=new T.Vector3(-this.hv.x*.32+wd*(.05*Math.sin(this.t*1.3)+.04*Math.sin(this.t*2.9+1)),-1,-this.hv.z*.32+wd*.04*Math.sin(this.t*1.7+2)).applyQuaternion(_q.invert());const tx=Math.max(-.8,Math.min(.8,Math.atan2(-gw.z,-gw.y))),tz=Math.max(-.8,Math.min(.8,Math.atan2(gw.x,-gw.y)));
      for(const c of this.ch_){let sx=0,sz=0;const heavy=c.n=='cap'?[.45,.8,1,1,1]:[.45,.85,1];c.b.forEach((b,i)=>{const n=Math.max(1,Math.ceil(dt/.012)),h=dt/n,w=9-i*1.3,z=.42;for(let s=0;s<n;s++){for(const [q,tt] of [[0,tx],[1,tz]]){const a=w*w*(tt*heavy[i]-c.x[i][q])-2*z*w*c.v[i][q];c.v[i][q]+=a*h;c.x[i][q]+=c.v[i][q]*h}}b.rotation.set(c.x[i][0]-sx,0,c.x[i][1]-sz,'XYZ');sx=c.x[i][0];sz=c.x[i][1]})}}}
}

// ---- the torch: turned metal body, glass, a soft visible beam. It shines out of the thumb side of the fist.
export function makeTorch(g){const ch=g.ch,A=ch.meta.axes,k=ch.meta.hs*.92,G=new T.Group;const d=new T.Vector3(-A.curl[0],A.curl[1],A.curl[2]).normalize(),p=new T.Vector3(-(A.palm[0]-A.wrist[0]),A.palm[1]-A.wrist[1],A.palm[2]-A.wrist[2]);G.position.copy(p);G.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d);G.scale.setScalar(k);ch.B.handR.add(G);
  const on=uniform(0),lathe=(pts,m)=>{const o=new T.Mesh(new T.LatheGeometry(pts.map(q=>new T.Vector2(...q)),40),m);o.castShadow=o.receiveShadow=true;G.add(o);return o};const y=positionGeometry.y;
  const body=new T.MeshPhysicalNodeMaterial({roughness:.38,clearcoat:.5});body.colorNode=mix(color(0xd9493f),color(0xb8322c),smoothstep(.2,.8,sin(y.mul(620)).mul(.5).add(.5)).mul(smoothstep(-.055,-.05,y)).mul(smoothstep(.040,.035,y)));body.emissiveNode=rimN(.5);const met=new T.MeshPhysicalNodeMaterial({roughness:.25,clearcoat:1});met.colorNode=vec3(.62,.60,.58);met.emissiveNode=vec3(.10,.09,.08).add(rimN(.9));
  lathe([[.0001,-.075],[.011,-.075],[.0145,-.071],[.0145,-.060]],met);lathe([[.0135,-.061],[.0145,-.058],[.0142,.040],[.0150,.046]],body);lathe([[.0150,.045],[.0165,.050],[.0165,.056],[.0255,.078],[.0270,.082],[.0270,.092],[.0245,.094],[.0230,.090]],met);
  const gm=new T.MeshBasicNodeMaterial();gm.colorNode=mix(vec3(.35,.33,.28),vec3(3.2,2.5,1.4).mul(smoothstep(.024,.0,length(positionGeometry.xz)).mul(.8).add(.5)),on);const gl=new T.SphereGeometry(.0238,28,10,0,6.2832,0,Math.PI/2);gl.scale(1,.28,1);const gls=new T.Mesh(gl,gm);gls.position.y=.0895;G.add(gls);const btn=new T.Mesh(new T.CapsuleGeometry(.0042,.010,6,12),met);btn.position.set(0,.012,.0150);G.add(btn);
  // beam: nested soft cones, brighter near the glass, gone at the end
  const L=1.5,bm=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.DoubleSide,fog:false});const h=attribute('uv','vec2').y,f=abs(dot(normalize(normalWorld),Vd()));bm.colorNode=vec3(1,.80,.46).mul(pow(h,2.2)).mul(pow(f,2.4)).mul(.30).mul(on).mul(smoothstep(1,.97,h));const cg=new T.CylinderGeometry(.34,.020,L,48,1,true);{const u=cg.attributes.uv;for(let i=0;i<u.count;i++)u.setY(i,1-u.getY(i))}const beam=new T.Mesh(cg,bm);beam.position.y=.095+L/2;beam.renderOrder=6;beam.frustumCulled=false;G.add(beam);const b2=beam.clone();b2.scale.set(.5,1,.5);G.add(b2);
  const lamp=new T.Object3D;lamp.position.y=.10;G.add(lamp);const T_={group:G,on,lamp,g:0,dir:new T.Vector3,show(v=true){G.visible=v},set(v){this.g=v?1:0},update(dt,t){on.value+=(this.g-on.value)*(1-Math.exp(-dt*(this.g?16:9)));lamp.getWorldPosition(_v);this.pos=(this.pos||new T.Vector3).copy(_v);this.dir.set(0,1,0).transformDirection(G.matrixWorld)}};G.traverse(o=>{o.frustumCulled=false});g.torch=T_;return T_}
// the same child stands in the menu, on the map and in the tent: a material for each light is kept, so nothing is prepared again on the way
export const setLights=(ch,node=null)=>ch.root.traverse(o=>{if(!o.isMesh||!o.material.isMeshStandardNodeMaterial)return;const L=o.lit||=new Map([[o.material.lightsNode||null,o.material]]);let M=L.get(node);if(!M){M=o.material.clone();M.lightsNode=node;L.set(node,M)}o.material=M});
// ---- a ready child. make(base,'matvey'|'eva') -> HeroRig with .P (poses), .walk(speed), .act.*, .torch
const FILE={matvey:'mat',mat:'mat',eva:'eva'};
export async function make(base,id='matvey',o={}){const ch=await loadHero(base,FILE[id]||id,o),P=poses(ch),g=new HeroRig(ch,P.stand);g.P=P;g.id=id;makeTorch(g);if(o.torch===false)g.torch.show(false);const S=n=>o.snd&&o.snd(n),nm=ch.name;
  const back=(t,x={})=>[t,{...P.stand,...(g.torch.group.visible&&g.torch.g?P.torch:{}),...x}];
  // a hand that holds the torch keeps holding it, whatever the rest of the body does
  const ground={root:P.stand.root||[0,0,0],footL:P.stand.footL,footR:P.stand.footR,footLRot:P.stand.footLRot,footRRot:P.stand.footRRot};
  const play=st=>g.play(st.map(([t,p],i)=>{
    if(typeof p!='object')return[t,p];
    // a gesture may cut a jump short: the first pose always brings the feet back to the floor
    return[t,{...(i?{}:ground),...p,...(p.handR&&g.torch.group.visible?P.torch:{})}]}));
  g.act={
    stand:()=>play([back(0)]),
    torch:(on=true)=>{g.torch.show(true);g.torch.set(on);g.play([[0,on?P.torch:{handR:P.stand.handR,elbowR:P.stand.elbowR,gripR:P.torch.gripR}]])},
    // waves with the hand that is free
    wave:()=>{const a=g.torch.group.visible?P.wave1L:P.wave1,b=g.torch.group.visible?P.wave2L:P.wave2;return play([back(0,a),[.38,b],[.72,a],[1.06,b],[1.4,a],[1.74,b],back(2.2,P.happy),[3.4,P.calm]])},
    shh:()=>play([back(0,g.torch.group.visible?P.shhL:P.shh),back(2.4)]),
    yawn:()=>play([[0,{lid:[.4],head:[-.06,0,0]}],[.35,P.yawn],[2.1,{open:[.4],lid:[.8]}],back(2.7,P.sleepy),[3.6,{lid:[.15]}],[4.4,P.calm]]),
    laugh:()=>{const s=[back(0,P.belly)];for(let i=0;i<6;i++)s.push([.12+i*.21,{chest:[i%2?.10:-.02,0,0],head:[i%2?.04:-.12,0,i%2?.05:-.05],root:[0,i%2?-.022:0,0]}]);return play([...s,back(1.7,P.happy),[2.9,P.calm]])},
    cheer:()=>play([back(0,P.crouch),[.26,{...P.cheer,root:[0,P.hip*.34,.0],footL:P.foot(1,.02,P.hip*.22,-.02),footR:P.foot(-1,.02,P.hip*.22,-.02),footLRot:[.5,.1,0],footRRot:[.5,-.1,0]}],[.52,{...P.cheer,root:[0,-P.hip*.10,0],footL:P.foot(1),footR:P.foot(-1),footLRot:P.stand.footLRot,footRRot:P.stand.footRRot}],[.80,{root:[0,-.01,0]}],back(1.6,P.happy),[2.8,P.calm]]),
    clap:()=>{const s=[];for(let i=0;i<6;i++)s.push([i*.25,P.clap1],[i*.25+.125,P.clap2]);return play([...s,back(1.8,P.happy),[3,P.calm]])},
    knock:()=>play([back(0,P.knock1),[.34,P.knock2],[.46,P.knock1],[.62,P.knock2],[.74,P.knock1],[.90,P.knock2],back(1.15)]),
    point:()=>play([back(0,{...P.point,...P.happy}),back(2.6),[3.0,P.calm]]),
    wonder:()=>play([back(0,P.wonder),back(1.9,P.happy),[3.2,P.calm]])};
  g.name=nm;return g}
// the same child for the map: what Game.setHero expects
export const forMap=g=>({root:g.ch.root,rig:g,walk:(m,v)=>g.walk(v>.03?v:0),knock:g.act.knock,look:p=>{g.lookAt=p||null},wave:g.act.wave,yawn:g.act.yawn,update:dt=>g.update(dt)});
