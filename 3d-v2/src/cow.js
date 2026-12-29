// The cow: loading, materials, long lashes, and every pose of her small life.
import * as T from 'three/webgpu';import {attribute,mx_noise_float,positionLocal} from 'three/tsl';
import {loadCharacter} from './character.js';import {Rig} from './rig.js';
export async function load(base,o={}){const meta=await(await fetch(base+'cow.json')).json();
  const b=await loadCharacter(base+'cow.glb',{meta,fur:{count:o.furCount||62000,len:.042,width:.0088,lift:.34},eyeYaw:.46,lid:0x9a4a22,lash:0x1c0f0a,eye:{c1:0x8a4c20,c2:0x3a1b0b,ring:0x120805,iris:.92,pupil:.52}});
  const h=new T.MeshPhysicalNodeMaterial({roughness:.45,clearcoat:.3,clearcoatRoughness:.4});h.colorNode=attribute('color','vec4').rgb.mul(mx_noise_float(positionLocal.mul(40)).mul(.12).add(1));b.parts.horns.material=h;
  for(const e of b.eyes)e.gu.add(lashes(meta.eye.r));return b}
function lashes(r){const g=new T.Group,m=new T.MeshStandardNodeMaterial({color:0x140a07,roughness:.6});for(let i=0;i<9;i++){const u=.12+i/8*.76,a=u*Math.PI,l=r*(.34+.34*Math.sin(u*Math.PI)),R=r*1.07,p=k=>new T.Vector3(Math.cos(a)*(R+l*k*.95),-l*.10*k+l*.62*k*k,Math.sin(a)*(R+l*k*.95));
  const q=new T.Mesh(new T.TubeGeometry(new T.QuadraticBezierCurve3(p(0),p(.5),p(1)),8,r*.030,6),m);const P=q.geometry.attributes.position;for(let j=0;j<=8;j++){const c=p(j/8),t=1-(j/8)**2*.92;for(let z=0;z<=6;z++){const n=j*7+z;P.setXYZ(n,c.x+(P.getX(n)-c.x)*t,c.y+(P.getY(n)-c.y)*t,c.z+(P.getZ(n)-c.z)*t)}}g.add(q)}return g}
export const stand={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],neck:[0,0,0],head:[0,0,0],jaw:[-.05,0,0],
  handL:[.225,.13,.255],handR:[-.225,.13,.255],handLRot:[0,0,0],handRRot:[0,0,0],elbowL:[0,0,1],elbowR:[0,0,1],
  footL:[.235,.13,-.61],footR:[-.235,.13,-.61],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[0,0,-1],kneeR:[0,0,-1],
  lid:.02,lidLow:.10,lidTilt:0,look:[0,0],browL:[0,0,0],browR:[0,0,0],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0],tail:[0,0,0],tail2:[0,0,0],tail3:[0,0,0]};
export const soft={root:[3,1],hips:[3.4,.95],spine:[3.8,.9],chest:[4.2,.88],neck:[4.2,.85],head:[5,.78],hand:[5,.85],foot:[4.5,.9],elbow:[4,1],knee:[4,1],ear:[11,.34],earL:[11,.34],earR:[11,.34],jaw:[13,.85],lid:[10,1],look:[14,1],tail:[4.5,.5],tail2:[4,.42],tail3:[3.6,.36]};
// breathing swells the belly only, so that planted hooves never slide
class Quad extends Rig{apply(dt=0){super.apply(dt);const B=this.ch.B,br=Math.sin(this.t*Math.PI*2*this.breath.rate),k=Math.min(1.7,this.breath.amt);for(const e of this.ch.eyes)e.gu.rotation.x-=.10*(1-this.ch.lid);B.belly.scale.set(1+.027*br*k,1+.021*br*k,1);B.spine.scale.set(1,1,1);B.chest.scale.set(1,1,1)}}
export const rig=(b,p=stand)=>new Quad(b,p,soft);
export const make=async base=>rig(await load(base,{furCount:48000}));
export const calm={jaw:[-.05,0,0],lid:.02,lidLow:.10,lidTilt:0,browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0]};
export const smile={jaw:[.10,0,0],lid:.22,lidLow:.42,lidTilt:.06,browLY:.012,browRY:.012,earL:[0,0,.22],earR:[0,0,-.22]};
export const drowsy={...stand,neck:[.16,0,0],head:[.10,0,.05],lid:.46,lidLow:.12,earL:[0,0,-.28],earR:[0,0,.28],handL:[.225,.13,.30]};
export const look={...stand,neck:[-.02,.30,0],head:[.02,.45,.06]};
export const moo={...stand,...smile,root:[0,.005,-.03],chest:[-.05,.10,0],neck:[-.12,.22,0],head:[-.16,.34,.03],jaw:[.46,.0,0],lid:.62,lidLow:.45,earL:[.2,0,-.35],earR:[.2,0,.35]};
export const nod={neck:[.12,.26,0],head:[.10,.40,.10],jaw:[.06,0,0]};
export const paw={handL:[.225,.30,.42],handLRot:[.75,0,0],chest:[.02,.04,-.02]};
export const graze={...stand,root:[0,-.02,.17],chest:[.10,0,0],neck:[.44,-.02,0],head:[.10,-.05,0],jaw:[.16,0,0],lid:.34,handL:[.235,.13,.40],handR:[-.235,.13,.24],earL:[0,0,.1],earR:[0,0,-.1]};
export const chew={...stand,neck:[.05,.22,0],head:[.04,.36,.06],lid:.50,lidLow:.36,lidTilt:0,earL:[0,0,.18],earR:[0,0,-.18]};
export const yawn={...stand,neck:[-.12,.20,0],head:[-.22,.30,.10],jaw:[.64,.05,.05],lid:1,lidLow:.45,earL:[.1,0,-.5],earR:[.1,0,.5],chest:[-.05,.06,0]};
export const kneel={...stand,root:[0,-.24,.0],hips:[.16,0,0],chest:[.05,0,0],neck:[-.06,.1,0],head:[-.02,.2,0],handL:[.24,.10,.20],handR:[-.24,.10,.20],handLRot:[1.5,0,0],handRRot:[1.5,0,0],elbowL:[.1,0,1],elbowR:[-.1,0,1],lid:.55};
export const lie={...stand,root:[0,-.44,0],rootRot:[0,0,.05],hips:[0,0,0],handL:[.27,.085,.22],handR:[-.25,.085,.24],handLRot:[1.62,.1,0],handRRot:[1.62,-.1,0],elbowL:[.35,.15,1],elbowR:[-.35,.15,1],
  footL:[.46,.09,-.24],footR:[-.42,.09,-.24],footLRot:[1.35,.35,0],footRRot:[1.35,-.35,0],kneeL:[.6,.4,-1],kneeR:[-.6,.4,-1],neck:[.10,.12,0],head:[.02,.22,.05],lid:.55,lidLow:.2,earL:[0,0,-.25],earR:[0,0,.25],tail:[.2,0,.5],tail2:[.5,0,.4]};
export const asleep={...lie,chest:[.10,.10,0],neck:[.78,.42,.10],head:[-.36,.34,.16],jaw:[-.06,0,0],lid:1,lidLow:.6,earL:[.1,0,-.55],earR:[.1,0,.55]};
// tricks: up on the hind legs, curled up in the air, before and after a sneeze
export const dance={...stand,...smile,root:[0,.10,.16],hips:[-1.02,0,0],spine:[-.06,0,0],chest:[-.06,0,0],neck:[.55,0,0],head:[.50,0,0],handL:[.42,1.42,.62],handR:[-.42,1.42,.62],elbowL:[.6,-.6,.2],elbowR:[-.6,-.6,.2],handLRot:[.5,0,-.3],handRRot:[.5,0,.3],jaw:[.16,0,0]};
export const tuck={...stand,...smile,neck:[.22,0,0],head:[.10,0,0],handL:[.22,.42,.36],handR:[-.22,.42,.36],handLRot:[1.2,0,0],handRRot:[1.2,0,0],footL:[.24,.42,-.44],footR:[-.24,.42,-.44],footLRot:[.9,0,0],footRRot:[.9,0,0],jaw:[.30,0,0]};
export const leap={...stand,...smile,neck:[-.10,0,0],head:[-.06,0,0],handL:[.22,.52,.66],handR:[-.22,.44,.60],handLRot:[-.7,0,0],handRRot:[-.7,0,0],footL:[.24,.46,-.98],footR:[-.24,.40,-.92],footLRot:[1.4,0,0],footRRot:[1.4,0,0],jaw:[.30,0,0],earL:[0,0,.4],earR:[0,0,-.4]};
export const ah={...stand,root:[0,.01,-.05],neck:[-.20,0,0],head:[-.30,0,0],jaw:[.34,0,0],lid:.72,lidLow:.5,browLY:.02,browRY:.02,earL:[.2,0,-.3],earR:[.2,0,.3]};
export const choo={...stand,root:[0,-.06,-.10],neck:[.34,0,0],head:[.26,0,0],jaw:[.62,0,0],lid:1,lidLow:.7,earL:[-.4,0,.5],earR:[-.4,0,-.5],handL:[.27,.13,.36],handR:[-.27,.13,.36]};
// what the cow does as a guest in somebody else's home (see guest.js)
const front={...stand,...calm},fs={...front,...smile},gm={...moo,chest:[-.05,0,0],neck:[-.12,0,0],head:[-.16,0,.03]};
export const act={walk:stand,height:1.88,helmet:.58,helmetAt:[0,.06,.16],rest:front,
  greet:[[0,{...front,browLY:.015,browRY:.015}],[.5,{...front,root:[0,-.02,-.02],neck:[.10,0,0]}],[.9,gm],[2.3,fs],[2.8,{neck:[.14,0,0],head:[.12,0,.10]}],[3.2,fs],[3.6,{neck:[.14,0,0],head:[.12,0,-.10]}],[4,fs]],
  laugh:[0,1,2,3,4,5].map(i=>[i*.24,{...fs,jaw:[i%2?.10:.30,0,0],lid:.7,lidLow:.6,neck:[-.06+(i%2)*.10,0,0],head:[-.08+(i%2)*.10,0,i%2?.10:-.06]}]).concat([[1.6,{handL:paw.handL,handLRot:paw.handLRot}],[2.1,fs]]),
  sleepy:[[0,{...front,lid:.5,neck:[.14,0,0]}],[.8,{...yawn,neck:[-.12,0,0],head:[-.20,0,.10],chest:[0,0,0]}],[2.8,{...front,lid:.6,neck:[.16,0,0],head:[.1,0,.08]}],[3.6,{...kneel,neck:[0,0,0],head:[.02,0,0]}],[4.8,{...lie,neck:[.10,0,0],head:[.04,0,.05]}],[6,{lid:.6}]],
  night:[[0,{lid:.8}],[1,{lid:.6}],[1.8,{lid:.9}],[2.3,{...asleep,chest:[.10,0,0],neck:[.78,.25,.06],head:[-.36,.2,.12]}]]};
