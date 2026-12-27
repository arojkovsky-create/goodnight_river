// The golden carp: slower, heavier, whiskered. Forward is +Z, left fin is +X.
import {loadFish,FishRig} from './aquafish.js';
export const make=async base=>new FishRig(await loadFish(base,'carp',{scales:20,irid:.16,rimS:.7,rough:.27,lid:0xf58a1c,lash:0x6a3510,eye:{c1:0xffc24a,c2:0xa85a10,ring:0x3a1a06,iris:.84,pupil:.50},finA:.78,flow:.022,finGlow:.42}),{f:.6});
export const calm={sw:.30,f:.6,flap:.35,ff:.55,jaw:[-.11],head:[0,0,0],lid:.20,lidLow:.10,finL:[.05,.1,0],finR:[.05,.1,0],arch:0,bend:0,puff:0,browL:[0,0,0],browR:[0,0,0]};
export const smile={jaw:[.12],lid:.16,lidLow:.45};
export const wave1={...smile,finL:[1.0,-.5,.2],head:[-.04,.04,.10],flap:.15};
export const wave2={finL:[.2,-.4,-.1],head:[-.04,.04,.02]};
export const peer={jaw:[.02],lid:.02,lidLow:.0,head:[.14,.05,.10],arch:.10,sw:.18};
export const yawn={jaw:[.50],lid:1,lidLow:.4,arch:-.28,head:[-.18,0,0],finL:[.8,-.3,0],finR:[.8,-.3,0],flap:.1,puff:.08,sw:.12};
export const drowsy={jaw:[-.02],lid:.66,lidLow:.2,sw:.18,f:.4,flap:.2,ff:.35,arch:.05,head:[.08,0,.03]};
export const asleep={jaw:[-.11],lid:1,lidLow:.5,sw:.08,f:.22,flap:.06,ff:.22,arch:.06,bend:.12,head:[.06,.03,.03],finL:[-.35,.35,0],finR:[-.35,.35,0]};
