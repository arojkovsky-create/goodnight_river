// Fish on the shared character base: overlapping scales, ribbed translucent fins, a spine that swims.
import * as T from 'three/webgpu';
import {attribute,color,float,vec2,vec3,vec4,mix,smoothstep,normalView,positionView,uniform,pow,saturate,dot,normalize,length,atan,sin,cos,floor,fract,abs,mx_noise_float,normalWorld,cameraPosition,positionWorld,positionLocal,max,hash,Fn,dFdx,dFdy,cross,select,faceDirection,reflect} from 'three/tsl';
import {loadCharacter,rim} from './character.js';import {Rig} from './rig.js';
// what the water looks like in a reflection: bright above, dark below
export const env={up:uniform(new T.Color(0x9fe6ff)),down:uniform(new T.Color(0x06202e)),amt:uniform(1),t:uniform(0)};
const V_=()=>normalize(cameraPosition.sub(positionWorld));
export const envGloss=(n,k=1)=>{const r=reflect(V_().negate(),n);const f=pow(saturate(float(1).sub(abs(dot(n,V_())))),3).mul(.85).add(.08);return mix(env.down,env.up,smoothstep(-.35,.95,r.y)).mul(f).mul(env.amt).mul(k)};
export const rimGlow=(p=2.4)=>{const f=pow(saturate(float(1).sub(abs(dot(normalWorld,V_())))),p);return rim.cool.mul(rim.coolAmt).mul(f).mul(saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.7).add(.3))).add(rim.warm.mul(rim.warmAmt).mul(f).mul(saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.7).add(.3))))};
// tilt a view-space normal by (tx,ty) along a pair of smooth surface coordinates
export const tilt=(st,t)=>{const q0=dFdx(positionView),q1=dFdy(positionView),a=dFdx(st),b=dFdy(st),N=normalView,q1p=cross(q1,N),q0p=cross(N,q0);const S=q1p.mul(a.x).add(q0p.mul(b.x)),B=q1p.mul(a.y).add(q0p.mul(b.y));const m=max(dot(S,S),dot(B,B)).max(1e-12);const k=m.inverseSqrt();return normalize(N.add(S.mul(k).mul(t.x).add(B.mul(k).mul(t.y))))};
function scales(count){return Fn(()=>{const P=attribute('position','vec3'),u=attribute('uv','vec2');const ang=atan(P.x,u.y),w=6.283185/count,st=vec2(ang.div(w),u.x.div(w));const R=float(.66);
  const j0=floor(st.y.mul(2).add(R.mul(2))),done=float(0).toVar(),res=vec4(0,0,1,0).toVar(),shade=float(1).toVar(),prev=float(9).toVar();
  for(let k=0;k<3;k++){const j=j0.sub(k),off=fract(j.mul(.5)),x=st.x.sub(off),cx=floor(x.add(.5)),d=vec2(x.sub(cx),st.y.sub(j.mul(.5))),l=length(d).div(R),ins=float(1).sub(smoothstep(.97,1.0,l)).mul(float(1).sub(done));
    res.assign(mix(res,vec4(d.div(R),l,hash(cx.add(j.mul(57)).add(500))),ins));shade.assign(mix(shade,smoothstep(.98,1.34,prev).mul(.62).add(.38),ins));done.assign(max(done,ins));prev.assign(l.min(prev))}
  return vec4(res.x,res.y,shade,res.w)})()}
export async function loadFish(base,name,o={}){
  const meta=await fetch(base+name+'.json').then(r=>r.json());
  const ch=await loadCharacter(base+name+'.glb',{meta,fur:{count:1,len:.0001,width:.0001},eyeYaw:o.eyeYaw??.82,lid:o.lid,lash:o.lash,eye:{iris:.80,pupil:.45,...o.eye}});ch.fur.visible=false;ch.fur.removeFromParent();
  {const st0=attribute('uv','vec2'),P=attribute('position','vec3'),x=attribute('_extra','vec4').x,vc=attribute('color','vec4'),sc=scales(o.scales||26),cov=smoothstep(.35,.75,x.add(mx_noise_float(P.mul(22)).mul(.18)));
    const w=6.283185/(o.scales||26),st=vec2(atan(P.x,st0.y).div(w),st0.x.div(w));const mth=smoothstep(.05,.7,attribute('_extra','vec4').y),nm=float(1).sub(mth);const M=new T.MeshPhysicalNodeMaterial({roughness:o.rough??.34,clearcoatRoughness:.22});M.clearcoatNode=nm.mul(.75);M.roughnessNode=mix(float(o.rough??.34),float(.8),mth);
    const l=length(sc.xy),bev=sc.xy.mul(pow(l,3).mul(.55).add(.12)),fade=smoothstep(3.05,2.3,abs(atan(P.x,st0.y))).mul(cov);
    const n=tilt(st,bev.mul(fade).add(vec2(sc.w.sub(.5).mul(.10),0).mul(fade)));M.normalNode=n;
    const nv=saturate(dot(n,normalize(positionView.negate())));const fr=float(1).sub(nv);
    const irid=vec3(sin(fr.mul(6).add(sc.w.mul(1.2)).add(P.z.mul(5))),sin(fr.mul(6).add(2.1).add(sc.w.mul(1.2)).add(P.z.mul(5))),sin(fr.mul(6).add(4.2).add(sc.w.mul(1.2)).add(P.z.mul(5)))).mul(.5).add(.5);
    const rimS=smoothstep(.70,.93,l).mul(smoothstep(1.0,.96,l)),base_=vc.rgb.mul(vc.a.mul(.65).add(.35));
    const sh=mix(float(1),sc.z,fade.mul(.8)),tone=mix(float(1),sc.w.mul(.26).add(.87),fade);
    M.colorNode=mix(vec3(1),vec3(.20,.03,.05),mth).mul(base_).mul(sh).mul(tone).mul(float(1).add(rimS.mul(fade).mul(o.rimS??.45)));
    const V=V_();const r=reflect(V.negate(),normalWorld);
    M.emissiveNode=rimGlow().add(envGloss(normalWorld,.26)).mul(nm).add(irid.mul(base_.mul(.6).add(.12)).mul(o.irid??.35).mul(fade).mul(sh).mul(pow(fr,1.2).mul(.8).add(.10))).add(base_.mul(o.glow??.05));
    ch.parts.body.material=M}
  {const x=attribute('_extra','vec4'),vc=attribute('color','vec4'),t=x.x,id=x.w,M=new T.MeshPhysicalNodeMaterial({roughness:.42,clearcoat:.4,clearcoatRoughness:.3,side:T.DoubleSide,transparent:true,depthWrite:true});
    const tt=env.t,ph=sin(tt.mul(2.6).sub(t.mul(4.2)).add(x.y.mul(5)).add(id.mul(1.7))).add(sin(tt.mul(1.7).sub(t.mul(6)).sub(x.y.mul(7)).add(id)).mul(.5)),am=t.mul(t).mul(o.flow??.028),side=smoothstep(2.5,2.9,id).mul(float(1).sub(smoothstep(5.5,5.9,id)));
    M.positionNode=positionLocal.add(vec3(1,0,0).mul(float(1).sub(side)).add(vec3(0,.5,.6).mul(side)).mul(ph).mul(am));
    M.normalNode=normalView.mul(faceDirection).normalize();
    M.colorNode=vc.rgb.mul(vc.a.mul(.5).add(.5));M.opacityNode=mix(float(.97),float(o.finA??.72),smoothstep(.15,.95,t)).add(x.z.mul(.18)).min(1);
    M.emissiveNode=vc.rgb.mul(vc.rgb.mul(.5).add(.5)).mul(smoothstep(0,.9,t).mul(.5).add(.15)).mul(o.finGlow??.55).mul(env.amt).add(rimGlow(1.8).mul(.6));ch.parts.fins.material=M;ch.parts.fins.renderOrder=1}
  if(ch.parts.whisk){const M=new T.MeshPhysicalNodeMaterial({roughness:.4,clearcoat:.5});const x=attribute('_extra','vec4').x;M.colorNode=attribute('color','vec4').rgb;M.emissiveNode=attribute('color','vec4').rgb.mul(.12);M.positionNode=positionLocal.add(vec3(sin(env.t.mul(1.9).add(x.mul(5))),cos(env.t.mul(1.5).add(x.mul(4))),0).mul(x.mul(x)).mul(.030));ch.parts.whisk.material=M}
  {const M=new T.MeshPhysicalNodeMaterial({roughness:.42,clearcoat:.5,clearcoatRoughness:.3,side:T.DoubleSide});M.colorNode=color(o.lid);M.emissiveNode=rimGlow().add(color(o.lid).mul(o.glow??.05));for(const e of ch.eyes)for(const g of[e.gu,e.gd])g.children[0].material=M;ch.lidMat=M}
  // side eyes: the gaze is clamped round each eye's own axis
  const q=new T.Vector3,Z=new T.Vector3(0,0,1),Y=new T.Vector3(0,1,0);ch.gaze=null;
  ch.applyFace=function(){for(const e of this.eyes){const c=Math.max(this.lid,(this.wink||0)*(e.s>0?1:0),(this.wink||0)*(e.s<0?-1:0));e.gu.rotation.set(-1.02+1.34*c,0,e.s*this.lidTilt);e.gd.rotation.x=1.02-.72*Math.max(c,this.lidLow);
    if(this.gaze)q.copy(this.gaze).sub(e.g.position).normalize();else q.set(this.look.x*.9+e.s*.55,this.look.y,1).normalize();q.applyAxisAngle(Y,-e.g.rotation.y);const a=q.angleTo(Z),m=.52;if(a>m)q.lerp(Z,1-Math.sin(m)/Math.max(.001,Math.sin(Math.min(a,1.57)))).normalize();const mm=q.angleTo(Z);if(mm>m)q.lerp(Z,.4).normalize();e.look.value.copy(q)}};
  return ch}

export const swimBase={pos:[0,0,0],rot:[0,0,0],sw:.35,f:.85,bend:0,arch:0,head:[0,0,0],jaw:[-.11],finL:[.05,.1,0],finR:[.05,.1,0],flap:.35,ff:.9,browL:[0,0,0],browR:[0,0,0],lid:.12,lidLow:.05,lidTilt:-.12,look:[0,0],puff:0,wink:0};
export const swimSoft={pos:[1.7,1],rot:[2.4,.85],sw:[3,1],f:[2,1],bend:[4,.8],arch:[4,.8],head:[5,.75],jaw:[12,.8],fin:[6,.7],flap:[4,1],ff:[3,1],lid:[10,1],look:[12,1],puff:[7,.8],wink:[16,1]};
const LAG={head:-.55,mid:0,t1:.75,t2:1.5,tail:2.3},AMP={head:-.10,mid:.07,t1:.20,t2:.30,tail:.42};
export class FishRig extends Rig{
  constructor(ch,base={}){super(ch,Object.fromEntries(Object.entries({...swimBase,...base}).map(([k,v])=>[k,Array.isArray(v)?v:[v]])),swimSoft);this.follow=.0;this.tw=[];this.sq=0;this.sqv=0}
  // extra whole turns on top of the pose: axis 0 pitch, 1 yaw, 2 roll
  twirl(axis,turns,dur=.9){this.tw.push({axis,turns,dur,t:0})}
  boing(k=.3){this.sqv+=k*14}
  // world point -> swim there; yaw follows the way it goes unless given
  apply(dt=0){const ch=this.ch,B=ch.B,t=this.t,g=k=>this.g(k),N=this.noise;const P=g('pos'),R=g('rot'),vp=this.v.pos||[0,0,0],vr=this.v.rot||[0,0,0];const sp=Math.hypot(vp[0],vp[1],vp[2]);
    const f=g('f')[0]+sp*.9,A=g('sw')[0]+Math.min(.9,sp*.75);this.ph=(this.ph||0)+dt*f*6.283;this.fp=(this.fp||0)+dt*(g('ff')[0]+sp*.3)*6.283;const p=this.ph;
    const bob=N*.022;ch.root.position.set(P[0]+Math.sin(t*.53)*.012*N,P[1]+Math.sin(t*1.1)*bob,P[2]);const X=[0,0,0];for(const w of this.tw){w.t+=dt;const u=Math.min(1,w.t/w.dur),e=u*u*(3-2*u);if(u<1)X[w.axis]+=e*w.turns*6.28319}this.tw=this.tw.filter(w=>w.t<w.dur);for(let i=0;i<3;i++){this.sqv+=(-150*this.sq-9*this.sqv)*dt/3;this.sq+=this.sqv*dt/3}const S0=this.scale0??(this.scale0=ch.root.scale.x),sq=Math.max(-.4,Math.min(.45,this.sq));ch.root.scale.set(S0*(1+sq*.6),S0*(1-sq*.8),S0*(1+sq*.35));
    ch.root.rotation.set(X[0]+R[0]+Math.sin(t*.7)*.025*N,X[1]+R[1]+Math.sin(p-1)*.05*A,X[2]+R[2]-Math.max(-.35,Math.min(.35,vr[1]*.16)),'YXZ');
    const bend=g('bend')[0]-Math.max(-.7,Math.min(.7,vr[1]*.30)),arch=g('arch')[0],h=g('head'),br=Math.sin(t*Math.PI*2*this.breath.rate);
    for(const k in LAG){const y=AMP[k]*A*Math.sin(p-LAG[k])+bend*(k=='head'?-.35:.33);B[k].rotation.set(arch*(k=='head'?-.4:.25)+(k=='head'?h[0]:0),y+(k=='head'?h[1]:0),k=='head'?h[2]:0,'YXZ')}
    for(const k of['U','D']){const s=k=='U'?1:-1;B['tail'+k].rotation.set(s*.05*Math.sin(t*.9+s),.34*A*Math.sin(p-3.0-s*.15)+bend*.2+.04*Math.sin(t*1.3+s)*N,0,'YXZ');B['tail'+k+'2'].rotation.set(s*.04*Math.sin(t*1.1),.44*A*Math.sin(p-3.8-s*.25)+bend*.25+.07*Math.sin(t*1.6+s)*N,0,'YXZ')}
    const fl=g('flap')[0];for(const S of['L','R']){const s=S=='L'?1:-1,q=g('fin'+S),w=Math.sin(this.fp+(S=='L'?0:.5)),w2=Math.sin(this.fp-1.1+(S=='L'?0:.5));B['fin'+S].rotation.set(.18*fl*Math.cos(this.fp),s*(q[1]+.30*fl*w2),s*(q[0]+.62*fl*w),'YXZ');B['fin'+S+'2'].rotation.set(q[2],s*.30*fl*w2,s*.55*fl*w2,'YXZ')}
    const sc=1+.012*br*this.breath.amt+g('puff')[0];B.mid.scale.set(sc,1+(sc-1)*.5,1);B.head.scale.set(1/sc,1/(1+(sc-1)*.5),1);B.t1.scale.set(1/sc,1/(1+(sc-1)*.5),1);
    B.jaw.rotation.x=g('jaw')[0]+.035*Math.max(0,br)*N;for(const k of['browL','browR'])B[k].rotation.z=g(k)[2];ch.root.updateMatrixWorld(true);
    this.blinkT-=dt;if(this.blinkT<0){this.blinkT=2.2+Math.random()*3.8;this.bl=.001}if(this.bl){this.bl+=dt;const u=this.bl/.26;this.blink=u>1?0:Math.sin(Math.min(1,u)*Math.PI)**.7;if(u>1)this.bl=0}
    ch.wink=g('wink')[0];ch.lid=Math.min(1,Math.max(g('lid')[0],this.blink));ch.lidLow=g('lidLow')[0];ch.lidTilt=g('lidTilt')[0];
    this.sacT-=dt;if(this.sacT<0){this.sacT=.6+Math.random()*2.2;this.sac=[(Math.random()-.5)*.12,(Math.random()-.5)*.07]}const l=g('look');ch.look.set(l[0]+this.sac[0]*N,l[1]+this.sac[1]*N,1);
    if(this.lookAt){this._g=this._g||new T.Vector3;const w=B.head.worldToLocal(this.lookAt.clone());const k=1-Math.exp(-dt*9);if(!ch.gaze)ch.gaze=w.clone();ch.gaze.lerp(w,dt?k:1)}else ch.gaze=null;
    ch.applyFace()}
  mouth(out=new T.Vector3){return this.ch.B.jaw.localToWorld(out.set(0,.01,.17))}
}
