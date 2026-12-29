import {BirdRig,birdSoft,loadBird} from './birds.js';
import * as T from 'three/webgpu';
const W='#f8f2e6',W2='#ebe2d2';
export const wing={body:{c:[0,.395,-.12],r:[.315,.248,.46],rx:-4},arm:[[.20,.56,.10],[.44,.63,.02],[.68,.66,.10],[.88,.63,.05]],rows:[
 {n:8,u:[-.48,-.36],v:[26,74],h:.002,top:1,col:[W2,'#ddd2c0'],len:[.30,.33],wid:.082,s:[.62,1],fan:[.35,1.25],k:.02,conv:.6,tilt:.34},
 {n:12,u:[-.34,.04],v:[16,108],h:.007,top:1,col:[W,W2],len:[.29,.25],wid:.095,s:[.04,.66],fan:[0,.3],k:.05,conv:.5,tilt:.14},
 {n:12,u:[-.06,.26],v:[14,110],h:.014,top:1,col:[W,W2],len:[.21,.17],wid:.100,s:[.02,.92],fan:[0,.75],k:.03,by:.010,tilt:.05,conv:.3,jit:.8,uj:.05},
 {n:12,u:[.12,.40],v:[16,108],h:.018,top:1,col:W,len:.165,wid:.092,s:[0,.94],fan:[0,.8],k:.005,by:.018,jit:1,uj:.09,press:.16},
 {n:11,u:[.28,.54],v:[20,104],h:.018,top:1,col:W,len:.135,wid:.080,s:[0,.96],fan:[0,.8],k:-.02,by:.022,jit:1,uj:.09,press:.16},
 {n:10,u:[.44,.66],v:[28,98],h:.010,top:1,col:W,len:.115,wid:.066,s:[0,.95],fan:[0,.8],k:-.045,by:.008,jit:1,uj:.09,press:.2},
 {n:11,under:1,u:[-.1,.3],v:[24,104],h:-.004,col:[W,W2],len:[.21,.17],wid:.09,s:[.02,.94],fan:[0,.75],k:.02,h2:.001},{n:10,under:1,u:[0,.4],v:[24,104],h:-.004,col:W,len:.15,wid:.085,s:[.02,.95],fan:[0,.8],k:-.02,h2:.005}]};
export const tail={rows:[{n:9,w:.065,y:.045,z:-.05,up:.62,len:.22,wid:.075,spread:[.28,.75],col:W2,droop:.25},{n:7,w:.06,y:.075,z:-.02,up:.72,len:.16,wid:.072,spread:[.3,.75],col:W,droop:.25}]};
export const stand={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],headP:[0,.92,.278],headR:[.02,0,0],head:[0,0,0],neckBend:[0,0,0],nape:[0,-1,-.05],neckLen:[1],jaw:[.02],
 wingL:[0,0,0,0],wingR:[0,0,0,0],fan:[0],tail:[0,0,0],footL:[.155,.045,-.045],footR:[-.155,.045,-.045],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[0,0,-1],kneeR:[0,0,-1],lid:.0,lidLow:.05,lidTilt:-.20,look:[0,0]};
export const sit={...stand,root:[0,-.16,0],footL:[.15,.06,.02],footR:[-.15,.06,.02],headP:[0,.85,.28]};
export const openW={wingL:[1,.42,-.9,0],wingR:[1,.42,-.9,0],fan:[1],chest:[-.22,0,0]};
export const quack={jaw:[.34],headR:[-.18,0,0]};
export const asleep={...sit,headP:[.05,.585,.06],headR:[.42,2.75,0],neckBend:[0,.1,.4],nape:[0,-1,.4],neckLen:[.8],wingL:[0,0,0,.10],lid:1,lidLow:.6,jaw:[0]};
export const loadDuck=(url,meta,o={})=>loadBird(url,{meta,fur:{count:o.fur||42000,len:.070,width:.018,lift:.22},eye:{iris:.95,pupil:.60,c1:0x5a3218,c2:0x26130a,ring:0x0c0605},lid:0xf3e6d4,lash:0x3a2418,softBill:1,eyeYaw:.80,eyeK:.38,wing,tail});
export const duckRig=(ch,base=stand)=>new BirdRig(ch,base,birdSoft,{home:new T.Vector3(...stand.headP),follow:.5});

const J=(b,n)=>fetch(b+n+'.json').then(r=>r.json());
export const make=async(base,n)=>duckRig(await loadDuck(base+'duck.glb',await J(base,'duck'),{fur:n?n*.6|0:0}));
const flap=(t,on)=>[t,r=>{r.flapHz=3.2;r.flapAmp=on}],q=t=>[[t,{jaw:[.36],headR:[-.16,0,0],headP:[0,.95,.30]}],[t+.22,{jaw:[.04],headR:[0,0,0],headP:stand.headP}]],wag=(t,n=4)=>[...Array(n)].map((_,i)=>[t+i*.16,{tail:[0,i%2?.45:-.45,0]}]).concat([[t+n*.16,{tail:[0,0,0]}]]);
export const act={walk:stand,wings:openW,height:1.22,rest:stand,greet:[...q(0),...q(.42),[1.0,openW],flap(1.1,.45),flap(2.3,0),[2.4,stand],...wag(2.8,6),...q(3.9)],
  laugh:[...q(0),...q(.34),...q(.68),...wag(.2,8),[1.6,stand]],
  sleepy:[[0,{lid:.5,headR:[.2,0,.08]}],[.8,{jaw:[.42],lid:1,headP:[0,.98,.20],headR:[-.45,0,0],chest:[-.12,0,0]}],[2.4,{...stand,lid:.6}],[3.2,{...sit,lid:.6}]],
  night:[[0,{lid:.75}],[.7,{headP:[.12,.78,.20],headR:[.25,1.4,0],neckLen:[.9]}],[1.7,{...asleep,headP:[.06,.66,.36],headR:[.62,.42,.12],neckBend:[0,0,0],nape:[0,-1,-.2],neckLen:[.85]}]],helmet:.36,helmetAt:[0,.10,.08]};
