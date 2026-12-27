// The whole evening: valley -> a home -> lights out -> one more star over the river -> the last good night.
import {rim} from './character.js';
import * as T from 'three/webgpu';import {vec3,float,normalView,positionView,normalize,dot,pow,saturate,uniform,sin} from 'three/tsl';import {App,hint} from './app.js';import {S} from './sky.js';import {loadValley,HOMES} from './valley.js';import {mapLife} from './maplife.js';import {Walker} from './walk.js';import {winterize} from './winter.js';import {Sound} from './audio.js';import {HOME,ANIMAL,SWAP} from './homes.js';
const V=(...a)=>new T.Vector3(...a),wait=s=>new Promise(r=>setTimeout(r,s*1000));
const WIDE=[[0,6.0,18],[.4,3.25,-4],11.3,7.0];
// each place keeps its own scene, camera, touches and clockwork, and only one of them is alive
const stage=()=>({scene:new T.Scene,upd:[],taps:[],view:null,cur:null,vel:null,minFov:20});
function starGeo(){const s=new T.Shape;for(let i=0;i<10;i++){const a=i*Math.PI/5+Math.PI/2,r=i%2?.46:1;s[i?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)}s.closePath();const g=new T.ExtrudeGeometry(s,{depth:.10,bevelEnabled:true,bevelSize:.16,bevelThickness:.22,bevelSegments:6});g.center();return g}
// moon, night, snow and rim light are shared by all places: put them back after a visit
const keepLook=()=>{const L=[...Object.values(S),...Object.values(rim)].filter(u=>u!=S.t&&u?.isUniformNode).map(u=>[u,u.value?.clone?u.value.clone():u.value]);return()=>{for(const[u,v]of L)if(v?.clone)u.value.copy(v);else u.value=v}};
export class Game{
  constructor(app,base){this.app=app;this.base=base;this.asleep=new Set;this.sound=new Sound(base+'audio/');this.snd=n=>this.sound.snd(n);this.hero='eva';this.nightG=.10;this.stars=[]}
  use(st){const a=this.app;if(this.st)for(const k of['view','cur','vel','minFov'])this.st[k]=a[k];this.st=st;a.scene=st.scene;a.upd=st.upd;a.taps=st.taps;for(const k of['view','cur','vel','minFov'])a[k]=st[k];a.post.setScene(st.scene);a.cam.near=.1;a.cam.far=700;if(a.cur)a.fit()}
  async init(o={}){await this.sound.init();this.map=stage();this.use(this.map);const v=this.valley=await loadValley(this.app,this.base,{reflect:.5,...o});this.h=hint(this.app.scene);this.life=mapLife(this.app.scene);this.walk=new Walker(v.m.ground);this.app.minFov=20;this.app.look(...WIDE,true);
    this.app.upd.push((t,dt)=>{const k=1-Math.exp(-dt*.35);S.night.value+=(this.nightG-S.night.value)*k;v.update(t,dt);this.h.update(t,dt);this.life.update(t,dt);this.moveHero(dt);this.tick(t,dt)});
    for(const id of HOMES){const q=HOME[id];this.app.taps.push({name:id,r:q.r,at:()=>V(...q.at),do:()=>this.enter(id)})}
    this.app.quality=q=>{v.quality(q);if(this.st!=this.map)this.thin(this.st,q)};
    this.app.miss=ray=>this.splash(ray);return this}
  start({hero='eva',winter=false,cartoon=false}={}){hero={mat:'matyusha',uly:'ulyasha'}[hero]||hero;this.hero=this.sound.hero=hero;this.winter=winter;S.winter.value=winter?1:0;this.app.autoDelay=cartoon?3:16;this.cartoon=cartoon;this.on=true;this.idle=0;this.sound.unlock();this.weather();this.sound.say('intro_'+hero.slice(0,3))}
  weather(){this.sound.ambience(this.winter?'winter':this.asleep.size>=12?'summer_night_everyone_asleep':this.asleep.size>=4?'summer_night':'summer_dusk')}
  next(){return HOMES.find(h=>!this.asleep.has(h))}
  splash(ray){if(this.st!=this.map)return;const p=ray.intersectPlane(new T.Plane(V(0,1,0),0),V());if(!p||p.z<-40)return;const w=this.river(p.z);if(Math.abs(p.x-w[0])<w[1]*.95){this.valley.ripple(p.x,p.z,1);this.snd('water_touch')}else{const q=ray.at(Math.max(1,ray.origin.distanceTo(p)-1.2),V());this.life.dust(q.x,Math.max(q.y,.5),q.z);this.snd('leaves')}}
  // middle and half width of the river at z
  river(z){const K=[[-62,3,1.3],[-44,4,1.3],[-31,1,1.4],[-21.5,-1.3,1.45],[-13.5,1,1.5],[-7,2.3,1.7],[-1.2,.3,2],[4,-1.6,2.7],[9,-2.2,4.1],[15,-2.5,6.2],[24,-2.5,8.5]];for(let i=1;i<K.length;i++)if(z<=K[i][0]){const a=K[i-1],b=K[i],u=(z-a[0])/(b[0]-a[0]);return[a[1]+(b[1]-a[1])*u,a[2]+(b[2]-a[2])*u]}return[-2.5,8]}
  // the child on the map: child = {root, rig, walk(metres, speed), knock(), wave(), yawn()}
  setHero(child,scale=1){if(this.heroG){this.map.scene.remove(this.heroG)}this.child=child;const g=this.heroG=new T.Group;g.scale.setScalar(scale);g.add(child.root);this.map.scene.add(g);child.root.traverse(o=>{if(o.isMesh&&o.material.isMeshStandardNodeMaterial){o.material.lightsNode=this.valley.heroLights;o.material.needsUpdate=true}});this.walk.place('s');this.walk.turn=[0,18]}
  moveHero(dt){const d=this.walk.update(dt);if(!this.heroG)return;this.heroG.position.copy(this.walk.pos);this.heroG.rotation.y=this.walk.dir;this.child.walk?.(d/this.heroG.scale.x,this.walk.v);this.child.update?.(dt)}
  // quiet life of the map
  tick(t,dt){if(!this.on||this.busy)return;this.idle+=dt;if(this.idle>4&&!this.hinted&&this.next()){const q=HOME[this.next()];this.h.show(V(...q.at),q.r*.8);this.hinted=true}if(this.cartoon&&this.idle>5&&this.next())this.enter(this.next())}
  async fade(to,k=2.6){this.app.dim.g=to;this.app.dim.k=k;if(this.app.manual)this.app.dim.v=to;else await wait(2.4/k)}
  async enter(id){if(this.busy||this.st!=this.map)return;this.busy=true;this.h.hide();this.hinted=false;const q=HOME[id],a=this.app,guest=this.hero=='matyusha'?SWAP[id]:null;this.snd('door');a.stiff=1.5;a.look(...q.near,2.6,1.7);
    const mod=(q.scene||HOME.bear.scene)(),gm=guest&&(ANIMAL[guest]||ANIMAL.bear)();const w=this.walk.go(id);if(this.heroG)a.stiff=.8;if(!a.manual){if(this.heroG){await Promise.race([w,wait(6.5)]);this.child?.knock?.();await wait(.9)}else await wait(1.5)}else this.walk.place(id);await this.fade(0);this.load?.(true);
    const st=stage();st.keep=keepLook();st.tex=this.track();this.use(st);a.on={};a.dim.g=0;const n0=S.night.value;try{const fn=await mod,g=gm?await gm:null;this.cur=await fn(a,this.base,this.snd,g?{guest:{id:guest,make:g.make,act:g.act}}:{});if(this.winter&&q.winter){const w=winterize(st.scene,q.winter);st.upd.push(t=>w.update(t))}this.thin(st,a.q);a.frame(.016);if(!a.manual)await a.r.compileAsync(a.scene,a.cam)}catch(e){console.error(e);this.load?.(false);S.night.value=n0;this.use(this.map);this.drop(st);a.look(...WIDE,true);await this.fade(1);this.busy=false;return}
    this.load?.(false);this.sound.ambience(q.amb||'inside_other_homes');let done=false;const leave=async sl=>{if(done)return;done=true;await this.leave(id,st,sl,n0)};a.on={asleep:()=>leave(true),back:()=>leave(false)};a.dim.k=1.6;a.dim.g=1;if(a.manual)a.dim.v=1;this.onRoom?.(true);this.busy=false}
  async leave(id,st,sl,n0){const a=this.app;this.busy=true;this.onRoom?.(false);await this.fade(0,1.8);this.sound.leave();st.keep();S.night.value=n0;S.winter.value=this.winter?1:0;this.use(this.map);a.on={};this.drop(st);const q=HOME[id];a.look(...q.near,2.6,1.7,true);if(sl)this.asleep.add(id);this.nightG=.10+.90*Math.pow(this.asleep.size/12,.85);this.weather();a.dim.k=1.6;a.dim.g=1;if(a.manual)a.dim.v=1;else await wait(.9);
    if(sl){this.valley.setLit(id,false);this.sound.say('sleeps_'+id);this.star(id)}if(!a.manual)await wait(sl?1.6:.2);a.stiff=.9;a.look(...WIDE);this.idle=0;this.busy=false;if(sl&&this.asleep.size>=12)this.finale()}
  // fewer fur blades on slower tablets
  thin(st,q){if(q)st.scene.traverse(m=>{const n=m.geometry?.userData.blades;if(n)m.geometry.setDrawRange(0,Math.floor(m.geometry.index.count*[1,.75,.5][q]/n)*n)})}
  drop(st){st.scene.traverse(m=>{m.geometry?.dispose();for(const x of[].concat(m.material||[]))x.dispose();m.dispose?.()});st.upd.length=st.taps.length=0;this.tex=null;for(const x of st.tex||[])x.dispose()}
  // remembers the pictures a home puts on the graphics card, so that they leave with it
  track(){const f=this.app.r.info;if(!f._c){f._c=f.createTexture;const g=this;f.createTexture=function(x,...r){if(g.tex&&!x.isRenderTargetTexture&&!x.isDepthTexture&&!x.isFramebufferTexture&&x.image?.width>8)g.tex.add(x);return f._c.call(this,x,...r)}}return this.tex=new Set}
  // the little light from the window becomes a star
  star(id,now){this.sg||=starGeo();const n=this.stars.length,M=new T.MeshBasicNodeMaterial({fog:false}),e=uniform(1),ph=n*1.7;const f=saturate(dot(normalView,normalize(vec3(-.3,.5,.8))));M.colorNode=vec3(1.75,1.18,.42).mul(f.mul(.75).add(.42)).mul(sin(S.t.mul(.8).add(ph)).mul(.18).add(1)).mul(e);const m=new T.Mesh(this.sg,M);this.map.scene.add(m);const q=HOME[id],from=V(...q.at),a=(n+.5)/12*2-1,to=V(a*21-3.5+.4*Math.sin(n*5.1)*4,12.6+4.2*Math.cos(a*1.35)+Math.sin(n*2.4)*1.5,-52),c=from.clone().lerp(to,.35).add(V(0,9,6));this.stars.push(m);let u=now?1:0;
    this.map.upd.push((t,dt)=>{u=Math.min(1,u+dt/5.5);const k=u*u*(3-2*u),A=from.clone().lerp(c,k),B=c.clone().lerp(to,k);m.position.lerpVectors(A,B,k);m.scale.setScalar(.13+k*.50);m.rotation.set(0,(1-k)*9+Math.sin(t*.5+ph)*.35,Math.sin(t*.4+ph)*.12)})}
  async finale(){this.busy=true;const a=this.app;this.weather();await this.sound.say('all_asleep_'+this.hero.slice(0,3));a.stiff=.35;a.look([0,5.4,18],[.2,7.5,-30],11.3,6.6);if(!a.manual)await wait(9);this.on_finale?.()}
}
