import {Rig} from './rig.js';import {loadCharacter} from './character.js';import * as T from 'three/webgpu';import * as C from './cat.js';
export async function load(base,fur={}){const meta=await(await fetch(base+'dog.json')).json();const ch=await loadCharacter(base+'dog.glb',{meta,fur:{count:64000,len:.066,width:.0088,...fur},lid:0x9c6a35,lash:0x24120a,eyeYaw:.14,eye:{iris:1.04,pupil:.62,c1:0x8a4a1c,c2:0x3a1a0a,ring:0x140804}});
  ch.parts.lips.material=new T.MeshStandardNodeMaterial({color:0x2e1512,roughness:.55});ch.parts.lips.castShadow=false;ch.parts.tongue.material=new T.MeshPhysicalNodeMaterial({color:0xd4596c,roughness:.45,clearcoat:.4,clearcoatRoughness:.4});C.openEyes(ch,{lid:0xc99854});return ch}
export const sit={...C.sit,handL:[.125,.105,.24],handR:[-.125,.105,.24],footL:[.318,.085,-.20],footR:[-.318,.085,-.20],pant:[0],jaw:[-.20],tong:[-.10,.05,.6],lid:.20,lidLow:.22,lidTilt:-.06,tail:[.75,.3,0],tailC:[.16,.05,0],tailW:[.10,2.2],flapL:[0,0,0],flapR:[0,0,0]};
const D=(p,o={})=>{const q={...p,...o};for(const k of['tailC','lidTilt','tong'])if(!(k in o))q[k]=sit[k];return q};
export const stand=D(C.stand,{handL:[.13,.105,.36],handR:[-.13,.105,.36],footL:[.185,.085,-.34],footR:[-.185,.085,-.34],tail:[.85,0,0],tailW:[.22,3]});
export const smile={jaw:[.12],tong:[-.01,.13,1],lid:.08,lidLow:.42,pant:[1]};
export const calm={jaw:[-.20],tong:[-.10,.05,.6],lid:.20,lidLow:.22,pant:[0]};
export const lie=D(C.lie,{...calm,handL:[.115,.075,.66],handR:[-.115,.075,.64],footL:[.35,.08,-.10],footR:[-.35,.08,-.10],neck:[-.34,0,0],head:[-.56,0,0],tail:[-.55,.9,0],tailC:[0,.22,0],tailW:[.08,1],lid:.36});
export const asleep={...lie,spine:[.10,0,-.10],chest:[.02,0,-.12],neck:[-.24,0,-.06],head:[-.64,.10,.12],lid:1,lidLow:.5,lidTilt:-.02,tailW:[.02,.35]};
export const bow=D(C.stretch,{...calm,jaw:[.10],tong:[-.02,.13,1],pant:[1],lid:.05,lidLow:.3,head:[-.72,0,0],tail:[1.2,0,0],tailW:[.34,4.6],earL:[0,0,0],earR:[0,0,0],handL:[.16,.09,.76],handR:[-.16,.09,.76]});
export const munch={...stand,root:[0,.18,0],hips:[1.20,0,0],spine:[.06,0,0],chest:[.06,0,0],neck:[-.18,0,0],head:[-.44,0,0],handL:[.17,.09,.32],handR:[-.17,.09,.32],footL:[.23,.085,-.26],footR:[-.23,.085,-.26],lid:.80,lidLow:.6,look:[0,-.1],tailW:[.26,3.6]};
export const sniff={...stand,root:[0,.20,0],hips:[1.16,0,0],neck:[-.10,0,0],head:[-.62,0,0],lid:.12,look:[0,-.15],tailW:[.30,4]};
export const pawUp={...sit,...smile,handL:[.22,.72,.50],handLRot:[-1.15,0,0],elbowL:[.6,-.6,-.3],chest:[.03,-.06,.06],head:[-.03,.04,-.12],tailW:[.30,4.4]};
export const pawUp2={handL:[.34,.66,.50],handLRot:[-1.15,0,-.4],head:[-.02,.04,-.04]};
export const bark={jaw:[.34],head:[-.20,0,0],tong:[-.05,.1,1],neck:[-.06,0,0]};
export const yawn={...sit,jaw:[.70],tong:[-.01,-.05,1],lid:1,lidLow:.5,head:[-.40,0,.05],neck:[-.12,0,0],chest:[-.08,0,0],earL:[.1,0,-.1],earR:[.1,0,.1],pant:[0]};
export const soft={...C.soft,ear:[9,.30],flap:[7,.24],tail:[4,.7]};
export function rig(ch,base=sit){const g=new Rig(ch,base,soft);g.layers.push((g,add,t)=>{const a=g.g('pant')[0];add.jaw=[Math.sin(t*15)*.055*a,0,0];if(a>.02)g.ch.B.tong&&(g.x.tong[0]+=Math.sin(t*15+1)*.0012*a)});g.layers.push(C.tongueLayer,C.tailLayer(5,.4));
  // the soft tips of the ears lag behind the head
  const o={v:0,p:0,h:null};g.layers.push((g,add,t)=>{for(const S of['L','R']){const k='flap'+S,p=g.g(k),s=S=='L'?1:-1,e=g.v['ear'+S]||[0,0,0],hv=g.v.head||[0,0,0];g.ch.B[k].rotation.set(p[0]-hv[0]*.05,p[1],p[2]-e[2]*.05*1-hv[2]*.05,'YXZ')}});return g}
export const make=async(base,n=64000)=>rig(await load(base,{count:n}),sit);
// what the dog can do as a guest in somebody else's home (see guest.js)
const wave=n=>[...Array(n)].flatMap((_,i)=>[[i*.7,pawUp],[i*.7+.35,pawUp2]]);
export const act={walk:stand,height:1.45,rest:{...sit,...calm},greet:[...wave(3),[2.2,{...sit,...smile,tailW:[.30,4.4]}]],laugh:[[0,bow],[.5,bark],[.65,{jaw:[.05],head:[-.72,0,0]}],[1.0,bark],[1.15,{jaw:[.05],head:[-.72,0,0]}],[2.0,{...sit,...smile,tailW:[.30,4.4]}],[3.4,{...sit,...calm}]],sleepy:[[0,{...sit,...calm,lid:.6,head:[.10,0,.06]}],[.9,yawn],[2.8,{...sit,...calm,lid:.7,head:[.10,0,.06]}],[3.6,lie]],night:[[0,{...lie,lid:.7}],[1.4,asleep]],helmet:.62};
