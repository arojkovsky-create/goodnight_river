// Winter for any home: snow lies on whatever faces the sky and is not under a roof, flakes drift past, flowers sleep under the snow.
// winterize(scene, {under:[[x0,y0,z0,x1,y1,z1],...], centre:[x,y,z], hide:/regexp of mesh names/, amount})
import * as T from 'three/webgpu';import {uniform,vec3,vec4,float,mix,smoothstep,saturate,dot,max,min,abs,sin,cos,fract,hash,instanceIndex,positionLocal,positionWorld,normalWorld,texture,pow,step} from 'three/tsl';import {noiseTex,S} from './sky.js';
export function winterize(scene,o={}){const N=noiseTex(),t=uniform(0),seen=new Map;
  let open=float(1);for(const b of o.under||[]){const p=positionWorld,e=.12;const ins=smoothstep(b[0]-e,b[0]+e,p.x).mul(smoothstep(b[3]+e,b[3]-e,p.x)).mul(smoothstep(b[1]-e,b[1]+e,p.y)).mul(smoothstep(b[4]+e,b[4]-e,p.y)).mul(smoothstep(b[2]-e,b[2]+e,p.z)).mul(smoothstep(b[5]+e,b[5]-e,p.z));open=open.mul(ins.oneMinus())}
  const q=texture(N,positionWorld.xz.mul(.33)).a.sub(.5).mul(.55),s=smoothstep(.34,.60,normalWorld.y.add(q)).mul(open).mul(o.amount??1).toVar();const L=c=>dot(c,vec3(.3,.55,.15));
  scene.traverse(m=>{if(!m.isMesh||m.isSkinnedMesh)return;let b=m;while(b){if(b.userData.warm)return;b=b.parent}if(o.hide&&o.hide.test(m.name)){m.visible=false;return}const M=m.material;if(!M||M.isArray||M.side===T.BackSide||M.blending===T.AdditiveBlending||M.transmission>0||(M.transparent&&!m.userData.snow)||seen.has(M))return;seen.set(M,1);
    const wh=vec3(.82,.89,1),snow=c=>{c=vec3(c.x??c.r,c.y??c.g,c.z??c.b);return c};
    if(M.isMeshBasicNodeMaterial||M.isMeshBasicMaterial){if(M.colorNode){const c=vec4(M.colorNode).rgb;M.colorNode=mix(c,wh.mul(L(c).mul(2.3).add(.03)),s)}}
    else{const base=M.colorNode?vec4(M.colorNode).rgb:vec3(M.color.r,M.color.g,M.color.b);if(M.emissiveNode){const e=vec3(M.emissiveNode),k=float(.62).div(max(L(base),.05)).min(7);M.emissiveNode=mix(e,wh.mul(L(e)).mul(k),s)}M.colorNode=mix(base,wh.mul(.80),s);if(M.roughnessNode==null)M.roughness=Math.max(M.roughness,.8)}
    M.needsUpdate=true});
  const n=700,c=o.centre||[0,1.5,0],R=o.size||[13,7,10],i=float(instanceIndex),a=hash(i.add(5)),b=hash(i.add(91)),d=hash(i.add(177)),y=fract(b.sub(t.mul(d.mul(.03).add(.045))));const p=vec3(a.sub(.5).mul(R[0]).add(sin(t.mul(.6).add(b.mul(30))).mul(.35)).add(c[0]),y.sub(.5).mul(R[1]).add(c[1]),d.sub(.5).mul(R[2]).add(cos(t.mul(.5).add(a.mul(30))).mul(.35)).add(c[2]));
  let vis=float(1);for(const b of o.under||[])vis=vis.mul(step(b[0],p.x).mul(step(p.x,b[3])).mul(step(b[2],p.z)).mul(step(p.z,b[5])).oneMinus());
  const M=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,fog:false});M.positionNode=positionLocal.mul(a.mul(.8).add(.6)).mul(vis).add(p);M.colorNode=vec3(.78,.87,1.05).mul(smoothstep(0,.06,y).mul(smoothstep(1,.94,y)));M.opacityNode=float(.9);const f=new T.InstancedMesh(new T.IcosahedronGeometry(o.flake||.016,1),M,n);f.frustumCulled=false;f.renderOrder=7;scene.add(f);
  return{update(T_){t.value=T_}}}
