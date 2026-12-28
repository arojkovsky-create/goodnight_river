// Shared shell: renderer, adaptive resolution, smooth camera, taps, hints. Scenes plug into it.
import * as T from 'three/webgpu';import './pack.js';import {makePost,G} from './post.js';import {uniform,vec3,positionLocal,instanceIndex,hash,float,sin,cos} from 'three/tsl';
export class App{
  constructor(){this.scene=new T.Scene;this.cam=new T.PerspectiveCamera(36,1,.1,700);this.cam.layers.enable(1);this.q=0;this.t=0;this.upd=[];this.taps=[];this.ptr=new T.Vector2;this.view={p:new T.Vector3,l:new T.Vector3,w:2.9};this.cur=null;this.stiff=1.5;this.on={};this.G=G;this.dim={v:0,g:1,k:1.2}}
  async init(el,{manual}={}){const q=new URLSearchParams(location.search);const r=this.r=new T.WebGPURenderer({antialias:false,forceWebGL:q.has('gl')});await r.init();r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;this.manual=manual;this.dpr=manual?1:Math.min(devicePixelRatio||1,1.6);el.append(r.domElement);r.domElement.style.cssText='display:block;width:100%;height:100%;touch-action:none';
    this.post=makePost(r,this.scene,this.cam);const rs=()=>{const w=el.clientWidth||innerWidth,h=el.clientHeight||innerHeight;r.setPixelRatio(this.dpr);r.setSize(w,h,false);this.cam.aspect=w/h;this.fit()};this.rs=rs;addEventListener('resize',rs);rs();
    const c=r.domElement;c.addEventListener('pointermove',e=>this.ptr.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2));c.addEventListener('pointerdown',e=>{this.ptr.set(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2);this.around(()=>this.tap())})}
  around(f){return f()}
  fit(){if(!this.cur)return;const d=this.cur.p.distanceTo(this.cur.l),v=2*Math.atan(Math.max(this.cur.w*(this.cam.aspect<1?.62:1)/this.cam.aspect,this.cur.hh)/d);this.cam.fov=Math.min(72,Math.max(this.minFov||30,v*180/Math.PI));this.cam.updateProjectionMatrix()}
  look(p,l,w=2.9,hh=1.5,now){this.view={p:new T.Vector3(...p),l:new T.Vector3(...l),w,hh};if(now||!this.cur){this.cur={p:this.view.p.clone(),l:this.view.l.clone(),w,hh};this.vel={p:new T.Vector3,l:new T.Vector3,w:0};this.fit()}}
  tap(){const rc=new T.Raycaster;rc.setFromCamera(this.ptr,this.cam);let best=null,bd=1e9;for(const h of this.taps){if(h.off)continue;const c=h.at();const d=rc.ray.distanceToPoint(c),z=c.distanceTo(this.cam.position);if(d<h.r&&z-h.r*(h.bias||0)<bd){best=h;bd=z-h.r*(h.bias||0)}}if(best)best.do();else this.miss?.(rc.ray);return best&&best.name}
  frame(dt){this.t+=dt;const c=this.cur,g=this.view,w=this.stiff;for(const k of['p','l']){const n=Math.max(1,Math.ceil(dt/.02));for(let i=0;i<n;i++){const h=dt/n;this.vel[k].addScaledVector(g[k].clone().sub(c[k]),w*w*h).addScaledVector(this.vel[k],-2*w*h);c[k].addScaledVector(this.vel[k],h)}}c.w+=(g.w-c.w)*(1-Math.exp(-dt*w));c.hh+=(g.hh-c.hh)*(1-Math.exp(-dt*w));
    this.px=(this.px||0)+(this.ptr.x-(this.px||0))*(1-Math.exp(-dt*2));this.py=(this.py||0)+(this.ptr.y-(this.py||0))*(1-Math.exp(-dt*2));
    this.cam.position.copy(c.p);this.cam.position.x+=this.px*.22+Math.sin(this.t*.23)*.05;this.cam.position.y+=this.py*.10+Math.sin(this.t*.31)*.025;this.cam.lookAt(c.l);this.fit();
    this.dim.v+=(this.dim.g-this.dim.v)*(1-Math.exp(-dt*this.dim.k));G.dim.value=this.dim.v;for(const u of this.upd)u(this.t,dt)}
  render(){this.post.render()}
  run(){let last=performance.now(),acc=0,n=0,slow=0;this.r.setAnimationLoop(()=>{const now=performance.now(),dt=(now-last)/1000;last=now;if(!this.cur)return;this.around(()=>{this.frame(Math.min(dt,.1));this.render()});
      acc+=dt;if(++n==45){const f=n/acc;n=acc=0;if(document.hidden||this.steady)return;if(f<34&&(this.dpr>.8||this.q<2)){if(++slow>1){slow=0;if(this.q<2&&this.dpr<1.3){this.q++;this.quality?.(this.q)}else{this.dpr=Math.max(.8,this.dpr*.86);this.rs()}}}else slow=0;this.fps=f}})}
}
// a ring of warm fireflies that quietly shows the child where to tap
export function hint(scene){const on=uniform(0),c=uniform(new T.Vector3),r=uniform(.4),t=uniform(0);const n=14,m=new T.InstancedMesh(new T.SphereGeometry(.013,8,6),new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending}),n);const i=float(instanceIndex),a=i.div(n).mul(6.283).add(t.mul(.9)),h=hash(i);
  m.material.positionNode=positionLocal.mul(sin(t.mul(3).add(h.mul(20))).mul(.35).add(1)).mul(on).add(c).add(vec3(cos(a).mul(r),sin(t.mul(1.6).add(h.mul(30))).mul(.10),sin(a).mul(r)));m.material.colorNode=vec3(2.6,1.7,.55).mul(on);m.frustumCulled=false;m.renderOrder=9;scene.add(m);let g=0;
  return{show(p,rad=.4){c.value.set(p.x,p.y,p.z);r.value=rad;g=1},hide(){g=0},update(T_,dt){t.value=T_;on.value+=(g-on.value)*(1-Math.exp(-dt*3))}}}
