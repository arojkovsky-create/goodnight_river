// The hedgehog's home under the oak: set, moss, lantern, fireflies, night.
import * as T from 'three/webgpu';import {loadHome,moss,lampFlame,fireflies} from './homekit.js';import {makeSky,S} from './sky.js';
export async function loadBurrow(app,base){
  S.night.value=1;S.moon.value.set(-.46,.21,-.86).normalize();
  const l=(await fetch(base+'burrow.json').then(r=>r.json())).lantern,s=1.12;
  const h=await loadHome(base,{file:'burrow.bin',lamp:{p:[l[0],l[1]+.17*s,l[2]],col:0xffc286,power:8.5,dist:8,near:.17},dry:[[.05,.3,.0],[2.15,2.15,2.35]],coolGain:2.6,warmGain:3.4,amb:[.040,.040,.075],back:[0x86a6ff,5,7,1.4],backP:[-1.7,2.1,1.2],key:2.6,keyP:[1.2,2.2,4.5]});
  const U=h.U,sky=makeSky(app);h.lbase=new T.Vector3(...l);h.flame=lampFlame(U,new T.Vector3(l[0],l[1]+.108*s,l[2]),1.12*1.25);h.group.add(moss(h,h.m.soil,58000,.070,1,{width:.0135}),moss(h,h.m.bark,36000,.048,2),moss(h,h.m.stone,10000,.060,3),h.flame,fireflies(U));
  const up=h.update;h.update=(t,dt)=>{up(t,dt);sky.update(t)};app.scene.add(h.group);return h}
