import {Rig} from './rig.js';import {loadCharacter} from './character.js';import * as T from 'three/webgpu';import * as C from './cat.js';
export async function load(base,fur={}){const meta=await(await fetch(base+'dog.json')).json();const ch=await loadCharacter(base+'dog.glb',{meta,fur:{count:64000,len:.066,width:.0088,...fur},lid:0xb87a38,lash:0x24120a,eyeYaw:.14,eye:{iris:1.04,pupil:.62,c1:0x8a4a1c,c2:0x3a1a0a,ring:0x140804}});
  ch.parts.lips.material=new T.MeshStandardNodeMaterial({color:0x2e1512,roughness:.55});ch.parts.lips.castShadow=false;ch.parts.tongue.material=new T.MeshPhysicalNodeMaterial({color:0xd4596c,roughness:.45,clearcoat:.4,clearcoatRoughness:.4});C.openEyes(ch);return ch}
export const sit={...C.sit,handL:[.125,.105,.24],handR:[-.125,.105,.24],footL:[.318,.085,-.20],footR:[-.318,.085,-.20],jaw:[-.20],tong:[-.10,.05,.6],lid:.20,lidLow:.22,lidTilt:-.06,tail:[.75,.3,0],tailC:[.16,.05,0],tailW:[.10,2.2],flapL:[0,0,0],flapR:[0,0,0]};
const D=(p,o={})=>{const q={...p,...o};for(const k of['tailC','lidTilt','tong'])if(!(k in o))q[k]=sit[k];return q};
export const stand=D(C.stand,{handL:[.13,.105,.36],handR:[-.13,.105,.36],footL:[.185,.085,-.34],footR:[-.185,.085,-.34],tail:[.85,0,0],tailW:[.22,3]});
export const smile={jaw:[.12],tong:[0,.10,1],lid:.10,lidLow:.42};
export const soft={...C.soft,ear:[9,.30],flap:[7,.24],tail:[4,.7]};
export function rig(ch,base=sit){const g=new Rig(ch,base,soft);g.layers.push(C.tongueLayer,C.tailLayer(5,.4));
  // the soft tips of the ears lag behind the head
  const o={v:0,p:0,h:null};g.layers.push((g,add,t)=>{for(const S of['L','R']){const k='flap'+S,p=g.g(k),s=S=='L'?1:-1,e=g.v['ear'+S]||[0,0,0],hv=g.v.head||[0,0,0];g.ch.B[k].rotation.set(p[0]-hv[0]*.05,p[1],p[2]-e[2]*.05*1-hv[2]*.05,'YXZ')}});return g}
