// Birds: a Rig with a flowing neck and folding wings, and wings made of real modelled feathers.
import * as T from 'three/webgpu';
import {attribute,vec3,float,mix,smoothstep,sin,pow,saturate,dot,normalize,normalWorld,cameraPosition,positionWorld,abs,uv,varying,mx_noise_float,instanceIndex,hash} from 'three/tsl';
import {loadCharacter,rim,rng} from './character.js';import {Rig} from './rig.js';
const V3=(a=0,b=0,c=0)=>new T.Vector3(a,b,c),C=x=>new T.Color(x),cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),mixn=(a,b,t)=>a+(b-a)*t,ss=t=>{t=cl(t);return t*t*(3-2*t)};
// one feather: root at 0, blade along +Z, width along X, outer face +Y. aF = (along, across, 0)
export function featherGeo(tip=.55,seg=9,bow=.10){const g=new T.BufferGeometry,p=[],a=[],ix=[],W=5;
  for(let i=0;i<=seg;i++){const t=i/seg,w=Math.pow(Math.sin(Math.min(1,t*2.4+.16)*Math.PI/2),.8)*Math.pow(Math.max(0,1-Math.pow(t,1/(1-tip)*1.35)),.52);
    for(let j=0;j<W;j++){const s=j/(W-1)*2-1,z=t-.035*Math.abs(s)*(1-t);p.push(s*.5*w*(1+.10*s),(-s*s*.075+(Math.abs(s)<.1?.022:0))*w*1+bow*(Math.sin(t*Math.PI*.8)-.25*t),z);a.push(t,s,0)}}
  for(let i=0;i<seg;i++)for(let j=0;j<W-1;j++){const q=i*W+j;ix.push(q,q+W,q+1,q+1,q+W,q+W+1)}
  g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('aF',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();return g}
let GEO,MAT;
function mat(){const m=new T.MeshStandardNodeMaterial({roughness:.62,side:T.DoubleSide}),f=attribute('aF','vec3'),x=abs(f.y);
  const barb=sin(f.x.mul(46).add(x.mul(-17))).mul(.055),shaft=smoothstep(.10,.03,x),edge=smoothstep(.72,1,x);
  // root sits under its neighbours: dark there, bright rim at the tip gives the scalloped look
  const sh=mix(.42,1.02,smoothstep(.05,.70,f.x)).add(smoothstep(.80,.98,f.x).mul(.10)).add(barb).add(shaft.mul(.10)).sub(edge.mul(.05));
  m.colorNode=vec3(sh);const V=normalize(cameraPosition.sub(positionWorld)),fr=pow(saturate(float(1).sub(abs(dot(normalWorld,V)))),2.6);
  m.emissiveNode=rim.cool.mul(rim.coolAmt).mul(fr).mul(saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.6).add(.4))).add(rim.warm.mul(rim.warmAmt).mul(fr).mul(saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.6).add(.4)))).mul(f.x.mul(.7).add(.1));return m}
const basis=(z,n,q)=>{z=z.clone().normalize();const x=V3().crossVectors(n,z).normalize(),y=V3().crossVectors(z,x);return q.setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))};
const mirQ=q=>q.set(q.x,-q.y,-q.z,q.w);
// A set of feathers that lives on a bone. list: {a:{p,q},b:{p,q},len,wid,s,col,d} (a folded, b open), already in bone space for the left side
export class Plumage{
  constructor(bone,list,side=1,pivot=V3()){GEO=GEO||featherGeo();MAT=MAT||mat();this.l=list;this.s=side;this.pv=pivot;const m=this.m=new T.InstancedMesh(GEO,MAT,list.length);m.frustumCulled=false;m.castShadow=m.receiveShadow=true;m.instanceMatrix.setUsage(T.DynamicDrawUsage);list.forEach((f,i)=>m.setColorAt(i,f.col));m.name='feathers';bone.add(m);this.M=new T.Matrix4;this.p=V3();this.q=new T.Quaternion;this.z=V3();this.r=new T.Quaternion;this.r2=new T.Quaternion}
  // open 0..1, flap: angle up, twist, lift: folded wing away from the body, lag: tip bend from speed, puff
  set(open,flap,twist,lift,lag){const X=V3(1,0,0),Z=V3(0,0,1),Y=V3(0,1,0);this.l.forEach((f,i)=>{const e=ss((open*1.35-f.d*.35)),k=e*(1-e)*4;const p=this.p.lerpVectors(f.a.p,f.b.p,e),q=this.q.copy(f.a.q).slerp(f.b.q,e);p.y+=k*.05*f.s;p.x+=k*.06;
      const ang=(flap*(.62+.42*f.s)+lag*f.s*f.s)*mixn(.35,1,e)+lift*(1-e)*.0;this.r.setFromAxisAngle(Z,ang);if(lift)this.r.multiply(this.r2.setFromAxisAngle(Y,-lift*(1-e)));if(twist)this.r.multiply(this.r2.setFromAxisAngle(X,twist*(.4+f.s*.6)));
      p.sub(this.pv).applyQuaternion(this.r).add(this.pv);q.premultiply(this.r);const w=f.wid*mixn(1,f.sp||1.15,e),L=f.len*mixn(f.fl||1,1,e);
      if(this.s<0){p.x*=-1;mirQ(q)}this.M.compose(p,q,this.z.set(w,Math.min(w,L)*1.0,L));this.m.setMatrixAt(i,this.M)});this.m.instanceMatrix.needsUpdate=true}}
// folded feathers lie on an ellipsoid-like flank; opened ones hang from the arm curve
export function wingList(o,R=rng(o.seed||3)){const L=[],B=o.body,rx=new T.Matrix4().makeRotationX(B.rx*Math.PI/180),D=Math.PI/180;const surf=(u,v,h)=>{const s=Math.pow(Math.max(.02,1-Math.abs(u)**2.2),.5),sv=Math.sin(v*D),cv=Math.cos(v*D);const n=V3(sv/B.r[0],cv/B.r[1],u*.55/B.r[2]).normalize();const p=V3(B.r[0]*sv*s,B.r[1]*cv*s,B.r[2]*u).addScaledVector(n,h);return[p.applyMatrix4(rx).add(V3(...B.c)),n.applyMatrix4(rx)]};
  const arm=new T.CatmullRomCurve3(o.arm.map(a=>V3(...a)));const c0=V3(...o.origin);
  for(const r of o.rows)for(let j=0;j<r.n;j++){const t=r.n>1?j/(r.n-1):.5,jt=(R()-.5)*(r.jit??.5)/r.n,tt=t+jt;const u=mixn(r.u[0],r.u[1],tt)+(R()-.5)*(r.uj??0),v=mixn(r.v[0],r.v[1],tt),h=r.h+(r.hs||.0012)*(r.top?(r.n-j):j);
    const [p,n]=surf(u,v,h),[p2]=surf(u-.12,v+(r.dv||0)*.12+(r.conv||0)*(t-.5)*-12,h);const dir=p2.sub(p).normalize();if(r.tilt)dir.y+=r.tilt;n.addScaledVector(dir,-(r.press??.06)).normalize();
    const a={p,q:basis(dir,n,new T.Quaternion)};const s=mixn(r.s[0],r.s[1],t),A=arm.getPoint(s),fan=mixn(r.fan[0],r.fan[1],Math.pow(t,r.fp||1));
    const bd=V3(Math.sin(fan),-.05,-Math.cos(fan)),bp=A.clone().add(V3(0,-(r.k||0)*.10+(r.by||0),-(r.k||0))).add(V3(0,h*.5,0));const bn=V3(-.05,1,.06).normalize();if(r.under){bn.multiplyScalar(-1);bp.y-=h*.5+.014+(r.h2||0)}const b={p:bp,q:basis(bd,bn,new T.Quaternion)};
    p.sub(c0);bp.sub(c0);const cc=C(Array.isArray(r.col)?r.col[0]:r.col);if(Array.isArray(r.col))cc.lerp(C(r.col[1]),R());cc.multiplyScalar(.93+R()*.12);
    const ln=mixn(...(r.len.length?r.len:[r.len,r.len]),t)*(1+(R()-.5)*.08);L.push({a,b,len:ln,wid:r.wid*(1+(R()-.5)*.1),s,d:1-s*.6,col:cc,sp:r.sp,fl:r.fl})}
  return L}
export function tailList(o,R=rng(8)){const L=[];for(const r of o.rows)for(let j=0;j<r.n;j++){const t=r.n>1?j/(r.n-1)*2-1:0;const mk=(sp)=>{const a=t*sp;const d=V3(Math.sin(a),r.up+(-Math.abs(t)*(r.droop||.1)),-Math.cos(a)).normalize();return{p:V3(t*r.w,r.y-Math.abs(t)*r.w*.35+(r.n-Math.abs(t*4))*.0012,r.z),q:basis(d,V3(Math.sin(a)*.35+t*.25,1,.2).normalize(),new T.Quaternion)}};const c=C(r.col).multiplyScalar(.94+R()*.1);L.push({a:mk(r.spread[0]),b:mk(r.spread[1]),len:r.len*(1-Math.abs(t)*(r.taper??.12))*(1+(R()-.5)*.06),wid:r.wid,s:.5,d:0,col:c})}return L}

export async function loadBird(url,o){const meta=o.meta,ch=await loadCharacter(url,{meta,fur:o.fur,eye:o.eye,lid:o.lid,lash:o.lash,eyeYaw:o.eyeYaw});const P=ch.parts,vc=attribute('color','vec4');
  const horn=(r,cc,bump)=>{const m=new T.MeshPhysicalNodeMaterial({roughness:r,clearcoat:cc,clearcoatRoughness:.3});const n=mx_noise_float(attribute('position','vec3').mul(bump)).mul(.10).add(1);m.colorNode=vc.rgb.mul(vc.a.mul(.55).add(.45)).mul(n);const V=normalize(cameraPosition.sub(positionWorld)),fr=pow(saturate(float(1).sub(dot(normalWorld,V))),3);m.emissiveNode=rim.cool.mul(rim.coolAmt).mul(fr).mul(.35).add(vc.rgb.mul(.035));return m};
  for(const k of['billU','billL'])if(P[k])P[k].material=horn(.36,.45,vec3(40,40,9));for(const k of['billU','billL','tongue'])if(P[k]&&o.softBill)P[k].castShadow=false;if(P.legs)P.legs.material=horn(.55,.2,vec3(60,95,60));if(P.tongue)P.tongue.material=new T.MeshStandardNodeMaterial({color:0xc65a58,roughness:.6});
  // pupils of a bird sit in the middle of a sideways eye: only a part of the yaw is taken back
  const k=o.eyeK??.35;for(const e of ch.eyes){e.p0=e.g.position.clone();e.d0=V3(0,0,1).applyAxisAngle(V3(0,1,0),e.g.rotation.y)}const er=meta.eye.r;ch.applyFace=function(){for(const e of this.eyes){const c=this.lid;e.g.position.copy(e.p0).addScaledVector(e.d0,-er*.40*ss(c));e.gu.rotation.set(-.80+1.12*c,0,e.s*this.lidTilt);e.gd.rotation.x=.74-.44*Math.max(c,this.lidLow);const l=this.look.clone();l.applyAxisAngle(V3(0,1,0),-e.g.rotation.y*k);e.look.value.copy(l).normalize()}};ch.applyFace();
  ch.wings={};const R=ch.rest;const wp=n=>{const p=V3();let b=ch.B[n];while(b&&b.isBone){p.add(R[b.name]);b=b.parent}return p};
  if(o.wing){const c=wp('chest').toArray();for(const [S,s] of[['L',1],['R',-1]]){const l=wingList({...o.wing,origin:c,seed:s>0?3:5});ch.wings[S]=new Plumage(ch.B.chest,l,s,V3(...o.wing.arm[0]).sub(V3(...c)))}}
  if(o.tail)ch.tail=new Plumage(ch.B.tail,tailList(o.tail),1);return ch}

// Adds to Rig: headP (place of the head, body space), headR (its turn), neckBend, wingL/R [open,flap,twist,lift], fan, toesL/R
export class BirdRig extends Rig{
  constructor(ch,base,soft,o={}){super(ch,base,soft);this.o={follow:.35,...o};this.nk=Object.keys(ch.B).filter(k=>/^n\d$/.test(k)).sort();const L=[];const pts=[...this.nk,'head'].map(k=>ch.rest[k].clone());for(let i=0;i<pts.length-1;i++)L.push(pts[i].distanceTo(pts[i+1]));this.nl=L;this.nL0=this.nL=L.reduce((a,b)=>a+b,0);this.pts=pts;this.rd=pts.slice(0,-1).map((p,i)=>pts[i+1].clone().sub(p).normalize());this.rd.push(this.rd[this.rd.length-1].clone());this.ready=1;this.flapAmp=0;this.flapHz=4}
  // where the head must be (char space) for the tip of the bill to touch world point T with this turn of the head
  reach(T_,pitch,roll=0,tip=this.o.tip){const m=new T.Matrix4().copy(this.ch.root.matrixWorld).invert(),p=T_.clone().applyMatrix4(m),c=this.o.home.clone().lerp(p,0);const yaw=Math.atan2(p.x-c.x*0,p.z);const o=V3(...tip).applyEuler(new T.Euler(pitch,yaw,roll,'YXZ'));const h=p.sub(o);const r=this.fol||V3();return{headP:[h.x-r.x,h.y-r.y,h.z-r.z],headR:[pitch,yaw,roll]}}
  limb(u,...a){if(u=='armL'){if(this.ready)this.body();return}if(u=='armR')return;super.limb(u,...a)}
  body(){const ch=this.ch,B=ch.B,t=this.t,N=this.noise;
    // neck: a bezier from the chest to the head whose handles are solved so that the neck keeps its length
    const hp=this.g('headP'),hr=this.g('headR'),bd=this.g('neckBend'),br=Math.sin(t*6.283*this.breath.rate)*this.breath.amt;const ci=new T.Matrix4().copy(ch.root.matrixWorld).invert().multiply(B.chest.matrixWorld);const cq=new T.Quaternion().setFromRotationMatrix(ci),cinv=ci.clone().invert();
    const f=this.o.follow,H=V3(hp[0]+.012*Math.sin(t*.53)*N,hp[1]+.008*Math.sin(t*.71+1)*N+br*.006,hp[2]+.008*Math.sin(t*.43+2)*N);const restH=ch.rest.head.clone().applyMatrix4(ci),home=V3();{const b0=this.o.home;if(b0)home.copy(restH).sub(b0).multiplyScalar(f)}H.add(home);this.fol=home;
    this.nL=this.nL0*(this.x.neckLen?this.x.neckLen[0]:1);const P0=this.pts[0],P3=H.applyMatrix4(cinv);const hq=new T.Quaternion().setFromEuler(new T.Euler(hr[0]+.03*Math.sin(t*.61+1)*N,hr[1]+.05*Math.sin(t*.37)*N,hr[2]+.03*Math.sin(t*.47+2)*N,'YXZ'));const hl=cq.clone().invert().multiply(hq);
    const d0=this.rd[0].clone().add(V3(bd[0],bd[1],bd[2])).normalize(),nb=this.g('nape');const d1=V3(nb[0],nb[1],nb[2]).applyQuaternion(hl).normalize();// direction from head down into the neck
    let lo=.02,hi=1.6,cv,len;const dist=P0.distanceTo(P3);for(let i=0;i<14;i++){const h=(lo+hi)/2*this.nL;cv=[P0,P0.clone().addScaledVector(d0,h),P3.clone().addScaledVector(d1,h),P3];len=0;let a=P0;for(let j=1;j<=12;j++){const b=bez(cv,j/12);len+=a.distanceTo(b);a=b}if(len<this.nL)lo=(lo+hi)/2;else hi=(lo+hi)/2;if(dist>this.nL*.98&&i>3){hi=.33;lo=.33}}
    const M=48,pt=[],al=[0];for(let j=0;j<=M;j++){pt.push(bez(cv,j/M));if(j)al.push(al[j-1]+pt[j].distanceTo(pt[j-1]))}const at=s=>{s*=al[M];let j=1;while(j<M&&al[j]<s)j++;const k=(s-al[j-1])/Math.max(1e-6,al[j]-al[j-1]);return pt[j-1].clone().lerp(pt[j],k)};
    let ac=0;const q=new T.Quaternion,qs=[];let prev=this.rd[0].clone(),acc=new T.Quaternion;const n=this.nk.length;for(let i=0;i<n;i++){const a=ac/this.nL0;ac+=this.nl[i];const b=ac/this.nL0,p=at(a),e=at(b),dir=e.clone().sub(p).normalize();q.setFromUnitVectors(this.rd[i].clone().applyQuaternion(acc),dir);acc=q.clone().multiply(acc);qs.push(acc.clone());B[this.nk[i]].position.copy(p)}
    // hand the head's own turn down the neck, more near the top
    const tw=hl.clone().multiply(acc.clone().invert());const ax=qs.map((x,i)=>x);const rel=new T.Quaternion;for(let i=0;i<n;i++){const w=Math.pow((i+1)/n,1.4)*.62,dir=this.rd[i].clone().applyQuaternion(ax[i]);const v=V3(tw.x,tw.y,tw.z),pr=v.dot(dir);rel.set(dir.x*pr,dir.y*pr,dir.z*pr,tw.w).normalize();if(rel.w<0)rel.set(-rel.x,-rel.y,-rel.z,-rel.w);const id=new T.Quaternion;id.slerp(rel,w);B[this.nk[i]].quaternion.copy(id.multiply(ax[i]))}
    B.head.position.copy(P3);B.head.quaternion.copy(hl);
    // wings
    const fl=this.flapAmp?Math.sin(t*6.283*this.flapHz):0,fv=this.flapAmp?Math.cos(t*6.283*this.flapHz):0;for(const S of['L','R']){const w=ch.wings[S];if(!w)continue;const x=this.g('wing'+S),v=this.v['wing'+S]||[0,0,0,0],o=cl(x[0],-.05,1.05);w.set(o,x[1]+fl*this.flapAmp*o,x[2]+fv*this.flapAmp*.22*o,(x[3]||0)+(.012*br),cl(-v[1]*.05-fv*this.flapAmp*.45*o,-.6,.6))}
    if(ch.tail){const x=this.g('fan');ch.tail.set(cl(x[0]),0,0,0,0)}for(const S of['L','R'])if(B['toes'+S]){const r=this.g('toes'+S);B['toes'+S].rotation.set(r[0],0,0)}}
}
function bez(c,t){const u=1-t;return V3().addScaledVector(c[0],u*u*u).addScaledVector(c[1],3*u*u*t).addScaledVector(c[2],3*u*t*t).addScaledVector(c[3],t*t*t)}
export const birdSoft={root:[4,.9],rootRot:[4,.9],hips:[4,.85],spine:[4.5,.85],chest:[5,.8],headP:[6.5,.72],headR:[8,.72],neckBend:[4,1],nape:[5,1],head:[8,.8],jaw:[20,.8],lid:[10,1],look:[14,1],wing:[6,.62],wingL:[6,.62],wingR:[6,.62],fan:[6,.6],tail:[9,.42],foot:[6,.9],footL:[6,.9],footR:[6,.9],footLRot:[6,.9],footRRot:[6,.9],knee:[5,1],toes:[8,.9]};
