import {BirdRig,birdSoft,loadBird} from './birds.js';
import * as T from 'three/webgpu';
const W='#f6f1e6',W2='#e9e1d2',K='#1b1a22',K2='#2b2a36';
export const wing={body:{c:[0,1.055,-.13],r:[.232,.222,.44],rx:-20},arm:[[.15,1.20,.09],[.42,1.27,.0],[.74,1.30,.10],[1.02,1.27,.05]],rows:[
 {n:9,u:[-.50,-.30],v:[22,92],h:.002,top:1,col:[K,K2],len:[.46,.50],wid:.080,s:[.62,1],fan:[.35,1.30],k:.02,sp:1.1,conv:.55,tilt:.06},
 {n:13,u:[-.30,.16],v:[8,116],h:.007,top:1,col:[K,K2],len:[.36,.31],wid:.088,s:[.04,.66],fan:[.0,.30],k:.05,sp:1.1,conv:.5,tilt:.02},
 {n:13,u:[.06,.34],v:[6,116],h:.014,top:1,col:[W,W2],len:[.21,.17],wid:.092,s:[.02,.92],fan:[.0,.75],k:.035,by:.010,conv:.3},
 {n:13,u:[.22,.46],v:[6,114],h:.018,top:1,col:[W,W2],len:.165,wid:.086,s:[.0,.94],fan:[.0,.8],k:.015,by:.018,jit:.9,uj:.05},
 {n:12,u:[.38,.60],v:[8,112],h:.019,top:1,col:W,len:.140,wid:.078,s:[.0,.96],fan:[0,.8],k:-.01,by:.024,jit:.9,uj:.05},
 {n:12,u:[.52,.72],v:[12,108],h:.016,top:1,col:W,len:.115,wid:.068,s:[0,.95],fan:[0,.8],k:-.035,by:.022,jit:1,uj:.06,press:.16},
 {n:11,u:[.64,.82],v:[18,102],h:.009,top:1,col:W,len:.10,wid:.058,s:[0,.95],fan:[0,.8],k:-.055,by:.008,jit:1,uj:.06,press:.2},
 {n:12,under:1,u:[-.1,.3],v:[20,108],h:-.004,col:[W,W2],len:[.24,.2],wid:.09,s:[.02,.94],fan:[0,.75],k:.02,h2:.001},{n:11,under:1,u:[0,.4],v:[20,108],h:-.004,col:W,len:.17,wid:.085,s:[.02,.95],fan:[0,.8],k:-.02,h2:.005},{n:11,under:1,u:[.1,.5],v:[20,108],h:-.004,col:W,len:.13,wid:.08,s:[0,.96],fan:[0,.8],k:-.05,h2:.004}]};
export const tail={rows:[{n:9,w:.055,y:.0,z:-.06,up:-.12,len:.27,wid:.075,spread:[.16,.62],col:W2},{n:7,w:.055,y:.022,z:-.02,up:-.06,len:.19,wid:.075,spread:[.2,.6],col:W}]};
export const stand={root:[0,0,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[0,0,0],headP:[0,1.765,.292],headR:[.10,0,0],head:[0,0,0],neckBend:[0,0,0],nape:[0,-1,-.12],neckLen:[1],jaw:[0],
 wingL:[0,0,0,0],wingR:[0,0,0,0],fan:[0],tail:[0,0,0],footL:[.105,.06,-.03],footR:[-.105,.06,-.03],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[0,0,-1],kneeR:[0,0,-1],toesL:[0],toesR:[0],lid:.10,lidLow:.1,lidTilt:0,look:[0,0]};
export const oneLeg={root:[-.06,0,0],rootRot:[0,0,-.03],footL:[.045,.66,.02],footLRot:[1.15,0,0],toesL:[.9],footR:[-.075,.06,-.02]};
// clatter: head thrown right back, bill open and shut like castanets
export const throwBack={chest:[-.16,0,0],headP:[0,1.62,-.10],headR:[-1.75,0,0],neckBend:[0,.2,.9],nape:[0,-.75,.6],lid:.72,lidLow:.4,fan:[.8]};
export const openW={wingL:[1,.38,-.95,0],wingR:[1,.38,-.95,0],fan:[1],chest:[-.08,0,0]};
export const bow={chest:[.42,0,0],spine:[.12,0,0],hips:[.10,0,0],headP:[0,1.02,.78],headR:[.62,0,0],neckBend:[0,-.3,.5],nape:[0,-.4,-.8],lid:.25};
export const asleep={...stand,...oneLeg,chest:[.03,0,0],headP:[.045,1.435,.075],headR:[.62,2.88,.0],neckBend:[0,.1,.5],nape:[0,-1,.5],neckLen:[.72],wingL:[.0,0,0,.10],lid:1,lidLow:.6,jaw:[0]};
export const loadStork=(url,meta,o={})=>loadBird(url,{meta,fur:{count:o.fur||42000,len:.074,width:.017,lift:.20},eye:{iris:.90,pupil:.56,c1:0x4a2a16,c2:0x1d0f0a,ring:0x0c0605},lid:0x3a2c2e,lash:0x120c0e,eyeYaw:.92,eyeK:.45,wing,tail});
export const storkRig=(ch,base=stand)=>new BirdRig(ch,base,birdSoft,{home:new T.Vector3(...stand.headP),follow:.4,tip:[0,-.043,.665]});

const J=(b,n)=>fetch(b+n+'.json').then(r=>r.json());
export const make=async(base,n)=>{const g=storkRig(await loadStork(base+'stork.glb',await J(base,'stork'),{fur:n?n*.6|0:0}));let k=0;g.clat=0;g.layers.push((r,a,t)=>{k+=(r.clat-k)*.3;if(k>.02)a.jaw=[k*(.5+.5*Math.sign(Math.sin(t*62)))*.24,0,0]});return g};
const flap=(t,on)=>[t,r=>{r.flapHz=1.4;r.flapAmp=on}],cl=(t,on)=>[t,r=>{r.clat=on}];
export const act={walk:stand,wings:openW,height:1.95,rest:stand,greet:[[0,{...openW,headP:[0,1.80,.22]}],flap(.3,.40),flap(1.9,0),[2,{...stand,...throwBack}],cl(2.6,1),[3.2,{headP:[0,1.70,.36],headR:[-.1,0,0],neckBend:[0,0,0],nape:stand.nape,lid:.1}],cl(4.0,0),[4.1,stand]],
  laugh:[[0,{headP:[0,1.72,.12],headR:[-.55,0,.12],wingL:[.35,.2,-.3,0],wingR:[.35,.2,-.3,0],lid:.6}],cl(.15,.8),cl(1.1,0),[1.1,stand]],
  sleepy:[[0,{lid:.5,headR:[.25,0,.08]}],[.8,{jaw:[.30],lid:1,headP:[0,1.80,.16],headR:[-.6,0,0],chest:[-.1,0,0],wingL:[.3,.25,-.4,0],wingR:[.3,.25,-.4,0]}],[2.5,{...stand,lid:.55}],[3.3,{...stand,...oneLeg,lid:.6,headR:[.3,0,.05]}]],
  night:[[0,{lid:.75}],[.7,{headP:[.06,1.62,.24],headR:[.45,.5,0],neckLen:[.86],wingL:[0,0,0,.16]}],[1.8,{...asleep,headP:[.04,1.46,.30],headR:[1.05,.55,.10],neckBend:[0,.1,.4],nape:[0,-1,.1]}]],helmet:.42,helmetAt:[0,.05,.14]};
