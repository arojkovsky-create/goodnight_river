// The rainbow fish: poses. Forward is +Z, left fin is +X.
import {loadFish,FishRig,swimBase} from './aquafish.js';
export const make=async base=>new FishRig(await loadFish(base,'fish',{scales:28,irid:.55,lid:0xff8a6a,lash:0x5a1f3a,eye:{c1:0x5ad8e8,c2:0x1a5cb0,ring:0x14244a,iris:.86,pupil:.52},finA:.70,flow:.034}));
export const calm={sw:.35,f:.8,flap:.35,ff:.8,jaw:[-.11],head:[0,0,0],lid:.12,lidLow:.05,finL:[.05,.1,0],finR:[.05,.1,0],arch:0,bend:0,puff:0,browL:[0,0,0],browR:[0,0,0]};
export const smile={jaw:[.10],lid:.10,lidLow:.45};
export const wave1={...smile,finL:[1.05,-.5,.2],head:[-.05,.05,.14],flap:.15};
export const wave2={finL:[.25,-.4,-.1],head:[-.05,.05,.04]};
export const joy={...smile,sw:.8,f:1.6,flap:1,ff:2.2,arch:-.15};
export const yawn={jaw:[.55],lid:1,lidLow:.4,arch:-.35,head:[-.22,0,0],finL:[.9,-.3,0],finR:[.9,-.3,0],flap:.1,puff:.10,sw:.12};
export const drowsy={jaw:[-.02],lid:.62,lidLow:.2,sw:.2,f:.5,flap:.2,ff:.4,arch:.05,head:[.10,0,.05]};
export const asleep={jaw:[-.11],lid:1,lidLow:.5,sw:.10,f:.28,flap:.08,ff:.25,arch:.10,bend:.18,head:[.08,.05,.05],finL:[-.35,.35,0],finR:[-.35,.35,0]};

// as a guest in somebody else's home (guest.js); inside a water bubble on land
export const act={height:1.0,swims:true,pod:.80,centre:0,rest:{...swimBase,...calm,pos:[0,0,0],rot:[0,-.55,0]},greet:[[0,{...joy,rot:[0,-.2,0]}],[.5,wave1],[.9,wave2],[1.25,wave1],[1.6,wave2],[1.95,wave1]],
  laugh:[[0,{...joy,rot:[0,.2,.3]}],[.3,{rot:[0,.9,-.3]}],[.7,{rot:[-.2,2.6,.2]}],[1.2,{rot:[0,4.4,0]}],[1.8,{rot:[0,5.73,0]}],[2.6,{...calm,...smile}],[3.1,g=>{for(const q of[g.goal,g.x])q.rot[1]-=2*Math.PI}]],
  sleepy:[[0,{...calm,...drowsy}],[.9,yawn],[2.8,{...calm,...drowsy}],[3.6,{...drowsy,pos:[0,-.10,0],rot:[.05,-.7,.08]}]],night:[[0,{lid:.8}],[1.2,{...asleep,pos:[0,-.16,0],rot:[.05,-.8,.16]}]]};
