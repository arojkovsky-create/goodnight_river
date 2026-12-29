import {Rig} from './rig.js';import {loadCharacter} from './character.js';import {fun} from './fun.js';
const PI=Math.PI;
// ---- poses (metres, character space: +Z forward, L = +X) ----
export const sit={root:[0,0,0],rootRot:[0,0,0],hips:[-.05,0,0],spine:[.04,0,0],chest:[.06,0,0],neck:[.05,0,0],head:[-.02,0,0],jaw:[-.13],
  handL:[.60,.54,.52],handR:[-.60,.54,.52],handLRot:[.15,0,0],handRRot:[.15,0,0],elbowL:[1,-.1,-.6],elbowR:[-1,-.1,-.6],
  footL:[.46,.18,.84],footR:[-.46,.18,.84],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[.35,1,.1],kneeR:[-.35,1,.1],
  lid:.24,lidLow:.1,lidTilt:0,look:[0,0],browL:[0,0,.05],browR:[0,0,-.05],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0]};
export const lie={...sit,root:[0,-.10,-.45],hips:[1.20,0,0],spine:[.10,0,.04],chest:[.06,0,.03],neck:[.22,0,0],head:[-1.46,.38,.10],
  handL:[.02,.10,.98],handR:[-.12,.11,1.12],handLRot:[-.42,-1.25,0],handRRot:[-.42,1.05,0],elbowL:[1,-.9,.4],elbowR:[-1,-.9,.4],
  footL:[.52,.13,-.02],footR:[-.52,.13,-.02],footLRot:[1.45,.35,0],footRRot:[1.45,-.35,0],kneeL:[.6,1,.9],kneeR:[-.6,1,.9],lid:.30,browL:[0,0,.17],browR:[0,0,-.17],browLY:.006,browRY:.006};
export const asleep={...lie,head:[-1.16,.20,.20],neck:[.28,0,0],lid:1,lidLow:.6,browL:[0,0,-.12],browR:[0,0,.12],browLY:-.012,browRY:-.012,jaw:[-.13],earL:[.15,0,-.15],earR:[.15,0,.15]};
export const soft={root:[3.2,1],hips:[3.4,.95],spine:[3.8,.9],chest:[4.2,.88],neck:[4.8,.8],head:[5.2,.75],hand:[5,.82],handLRot:[5,.9],handRRot:[5,.9],foot:[4,.95],elbow:[4,1],knee:[4,1],ear:[11,.38],earL:[11,.38],earR:[11,.38],jaw:[13,.8],lid:[10,1],browL:[9,.8],browR:[9,.8],look:[14,1]};
// on all fours, the way a bear walks; and up on his hind legs
export const four={...sit,root:[0,.32,-.35],hips:[1.22,0,0],spine:[.05,0,0],chest:[.02,0,0],neck:[-.25,0,0],head:[-.72,0,0],handL:[.28,.12,.72],handR:[-.28,.12,.72],handLRot:[0,-.1,0],handRRot:[0,.1,0],elbowL:[.6,.2,-1],elbowR:[-.6,.2,-1],
  footL:[.34,.10,-.22],footR:[-.34,.10,-.22],footLRot:[1.45,.15,0],footRRot:[1.45,-.15,0],kneeL:[.5,.3,1],kneeR:[-.5,.3,1]};
export const stand={...sit,root:[0,.30,-.05],hips:[.12,0,0],spine:[.02,0,0],handL:[.62,.86,.40],handR:[-.62,.86,.40],footL:[.30,.10,.14],footR:[-.30,.10,.14],footLRot:[1.45,.2,0],footRRot:[1.45,-.2,0],kneeL:[.5,.2,1],kneeR:[-.5,.2,1]};
export const bearRig=(ch,base=sit)=>{const r=new Rig(ch,base,soft);fun(r,{pivot:.80,gait:{x:.28,y:.10,z:.12,stride:.24,lift:.16,hx:.60,hy:.84,hz:.34,swing:.22,rate:1.6,f4:{fx:.32,fy:.10,fz:-.24,fs:.19,fl:.11,hx:.27,hy:.12,hz:.70,hs:.19,hl:.13,bob:.022}}});return r};
export const denLie=lie;

const up={handR:[-.86,1.42,.30],handRRot:[-1.45,.15,.15],elbowR:[-1,-.8,-.2]};
export const smile={jaw:[.10],browL:[0,0,.12],browR:[0,0,-.12],browLY:.018,browRY:.018,lid:.06,lidLow:.34};
export const calm={jaw:[-.13],browL:[0,0,.10],browR:[0,0,-.10],browLY:.0,browRY:.0,lid:.24,lidLow:.1};
export const wave1={...sit,...smile,...up,chest:[.02,0,.06],head:[-.04,.05,-.16]};
export const wave2={handR:[-1.02,1.34,.30],handRRot:[-1.45,.15,.65],head:[-.02,.05,-.08],chest:[.02,0,.02]};
export const pot={...sit,...calm,handL:[.27,.44,.70],handLRot:[-.1,-1.1,0],handR:[-.30,.48,.72],handRRot:[-.1,1.1,0],elbowL:[1,-.1,-.3],elbowR:[-1,-.1,-.3],spine:[.12,0,0],chest:[.12,0,0],neck:[.22,0,0],head:[.22,0,0],look:[0,-.18]};
export const dip={...pot,handR:[-.05,.66,.70],handRRot:[1.15,.35,0],elbowR:[-1,.55,-.2],chest:[.20,0,.05],head:[.32,0,.08],lid:.12,browLY:.012,browRY:.012};
export const lick={...pot,handR:[-.13,1.36,.62],handRRot:[-.75,.95,0],elbowR:[-1,-.55,0],spine:[.02,0,0],chest:[.02,0,-.03],neck:[.08,0,0],head:[.06,-.10,-.12],jaw:[.22],lid:.82,lidLow:.5,browLY:.02,browRY:.02,look:[0,0]};
export const yum={...pot,handR:[-.40,.66,.62],handRRot:[0,.8,0],...smile,jaw:[-.10],lid:.88,lidLow:.6,head:[-.10,.06,.14],neck:[.02,0,0],chest:[.02,0,.04],look:[0,0]};
export const yawn={...sit,jaw:[.62],lid:1,lidLow:.4,browL:[0,0,-.10],browR:[0,0,.10],browLY:.03,browRY:.03,head:[-.42,.06,.08],neck:[-.10,0,0],chest:[-.14,0,0],spine:[-.06,0,0],handR:[-.20,1.40,.62],handRRot:[-1.0,1.05,0],elbowR:[-1,-.3,.1],handL:[1.02,1.40,.10],handLRot:[-1.4,-.2,-.4],elbowL:[.7,-.5,-.6],earL:[.2,0,-.2],earR:[.2,0,.2]};
export const crouch={...lie,root:[0,-.02,-.30],hips:[.70,0,0],spine:[.12,0,0],chest:[.10,0,0],neck:[.1,0,0],head:[-.75,.1,0],handL:[.36,.12,.95],handR:[-.36,.12,.95],elbowL:[1,.3,-.5],elbowR:[-1,.3,-.5],lid:.5};

export const make=async(base,n=72000)=>{const meta=await fetch(base+'bear.json').then(r=>r.json());return bearRig(await loadCharacter(base+'bear.glb',{meta,fur:{count:n,len:.095,width:.0125}}),sit)};
// what the bear can do when it is a guest in somebody else's home (see guest.js)
const gig=n=>[...Array(n)].flatMap((_,i)=>[[i*.24,{...sit,...smile,jaw:[.26],lid:.75,lidLow:.6,chest:[-.06+(i%2)*.10,0,0],head:[-.12+(i%2)*.10,.08*(i%2?1:-1),.05],handL:[.46,.62,.60],handR:[-.46,.62,.60],handLRot:[0,-1,0],handRRot:[0,1,0]}]]);
export const act={walk:stand,height:1.75,rest:{...sit,...calm},greet:[[0,wave1],[.45,wave2],[.8,wave1],[1.15,wave2],[1.5,wave1]],laugh:[...gig(5),[1.5,{...sit,...calm}]],sleepy:[[0,{...sit,lid:.55,head:[.08,0,.06]}],[.8,yawn],[3.0,{...sit,lid:.7,jaw:[-.10],head:[.12,0,.10]}],[4,crouch],[5.4,lie]],night:[[0,{...lie,lid:.55}],[1.4,asleep]],helmet:.62};
