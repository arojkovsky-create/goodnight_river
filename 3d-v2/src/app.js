// Shared shell: renderer, adaptive resolution, smooth camera, taps, hints. Scenes plug into it.
import * as T from 'three/webgpu';import './pack.js';import {makePost,G} from './post.js';import {uniform,vec3,positionLocal,instanceIndex,hash,float,sin,cos} from 'three/tsl';
// from the richest to the lightest: how thick grass and fur are (0..2), millions of dots in the picture
export const LEVEL=[[0,2.8],[0,2],[1,1.6],[1,1.2],[2,.9],[2,.6]];const keep=k=>{try{return localStorage.getItem(k)}catch(e){return null}};
export class App{
  constructor(){this.scene=new T.Scene;this.cam=new T.PerspectiveCamera(36,1,.1,700);this.cam.layers.enable(1);this.q=0;this.t=0;this.upd=[];this.taps=[];this.ptr=new T.Vector2;this.view={p:new T.Vector3,l:new T.Vector3,w:2.9};this.cur=null;this.stiff=1.5;this.on={};this.G=G;this.dim={v:0,g:1,k:1.2}}
  async init(el,{manual}={}){const q=new URLSearchParams(location.search);const r=this.r=new T.WebGPURenderer({antialias:false,forceWebGL:q.has('gl')});await r.init();r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;this.manual=manual;this.lv=manual?0:Math.max(0,Math.min(5,parseInt(q.get('level')??keep('river.level')??1)||0));el.append(r.domElement);r.domElement.style.cssText='display:block;width:100%;height:100%;touch-action:none';
    this.post=makePost(r,this.scene,this.cam);const rs=()=>{const w=el.clientWidth||innerWidth,h=el.clientHeight||innerHeight,d=this.dpr=manual?1:Math.min(devicePixelRatio||1,1.6,Math.sqrt(LEVEL[this.lv][1]*1e6/(w*h)));this.size=[w*d|0,h*d|0];r.setPixelRatio(d);r.setSize(w,h,false);this.cam.aspect=w/h;this.fit()};this.rs=rs;
    // a tablet that is being turned tells its new size late or twice: the picture follows its own frame, not the event
    if(globalThis.ResizeObserver)new ResizeObserver(()=>{const w=el.clientWidth,h=el.clientHeight;if(w&&h&&(w!=this.w_||h!=this.h_)){this.w_=w;this.h_=h;rs()}}).observe(el);else addEventListener('resize',rs);rs();
    const c=r.domElement;const at=e=>{const x=e.clientX/innerWidth,y=e.clientY/innerHeight,k=this.turned;k==1?this.ptr.set(y*2-1,x*2-1):k==2?this.ptr.set(1-y*2,1-x*2):this.ptr.set(x*2-1,1-y*2)};c.addEventListener('pointermove',at);c.addEventListener('pointerdown',e=>{at(e);this.around(()=>this.tap())})}
  around(f){return f()}
  fit(){if(!this.cur)return;const d=this.cur.p.distanceTo(this.cur.l),v=2*Math.atan(Math.max(this.cur.w*(this.cam.aspect<1?.62:1)/this.cam.aspect,this.cur.hh)/d);this.cam.fov=Math.min(72,Math.max(this.minFov||30,v*180/Math.PI));this.cam.updateProjectionMatrix()}
  look(p,l,w=2.9,hh=1.5,now){this.view={p:new T.Vector3(...p),l:new T.Vector3(...l),w,hh};if(now||!this.cur){this.cur={p:this.view.p.clone(),l:this.view.l.clone(),w,hh};this.vel={p:new T.Vector3,l:new T.Vector3,w:0};this.fit()}}
  tap(){const rc=new T.Raycaster;rc.setFromCamera(this.ptr,this.cam);let best=null,bd=1e9;for(const h of this.taps){if(h.off)continue;const c=h.at();const d=rc.ray.distanceToPoint(c),z=c.distanceTo(this.cam.position);if(d<h.r&&z-h.r*(h.bias||0)<bd){best=h;bd=z-h.r*(h.bias||0)}}if(best)best.do();else this.miss?.(rc.ray);return best&&best.name}
  frame(dt){this.t+=dt;const c=this.cur,g=this.view,w=this.stiff;for(const k of['p','l']){const n=Math.max(1,Math.ceil(dt/.02));for(let i=0;i<n;i++){const h=dt/n;this.vel[k].addScaledVector(g[k].clone().sub(c[k]),w*w*h).addScaledVector(this.vel[k],-2*w*h);c[k].addScaledVector(this.vel[k],h)}}c.w+=(g.w-c.w)*(1-Math.exp(-dt*w));c.hh+=(g.hh-c.hh)*(1-Math.exp(-dt*w));
    this.px=(this.px||0)+(this.ptr.x-(this.px||0))*(1-Math.exp(-dt*2));this.py=(this.py||0)+(this.ptr.y-(this.py||0))*(1-Math.exp(-dt*2));
    this.cam.position.copy(c.p);this.cam.position.x+=this.px*.22+Math.sin(this.t*.23)*.05;this.cam.position.y+=this.py*.10+Math.sin(this.t*.31)*.025;this.cam.lookAt(c.l);this.fit();
    this.dim.v+=(this.dim.g-this.dim.v)*(1-Math.exp(-dt*this.dim.k));G.dim.value=this.dim.v;for(const u of this.upd)u(this.t,dt);
    // lamps of a home redraw their shadows every second frame
    if(this.lamps&&(this.manual||this.fresh||(this.odd=!this.odd))){for(const l of this.lamps)l.shadow.needsUpdate=true;this.fresh=false}}
  render(){this.post.render()}
  level(n,save=true){n=Math.max(0,Math.min(5,n));const q=LEVEL[n][0];this.lv=n;if(q!=this.q){this.q=q;this.quality?.(q)}this.rs();this.skip=14;if(save)try{localStorage.setItem('river.level',n)}catch(e){}}
  // keeps the picture smooth: the middle one of the last frames says how the device copes, single long frames do not count
  pace(dt){if(document.hidden||dt>4){this.F.length=0;return}if(this.skip>0&&dt<.1){this.skip--;return}
    // 32 frames, or a second and a half of slow ones: the slower it is, the sooner it is noticed
    const F=this.F;F.push(dt);if(F.length<32&&!(F.length>4&&F.reduce((a,b)=>a+b)>1.5))return;const m=F.slice().sort((a,b)=>a-b)[F.length>>1]*1000;F.length=0;this.fps=1000/m;
    // power saving holds every page at 30 frames: a poorer picture would not help, so the old one comes back
    if(this.fell&&m>28&&m<38&&Math.abs(m-this.fell.m)<2.5){if(++this.fell.n>1){this.held=true;this.level(this.fell.from);this.fell=null;return}}else if(this.fell&&m<this.fell.m-2.5)this.fell=null;
    const slow=this.held?42:this.steady?30:21.5;
    if(m>slow){this.good=0;if(this.lv<5){if(this.rose===this.lv)this.top=this.lv+1;this.fell||={m,from:this.lv,n:0};this.level(this.lv+(m>48?2:1))}}
    else if(m<18.5&&!this.steady&&this.lv>(this.top||0)){if(++this.good>14){this.good=0;this.rose=this.lv-1;this.level(this.rose)}}else this.good=0}
  run(){let last=performance.now();this.F=[];this.good=0;this.skip=20;this.level(this.lv,false);this.r.setAnimationLoop(()=>{const now=performance.now(),dt=(now-last)/1000;last=now;if(!this.cur)return;this.around(()=>{this.frame(Math.min(dt,.1));this.render()});this.pace(dt)})}
}
// a ring of warm fireflies that quietly shows the child where to tap
export function hint(scene){const on=uniform(0),c=uniform(new T.Vector3),r=uniform(.4),t=uniform(0);const n=14,m=new T.InstancedMesh(new T.SphereGeometry(.013,8,6),new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending}),n);const i=float(instanceIndex),a=i.div(n).mul(6.283).add(t.mul(.9)),h=hash(i);
  m.material.positionNode=positionLocal.mul(sin(t.mul(3).add(h.mul(20))).mul(.35).add(1)).mul(on).add(c).add(vec3(cos(a).mul(r),sin(t.mul(1.6).add(h.mul(30))).mul(.10),sin(a).mul(r)));m.material.colorNode=vec3(2.6,1.7,.55).mul(on);m.frustumCulled=false;m.renderOrder=9;scene.add(m);let g=0;
  return{show(p,rad=.4){c.value.set(p.x,p.y,p.z);r.value=rad;g=1},hide(){g=0},update(T_,dt){t.value=T_;on.value+=(g-on.value)*(1-Math.exp(-dt*3))}}}
