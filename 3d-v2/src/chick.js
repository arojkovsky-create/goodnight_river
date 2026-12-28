// duckling and storkling: one rig, two coats
import {BirdRig,birdSoft,loadBird} from './birds.js';import * as T from 'three/webgpu';
export const stand={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],headP:[0,.40,.10],headR:[0,0,0],head:[0,0,0],neckBend:[0,0,0],nape:[0,-1,-.1],neckLen:[1],jaw:[.02],wL:[0,0],wR:[0,0],tail:[0,0,0],
 footL:[.075,.022,-.015],footR:[-.075,.022,-.015],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[0,0,-1],kneeR:[0,0,-1],lid:0,lidLow:.05,lidTilt:-.36,look:[0,0]};
export const sit={...stand,root:[0,-.055,0],headP:[0,.385,.10],footL:[.075,.02,.03],footR:[-.075,.02,.03]};
export const cheep={jaw:[.45],headR:[-.28,0,0]};
export const flutter={wL:[.9,0],wR:[.9,0]};
export const asleep={...sit,headP:[.0,.265,.125],headR:[.30,.35,.22],lid:1,lidLow:.6,jaw:[0]};
export const loadChick=(url,meta,o={})=>{const S=/storkling/.test(url);return loadBird(url,{meta,fur:{count:o.fur||15000,len:.046,width:.0062,lift:.75},eye:{iris:.97,pupil:.62,c1:0x4a2a18,c2:0x1c0e08,ring:0x0c0605},lid:S?0xb8aca6:0xf0a63e,lash:0x3a2418,softBill:1,eyeYaw:.72,eyeK:.35})};
export const loadDuckling=loadChick,loadStorkling=loadChick;
export const chickRig=(ch,base=stand)=>{const g=new BirdRig(ch,base,{...birdSoft,wL:[14,.5],wR:[14,.5],headP:[9,.6],headR:[10,.6],root:[7,.6]},{home:new T.Vector3(...stand.headP),follow:.8});g.flut=0;
  g.layers.push((r,a,t)=>{const f=r.flut*(.5+.5*Math.sin(t*46));for(const [S,s] of[['L',1],['R',-1]]){const x=r.g('w'+S),b=ch.B['wing'+S];b.rotation.set(0,0,s*(x[0]*.9+f*.9),'YXZ');}});return g};
