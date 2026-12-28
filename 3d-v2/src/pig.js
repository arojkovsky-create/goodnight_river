// The pig: soft translucent skin under a pale fuzz, and all of its poses.
import * as T from 'three/webgpu';import {attribute,mx_noise_float,positionLocal,float,vec3,mix,smoothstep,pow,saturate,dot,normalize,normalWorld,cameraPosition,positionWorld} from 'three/tsl';
import {loadCharacter,rim} from './character.js';import {Rig} from './rig.js';
export async function load(base,o={}){const meta=await(await fetch(base+'pig.json')).json();
  const b=await loadCharacter(base+'pig.glb',{meta,fur:{count:o.furCount||38000,len:.024,width:.0036,lift:.36},eyeYaw:.34,lid:0xe59a90,lash:0x3a1a14,eye:{c1:0x5a3a24,c2:0x24140c,ring:0x0d0604,iris:.90,pupil:.52}});
  const m=new T.MeshPhysicalNodeMaterial({roughness:.52,clearcoat:.10,clearcoatRoughness:.5}),vc=attribute('color','vec4'),fr=pow(saturate(float(1).sub(dot(normalWorld,normalize(cameraPosition.sub(positionWorld))))),2.4);
  const pore=mx_noise_float(positionLocal.mul(46)).mul(.035).add(1);m.colorNode=vc.rgb.mul(vec3(1,.86,.84)).mul(mix(vec3(.62,.34,.32),vec3(1),vc.a)).mul(pore).mul(.92);
  const cd=saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.7).add(.3)),wd=saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.7).add(.3));
  // light bleeding through thin skin (ears, snout, silhouette)
  m.emissiveNode=vc.rgb.mul(vec3(1,.30,.22)).mul(.055).add(vec3(1,.42,.30).mul(fr).mul(wd).mul(rim.warmAmt).mul(.55)).add(rim.cool.mul(rim.coolAmt).mul(fr).mul(cd).mul(.26).mul(smoothstep(.55,.95,vc.a)));
  b.parts.body.material=m;const h=new T.MeshPhysicalNodeMaterial({color:0x6b4038,roughness:.45,clearcoat:.35});const fc=attribute('furCol','vec4');b.fur.material.colorNode=fc.rgb.mul(fc.rgb).div(fc.a.mul(.62).add(.5)).mul(mix(vec3(1.02,.90,.86),vec3(1.08,.98,.92),fc.a));b.parts.claws.material=h;return b}
export const stand={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],neck:[0,0,0],head:[0,0,0],jaw:[-.07,0,0],
  handL:[.21,.09,.215],handR:[-.21,.09,.215],handLRot:[0,0,0],handRRot:[0,0,0],elbowL:[0,0,1],elbowR:[0,0,1],
  footL:[.22,.09,-.47],footR:[-.22,.09,-.47],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[0,0,-1],kneeR:[0,0,-1],
  lid:0,lidLow:.12,lidTilt:-.06,look:[0,0],browL:[0,0,0],browR:[0,0,0],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0],tail:[0,0,0]};
export const soft={root:[3.6,.85],hips:[3.8,.85],spine:[4.2,.85],chest:[4.6,.82],neck:[4.8,.8],head:[5.6,.72],hand:[5.6,.8],foot:[5,.9],elbow:[4,1],knee:[4,1],ear:[10,.26],earL:[10,.26],earR:[10,.26],jaw:[14,.8],lid:[10,1],look:[14,1],tail:[13,.18]};
// breathing swells the belly only, so that planted hooves never slide
class Quad extends Rig{apply(dt=0){super.apply(dt);const B=this.ch.B,br=Math.sin(this.t*Math.PI*2*this.breath.rate),k=Math.min(1.7,this.breath.amt);for(const e of this.ch.eyes)e.gu.rotation.x-=.17*(1-this.ch.lid);B.belly.scale.set(1+.027*br*k,1+.021*br*k,1);B.spine.scale.set(1,1,1);B.chest.scale.set(1,1,1)}}
export const rig=(b,p=stand)=>new Quad(b,p,soft);
export const make=async base=>rig(await load(base,{furCount:32000}));
export const calm={jaw:[-.07,0,0],lid:0,lidLow:.12,lidTilt:-.06,browL:[0,0,.08],browR:[0,0,-.08],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0]};
export const smile={jaw:[.16,0,0],lid:.06,lidLow:.22,lidTilt:-.06,browL:[0,0,.16],browR:[0,0,-.16],browLY:.016,browRY:.016,earL:[-.1,0,.16],earR:[-.1,0,-.16]};
// lying on the straw, chin over the boards
export const lie={...stand,...calm,root:[0,-.27,0],hips:[.02,0,0],handL:[.27,.07,.52],handR:[-.27,.07,.52],handLRot:[-.25,.15,0],handRRot:[-.25,-.15,0],elbowL:[.7,.6,-.4],elbowR:[-.7,.6,-.4],footL:[.40,.08,-.30],footR:[-.40,.08,-.30],footLRot:[.2,.3,0],footRRot:[.2,-.3,0],kneeL:[.7,.5,-.5],kneeR:[-.7,.5,-.5],neck:[-.02,0,0],head:[0,.0,.05]};
// front trotters up on the fence
export const up={...stand,...calm,root:[0,-.10,.47],hips:[-.46,0,0],spine:[-.10,0,0],chest:[.10,0,0],neck:[.20,0,0],head:[.24,0,0],handL:[.20,.485,.90],handR:[-.20,.485,.90],handLRot:[.10,0,0],handRRot:[.10,0,0],elbowL:[.35,.3,-1],elbowR:[-.35,.3,-1],footL:[.23,.09,.02],footR:[-.23,.09,.02]};
export const oink={...up,...smile,head:[.12,.06,.10],neck:[.10,0,0],jaw:[.44,0,0],lid:.35,lidLow:.5};
export const chew={...up,...smile,jaw:[-.02,0,0],head:[.20,.04,.08],lid:.40,lidLow:.4,lidTilt:0};
export const reach={...up,head:[.02,.0,-.04],neck:[.06,0,0],jaw:[.50,0,0],lid:0,look:[0,.1],browLY:.02,browRY:.02,earL:[-.35,0,.1],earR:[-.35,0,-.1]};
export const yawn={...up,head:[-.02,.05,.14],neck:[.05,0,0],jaw:[.62,0,0],lid:1,lidLow:.4,earL:[.35,0,-.2],earR:[.35,0,.2],browLY:.02,browRY:.02};
export const asleep={...lie,root:[0,-.27,.04],neck:[.13,0,0],head:[.10,.06,.20],jaw:[-.07,0,0],lid:1,lidLow:.55,browL:[0,0,-.05],browR:[0,0,.05],browLY:-.006,browRY:-.006,earL:[.45,0,-.25],earR:[.40,0,.25]};
// tricks: up on the hind trotters, curled up in the air, stretched in a leap, shaking off water
export const upright={...stand,...smile,root:[0,.12,.06],hips:[-1.12,0,0],spine:[-.06,0,0],chest:[0,0,0],neck:[.45,0,0],head:[.52,0,0],handL:[.30,.92,.52],handR:[-.30,.92,.52],elbowL:[.7,-.6,.1],elbowR:[-.7,-.6,.1],handLRot:[-.9,0,0],handRRot:[-.9,0,0]};
export const tuck={...stand,...smile,neck:[.18,0,0],head:[.10,0,0],handL:[.20,.26,.30],handR:[-.20,.26,.30],handLRot:[1.1,0,0],handRRot:[1.1,0,0],footL:[.21,.26,-.34],footR:[-.21,.26,-.34],footLRot:[.9,0,0],footRRot:[.9,0,0],jaw:[.40,0,0],earL:[.3,0,-.3],earR:[.3,0,.3]};
export const leap={...stand,...smile,head:[-.10,0,0],handL:[.22,.34,.52],handR:[-.22,.30,.48],handLRot:[-.8,0,0],handRRot:[-.8,0,0],footL:[.22,.32,-.74],footR:[-.22,.28,-.70],footLRot:[1.3,0,0],footRRot:[1.3,0,0],jaw:[.44,0,0],earL:[.5,0,-.4],earR:[.5,0,.4]};
export const splat={...stand,...smile,root:[0,-.16,0],handL:[.42,.09,.40],handR:[-.42,.09,.40],elbowL:[.8,.3,.4],elbowR:[-.8,.3,.4],footL:[.40,.09,-.50],footR:[-.40,.09,-.50],lid:.9,lidLow:.7,jaw:[.30,0,0]};
// what the pig does as a guest in somebody else's home (see guest.js)
const front={...stand,...calm},fs={...front,...smile},hop=(y,p={})=>({...fs,root:[0,y,0],handL:[.21,.09+y,.215],handR:[-.21,.09+y,.215],footL:[.22,.09+y,-.47],footR:[-.22,.09+y,-.47],...p});
export const act={height:1.36,helmet:.50,helmetAt:[0,.14,.12],rest:front,
  greet:[[0,{...front,browLY:.02,browRY:.02}],[.4,{...fs,root:[0,-.06,0]}],[.6,hop(.16,{jaw:[.4,0,0]})],[.85,hop(0,{jaw:[.2,0,0]})],[1.15,{...fs,root:[0,-.06,0]}],[1.35,hop(.16,{jaw:[.4,0,0]})],[1.6,hop(0)],[2.2,{...fs,handR:[-.26,.40,.46],handRRot:[-.5,0,0],head:[0,.1,.14]}],[2.6,{handR:[-.34,.34,.46]}],[2.95,{handR:[-.22,.42,.46]}],[3.3,{handR:[-.34,.34,.46]}],[3.7,fs]],
  laugh:[0,1,2,3,4,5].map(i=>[i*.2,{...fs,root:[0,i%2?.02:-.03,0],jaw:[i%2?.12:.36,0,0],lid:.6,lidLow:.7,head:[-.06+(i%2)*.12,0,i%2?.12:-.08]}]).concat([[1.4,fs]]),
  sleepy:[[0,{...front,lid:.5,neck:[.12,0,0]}],[.8,{...front,jaw:[.62,0,0],lid:1,lidLow:.4,head:[-.22,0,.12],earL:[.35,0,-.2],earR:[.35,0,.2]}],[2.7,{...front,lid:.6,neck:[.14,0,0],head:[.06,0,.08]}],[3.4,{...lie,lid:.55}],[5,{lid:.65}]],
  night:[[0,{lid:.85}],[1,{lid:.65}],[1.7,{lid:.9}],[2.1,asleep]]};
