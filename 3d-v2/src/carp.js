// The golden carp: slower, heavier, whiskered. Forward is +Z, left fin is +X.
import {loadFish,FishRig,swimBase} from './aquafish.js';
export const make=async base=>new FishRig(await loadFish(base,'carp',{scales:20,irid:.06,glow:.34,rimS:.7,rough:.27,lid:0xf58a1c,lash:0x6a3510,eye:{c1:0xffc24a,c2:0xa85a10,ring:0x3a1a06,iris:.84,pupil:.50},finA:.78,flow:.022,finGlow:.42}),{f:.6});
export const calm={sw:.30,f:.6,flap:.35,ff:.55,jaw:[-.11],head:[0,0,0],lid:.20,lidLow:.10,finL:[.05,.1,0],finR:[.05,.1,0],arch:0,bend:0,puff:0,browL:[0,0,0],browR:[0,0,0]};
export const smile={jaw:[.12],lid:.16,lidLow:.45};
export const wave1={...smile,finL:[1.0,-.5,.2],head:[-.04,.04,.10],flap:.15};
export const wave2={finL:[.2,-.4,-.1],head:[-.04,.04,.02]};
export const peer={jaw:[.02],lid:.02,lidLow:.0,head:[.14,.05,.10],arch:.10,sw:.18};
export const yawn={jaw:[.50],lid:1,lidLow:.4,arch:-.28,head:[-.18,0,0],finL:[.8,-.3,0],finR:[.8,-.3,0],flap:.1,puff:.08,sw:.12};
export const drowsy={jaw:[-.02],lid:.66,lidLow:.2,sw:.18,f:.4,flap:.2,ff:.35,arch:.05,head:[.08,0,.03]};
export const asleep={jaw:[-.11],lid:1,lidLow:.5,sw:.08,f:.22,flap:.06,ff:.22,arch:.06,bend:.12,head:[.06,.03,.03],finL:[-.35,.35,0],finR:[-.35,.35,0]};

// as a guest in somebody else's home (guest.js); inside a water bubble on land
export const act={height:1.0,swims:true,pod:.92,centre:0,rest:{...swimBase,...calm,pos:[0,0,0],rot:[0,-.55,0]},greet:[[0,{...calm,...smile,sw:.8,f:1.3,flap:.9,ff:1.8,rot:[0,-.2,0]}],[.5,wave1],[.9,wave2],[1.25,wave1],[1.6,wave2],[1.95,wave1]],
  laugh:[[0,{...calm,...smile,sw:.8,f:1.3,flap:.9,ff:1.8,rot:[0,.2,.3]}],[.3,{rot:[0,.9,-.3]}],[.7,{rot:[-.2,2.6,.2]}],[1.2,{rot:[0,4.4,0]}],[1.8,{rot:[0,5.73,0]}],[2.6,{...calm,...smile}],[3.1,g=>{for(const q of[g.goal,g.x])q.rot[1]-=2*Math.PI}]],
  sleepy:[[0,{...calm,...drowsy}],[.9,yawn],[2.8,{...calm,...drowsy}],[3.6,{...drowsy,pos:[0,-.10,0],rot:[.05,-.7,.08]}]],night:[[0,{lid:.8}],[1.2,{...asleep,pos:[0,-.16,0],rot:[.05,-.8,.16]}]]};
