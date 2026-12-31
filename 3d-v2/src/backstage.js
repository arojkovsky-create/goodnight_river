// Homes are built behind the scenes while the child is already in the menu or at the river: the picture in front never waits for them.
import * as T from 'three/webgpu';import {pass} from 'three/tsl';import {rim} from './character.js';import {S} from './sky.js';import {HOMES} from './valley.js';import {HOME,ANIMAL} from './homes.js';import {winterize} from './winter.js';import {packScene,slim} from './pack.js';import {prefer} from './files.js';import {prepareMenu} from './menuscene.js';import {prepareTent} from './tentscene.js';import {setLights} from './hero.js';
const tick=()=>new Promise(r=>setTimeout(r));
// moon, night, snow and rim light are shared by all places: this remembers them and gives back a function that restores them
export const keepLook=()=>{const L=[...Object.values(S),...Object.values(rim)].filter(u=>u!=S.t&&u?.isUniformNode).map(u=>[u,u.value?.clone?u.value.clone():u.value]);return()=>{for(const[u,v]of L)if(v?.clone)u.value.copy(v);else u.value=v}};
// each place keeps its own scene, camera, touches and clockwork, and only one of them is alive
export const stage=()=>({scene:new T.Scene,upd:[],taps:[],view:null,cur:null,vel:null,minFov:20,on:{},stiff:1.5,dim:{v:1,g:1,k:1.2},miss:null});
const OWN=new Set(['scene','upd','taps','view','cur','vel','minFov','on','stiff','dim','miss']);
export class Backstage{
  constructor(game){this.game=game;this.want=null;this.jobs=[];this.doors=new Map;this.fail={};let w=new URLSearchParams(location.search).get('child');try{w||=localStorage.getItem('river.child')}catch(e){}this.who=w=='eva'?'eva':'matvey'}
  // Two evenings, one place in memory: when the other child is chosen, the homes of the first one make room. Before that the homes are built for the child who played last
  cast(who){who=who=='eva'?'eva':'matvey';try{localStorage.setItem('river.child',who)}catch(e){}if(who==this.who)return;this.who=who;const G=this.game,R=G.rooms||{};G.rooms={};this.fail={};this.done=false;for(const id in R)this.drop(R[id]);G.windows?.();if(!G.app.manual)this.run()}
  // everything of a home leaves the graphics card, except pictures that other places still show
  drop(st){const G=this.game,pics=(s,f)=>s.traverse(o=>{for(const m of[].concat(o.material||[]))for(const k in m){const v=m[k];if(v?.isTexture)f(v);else if(v?.isNode)v.traverse(n=>{if(n.value?.isTexture)f(n.value,n)})}}),keep=new Set;for(const s of[G.map,...Object.values(G.rooms||{})])if(s&&s!=st)pics(s.scene,t=>keep.add(t));const T_=new Set;pics(st.scene,(t,n)=>{if(!keep.has(t))T_.add(n?.isTextureNode&&n.dispose&&n._reflectorBaseNode?n:t)});st.scene.traverse(o=>{if(!o.isMesh&&!o.isPoints&&!o.isLine)return;o.geometry?.dispose();for(const m of[].concat(o.material||[]))m.dispose();if(o.isInstancedMesh)o.dispose();o.skeleton?.dispose()});for(const t of T_)t.dispose();st.upd.length=st.taps.length=0;st.scene.clear();st.room=null}
  // the app as one home sees it: the real one while the child is inside, its own quiet corner before that
  face(st){const app=this.game.app,here=()=>this.game.st==st;return new Proxy(app,{get:(t,k,me)=>k=='fit'&&!here()?()=>{}:OWN.has(k)&&!here()?st[k]:Reflect.get(t,k,k in t&&typeof t[k]=='function'?t:me),set:(t,k,v)=>{(OWN.has(k)&&!here()?st:t)[k]=v;return true}})}
  // what is on the screen keeps its own light while a home is being built: every picture and every touch goes through here
  live(f){if(!this.front||this.inside)return f();this.inside=true;const mine=keepLook();this.front();try{return f()}finally{this.front=keepLook();mine();this.inside=false}}
  // shaders of a scene for exactly the picture that the screen will show: same formats, same nesting. Hidden things too, so that nothing is prepared in the middle of the game
  compile(scene,{hidden=true,tell}={}){const r=this.game.app.r;const p=this.pass||=(()=>{const p=pass(scene,this.game.app.cam,{samples:4});p.getTextureNode('output');p.renderTarget.storeMultisampledColorBuffer=p.renderTarget.storeMultisampledDepthBuffer=false;p.setResolutionScale(.12);return p})();p.scene=scene;const back=hidden?this.open(scene):()=>{};const d=r._callDepth,ca=r.compileAsync;if(tell)r.compileAsync=(s,c)=>ca.call(r,s,c,null,tell);r._callDepth=1;try{return p.compileAsync(r)}finally{r._callDepth=d;if(tell)delete r.compileAsync;back()}}
  open(scene){const H=[],lamps=o=>{let l=false;o.traverse(x=>{if(x.isLight)l=true});return l};scene.traverse(o=>{if(o.isLight||o.isCamera)return;H.push([o,o.visible,o.frustumCulled]);if(!o.visible&&!lamps(o))o.visible=true;o.frustumCulled=false});return()=>{for(const[o,v,f]of H){o.visible=v;o.frustumCulled=f}}}
  // draws the scene once into a small hidden picture: buffers, textures and shadows are on the graphics card afterwards
  async draw(scene){const r=this.game.app.r,rt=r.getRenderTarget(),d=r._callDepth,back=this.open(scene);r.setRenderTarget(this.pass.renderTarget);r._callDepth=0;try{r.render(scene,this.game.app.cam)}finally{r._callDepth=d;r.setRenderTarget(rt);back();for(const[l]of this.game.st?.lamps||[])l.shadow.needsUpdate=true}await r.backend.device?.queue.onSubmittedWorkDone()}
  async build(id){const G=this.game,q=HOME[id],st=stage(),a=st.app=this.face(st);st.id=id;st.child=this.who;const who=st.who=G.guestOf(id);this.front=keepLook();S.rain.value=S.gust.value=0;S.winter.value=0;
    try{const fn=await q.scene(),A=who&&await ANIMAL[who]();const cur=st.room=await fn(a,G.base,n=>{if(G.st==st)G.snd(n)},who?{guest:{id:who,home:id,make:A.make,act:A.act}}:{});st.upd.push((t,dt)=>{G.lullaby(st);G.toBed(st,dt)});if(q.winter){const w=st.snow=winterize(st.scene,q.winter);st.upd.push(t=>w.on&&w.update(t))}await tick();
      for(const u of st.upd)u(a.t,.016);if(G.dress)try{st.ny=await G.dress(id,st,a)}catch(e){console.error('new year home',id,e)}
      st.look=keepLook();st.cam={p:st.view.p.toArray(),l:st.view.l.toArray(),w:st.view.w,hh:st.view.hh,stiff:st.stiff};packScene(st.scene);await tick();await this.compile(st.scene);await this.draw(st.scene);slim(st.scene);if(st.child==this.who)(G.rooms||={})[id]=st;else this.drop(st)}
    finally{const f=this.front;this.front=null;f()}return st}
  ready(id){return!!this.game.rooms?.[id]}
  // the door the child is walking to comes first
  need(id){if(this.ready(id))return Promise.resolve();this.want=id;const w=this.game.guestOf(id);prefer(w?[...HOME[id].files,w]:HOME[id].files);return new Promise((ok,no)=>{const L=this.doors.get(id)||[];L.push([ok,no]);this.doors.set(id,L);if(!this.going)this.run()})}
  // the menu and nothing else: this is all the child waits for
  async first(winter,tell){const G=this.game,m=await prepareMenu(G);m.open({winter});G.app.frame(.016);if(G.ny?.active)G.ny.G.visible=false;packScene(G.map.scene);await this.compile(G.map.scene,{hidden:false,tell:e=>tell?.(e.loaded/e.total)})}
  // New Year decorations come a moment later than the menu: the fir and the garlands light up when they are ready
  async trim(){const G=this.game,g=G.ny?.G;if(!g||g.visible||!G.ny.active)return;g.visible=true;let p;try{p=this.compile(G.map.scene,{hidden:false})}finally{g.visible=false}await p.catch(e=>console.error('new year',e));if(G.ny?.active)g.visible=true}
  // everything else, one thing after another. onHome(id) is called when a door can be opened
  async run(){if(this.going)return this.going;const G=this.game;G.app.steady=true;return this.going=(async()=>{const one=async id=>{try{await this.build(id);if(!this.ready(id))return;for(const[ok]of this.doors.get(id)||[])ok();this.onHome?.(id)}catch(e){console.error('home',id,e);this.fail[id]=(this.fail[id]||0)+1;for(const[,no]of this.doors.get(id)||[])no(e)}this.doors.delete(id);if(this.want==id)this.want=null};
      if(!this.map){this.map=true;await this.trim();await this.compile(G.map.scene)}
      for(;;){const id=this.want||HOMES.find(h=>!this.ready(h)&&!((this.fail[h]||0)>1));if(id)await one(id);else break;await tick()}
      if(!this.done){this.done=true;await this.tent().catch(e=>console.error('tent',e));if(!G.app.manual)slim(G.map.scene)}})().finally(()=>{this.going=null;G.app.steady=false})}
  // the tent of this evening's child, long before it is time to sleep
  async tent(){const G=this.game;if(!G.on||G.tents?.[G.hero.slice(0,3)])return;const t=await prepareTent(G),ch=t.g.ch,v=t.group.visible;packScene(t.group);t.group.visible=true;setLights(ch,t.lights);let p;try{p=this.compile(G.map.scene,{hidden:false})}finally{t.group.visible=v;setLights(ch,G.menu&&!G.on?G.menu.lights:G.valley.heroLights)}await p}
}
