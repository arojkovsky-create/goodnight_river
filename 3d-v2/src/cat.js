import {Rig} from './rig.js';import {loadCharacter} from './character.js';import * as T from 'three/webgpu';
export async function load(base,fur={}){const meta=await(await fetch(base+'cat.json')).json();const ch=await loadCharacter(base+'cat.glb',{meta,fur:{count:62000,len:.062,width:.0085,...fur},lid:0xc98a55,lash:0x3a1a10,eyeYaw:.16,eye:{iris:1.02,pupil:.60,c1:0xa2c64e,c2:0x3c7c3a,ring:0x12301a}});
  const w=new T.MeshStandardNodeMaterial({color:0xfff6e6,roughness:.5});if(ch.parts.whiskers){ch.parts.whiskers.material=w;ch.parts.whiskers.castShadow=false}ch.parts.lips.material=new T.MeshStandardNodeMaterial({color:0x4a1c18,roughness:.6});ch.parts.lips.castShadow=false;openEyes(ch);return ch}
// wide open eyes: the upper lid slides right back into the brow (lid 0), lid 1 is closed
export function openEyes(ch,up=1.28,lo=1.05){ch.applyFace=function(){for(const e of this.eyes){const c=Math.min(1,this.lid+Math.max(0,-this.look.y-.05)*.9);e.gu.rotation.set(-up+(up+.30)*c,0,e.s*this.lidTilt);e.gd.rotation.x=lo-(lo-.28)*Math.max(c,this.lidLow);const l=this.look.clone();l.applyAxisAngle(Y,-e.g.rotation.y);e.look.value.copy(l).normalize()}};ch.applyFace()}
const Y=new T.Vector3(0,1,0);
export const sit={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],neck:[0,0,0],head:[0,0,0],jaw:[-.20],
  handL:[.112,.105,.24],handR:[-.112,.105,.24],handLRot:[0,0,0],handRRot:[0,0,0],elbowL:[.3,0,-1],elbowR:[-.3,0,-1],
  footL:[.30,.085,-.20],footR:[-.30,.085,-.20],footLRot:[0,.12,0],footRRot:[0,-.12,0],kneeL:[.35,1,.4],kneeR:[-.35,1,.4],
  tong:[-.05,0,.6],lid:.24,lidLow:.30,lidTilt:-.14,tail:[.55,.5,0],tailC:[.38,.10,0],tailW:[.05,1.3],look:[0,0],browL:[0,0,0],browR:[0,0,0],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0]};
// on all fours; everything that walks starts from here
export const stand={...sit,root:[0,.27,.02],hips:[1.02,0,0],spine:[.04,0,0],chest:[0,0,0],neck:[-.52,0,0],head:[-.50,0,0],handL:[.115,.105,.36],handR:[-.115,.105,.36],footL:[.17,.085,-.34],footR:[-.17,.085,-.34],footLRot:[0,.05,0],footRRot:[0,-.05,0],kneeL:[.12,.2,1],kneeR:[-.12,.2,1],elbowL:[.2,0,-1],elbowR:[-.2,0,-1],tail:[.55,0,0],tailC:[.26,0,.1],tailW:[.06,1.2]};
export const stretch={...stand,root:[0,.30,-.08],hips:[1.34,0,0],spine:[.10,0,0],chest:[.10,0,0],neck:[-.75,0,0],head:[-.62,0,0],handL:[.13,.09,.78],handR:[-.13,.09,.78],elbowL:[.5,.1,-1],elbowR:[-.5,.1,-1],footL:[.18,.085,-.38],footR:[-.18,.085,-.38],tail:[1.35,0,0],tailC:[.22,0,0],tailW:[.09,1.6],lid:1,lidLow:.6,jaw:[-.2],earL:[-.1,0,-.25],earR:[-.1,0,.25]};
export const lie={...sit,root:[0,-.12,-.06],hips:[.98,0,0],spine:[.10,0,0],chest:[-.02,0,0],neck:[-.40,0,0],head:[-.50,0,0],handL:[.095,.075,.66],handR:[-.095,.075,.64],elbowL:[.7,-.3,-1],elbowR:[-.7,-.3,-1],footL:[.33,.08,-.10],footR:[-.33,.08,-.10],kneeL:[.8,.6,.5],kneeR:[-.8,.6,.5],tail:[-.12,1.05,0],tailC:[0,.36,0],tailW:[.05,.8],lid:.34};
// curled up on one side of the cushion, nose near the tail
export const asleep={...lie,root:[0,-.13,-.06],hips:[1.0,0,-.06],spine:[.10,0,-.16],chest:[.02,0,-.18],neck:[-.26,0,-.10],head:[-.62,.10,.16],handL:[.12,.07,.60],handR:[-.12,.07,.58],tail:[-.10,1.35,0],tailC:[.02,.40,0],tailW:[.02,.35],lid:1,lidLow:.55,lidTilt:-.06,earL:[.05,0,-.12],earR:[.05,0,.12],jaw:[-.2]};
export const crouchLap={...stand,root:[0,.13,-.02],hips:[1.20,0,0],spine:[.06,0,0],chest:[.10,0,0],neck:[-.12,0,0],head:[-.62,0,0],handL:[.17,.09,.36],handR:[-.17,.09,.36],footL:[.24,.085,-.22],footR:[-.24,.085,-.22],kneeL:[.5,.6,.8],kneeR:[-.5,.6,.8],lid:.62,look:[0,-.25],tail:[.10,.3,0],tailC:[.10,.16,0]};
export const smile={lid:.10,lidLow:.46,jaw:[-.02],earL:[0,0,0],earR:[0,0,0]};
export const happy={lid:.96,lidLow:.75,jaw:[-.10]};
export const batUp={...sit,root:[0,0,0],hips:[.10,0,0],chest:[.10,-.10,.08],neck:[.18,0,0],head:[.16,-.10,-.10],handL:[.20,.56,.52],handLRot:[-.9,0,0],elbowL:[.6,-.6,-.3],look:[.1,-.3],lid:.04,lidLow:.1,tailW:[.16,2.6]};
export const batDown={handL:[.10,.20,.62],handLRot:[-.2,0,0],chest:[.20,-.06,.02],head:[.24,-.06,-.02]};
export const washA={...sit,handL:[.075,.80,.50],handLRot:[-1.35,-.3,.25],elbowL:[.9,-.7,.1],neck:[.20,0,0],head:[.16,.12,.10],lid:.82,lidLow:.5,jaw:[.10],tong:[.03,0,1]};
export const washB={handL:[.17,1.00,.46],handLRot:[-1.5,-.3,.5],head:[.24,.10,.30],jaw:[-.16],tong:[-.05,0,.6],lid:1};
export const yawn={...sit,jaw:[.62],lid:1,lidLow:.5,head:[-.42,0,.04],neck:[-.12,0,0],chest:[-.08,0,0],earL:[-.35,0,-.35],earR:[-.35,0,.35],tong:[.015,-.1,1]};
export const soft={root:[4,.95],rootRot:[4,.95],hips:[4.5,.9],spine:[4.8,.86],chest:[5.2,.84],neck:[6,.8],head:[6.6,.74],hand:[7,.82],handLRot:[7,.9],handRRot:[7,.9],footLRot:[6,.95],footRRot:[6,.95],foot:[6,.95],elbow:[5,1],knee:[5,1],ear:[14,.36],jaw:[14,.8],lid:[11,1],lidLow:[9,1],look:[15,1],tail:[3.2,.75],tailC:[2.8,.7],tailW:[2,1]};
// the tail is a chain: a curl shared by all joints plus a wave that runs to the tip
export function tailLayer(n,phase=.55){return(g,add,t)=>{const c=g.g('tailC'),w=g.g('tailW'),B=g.ch.B,ph=g.tailPh=(g.tailPh||0)+(g._tt!=null?Math.max(0,Math.min(.1,t-g._tt)):0)*w[1]*2;g._tt=t;
  for(let i=1;i<=n;i++){const k='tail'+(i>1?i:''),a=w[0]*(.35+i*.28),x=(i>1?c[0]:0)*(1+(c[2]||0)*(i-n/2))+a*.45*Math.sin(ph*.7-i*phase+1),y=(i>1?c[1]:0)+a*Math.sin(ph-i*phase);if(i<=3)add[k]=[x,y,0];else if(B[k])B[k].rotation.set(x,y,0,'YXZ')}}}
export function rig(ch,base=sit){const g=new Rig(ch,base,soft);g.layers.push(tailLayer(6));g.layers.push(tongueLayer);return g}
// tong = [how far out, tilt, thickness]
export const tongueLayer=g=>{const B=g.ch.B.tongue,t=g.g('tong');if(!B)return;B.position.copy(g.ch.rest.tongue);B.position.z+=t[0];B.rotation.x=t[1];B.scale.set(1,Math.max(.2,t[2]),1)};
export const make=async(base,n=62000)=>rig(await load(base,{count:n}),sit);
// what the cat can do as a guest in somebody else's home (see guest.js)
const paw=[[0,{...batUp,...smile,handL:[.24,.78,.46],handLRot:[-1.2,0,0]}],[.4,{handL:[.34,.74,.46],handLRot:[-1.2,0,-.4]}],[.8,{handL:[.24,.78,.46],handLRot:[-1.2,0,.1]}],[1.2,{handL:[.34,.74,.46],handLRot:[-1.2,0,-.4]}],[1.6,{...sit,...smile}]];
export const act={height:1.48,rest:sit,greet:paw,laugh:[[0,washA],[.6,washB],[1.1,washA],[1.7,washB],[2.3,{...sit,...happy,head:[-.06,.05,.14]}],[3.4,sit]],sleepy:[[0,{...sit,lid:.6,head:[.10,0,.06]}],[.9,yawn],[2.8,{...sit,lid:.7,head:[.10,0,.06]}],[3.6,lie]],night:[[0,{...lie,lid:.7}],[1.4,asleep]],helmet:.60};
