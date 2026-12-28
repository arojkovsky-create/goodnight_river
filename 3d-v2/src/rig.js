// Spring-driven rig. A pose is a plain object of channels; every channel chases its target with
// its own softness, so motion overlaps, follows through and can be interrupted at any moment.
import * as T from 'three/webgpu';
const V=()=>new T.Vector3,Q=()=>new T.Quaternion,E=new T.Euler;
const _a=V(),_b=V(),_c=V(),_d=V(),_e=V(),_f=V(),_q=Q(),_q2=Q(),_q3=Q(),_m=new T.Matrix4;
export class Rig{
  constructor(ch,base,soft={}){this.ch=ch;this.soft=soft;this.x={};this.v={};this.goal={};this.base=base;this.t=0;this.layers=[];this.set(base);this.snap();
    this.blinkT=2;this.blink=0;this.sac=[0,0];this.sacT=0;this.lookAt=null;this.breath={rate:.22,amt:1};this.q=[];this.noise=1}
  // go to a pose (channels missing in p keep their goal unless reset)
  set(p,reset){if(reset)Object.assign(this.goal,structuredClone(this.base));for(const k in p)this.goal[k]=Array.isArray(p[k])?p[k].slice():[p[k]];for(const k in this.goal)if(!this.x[k]){this.x[k]=this.goal[k].slice();this.v[k]=this.x[k].map(()=>0)}}
  snap(){for(const k in this.goal){this.x[k]=this.goal[k].slice();this.v[k]=this.x[k].map(()=>0)}}
  // play a list of [time, pose] steps; returns its length
  play(steps,{clear=true}={}){if(clear)this.q=[];let m=0;for(const [t,p] of steps){this.q.push({at:this.t+t,p});m=Math.max(m,t)}this.q.sort((a,b)=>a.at-b.at);return m}
  g(k,d=0){return this.x[k]?this.x[k]:[d,d,d]}
  update(dt){dt=Math.min(dt,.05);this.t+=dt;while(this.q.length&&this.q[0].at<=this.t){const s=this.q.shift();typeof s.p=='function'?s.p(this):this.set(s.p)}
    const n=Math.max(1,Math.ceil(dt/.012)),h=dt/n;
    for(const k in this.goal){const [w,z]=this.soft[k]||this.soft[k.replace(/[LR]$/,'')]||[7,.9],x=this.x[k],v=this.v[k],g=this.goal[k];for(let s=0;s<n;s++)for(let i=0;i<x.length;i++){const a=w*w*((g[i]??0)-x[i])-2*z*w*v[i];v[i]+=a*h;x[i]+=v[i]*h}}
    this.apply(dt)}
  apply(dt=0){const ch=this.ch,B=ch.B,t=this.t,N=this.noise,br=Math.sin(t*Math.PI*2*this.breath.rate),ba=this.breath.amt;
    const add={hips:[0,0,0],spine:[-.012*br*ba,0,.006*Math.sin(t*.7)*N],chest:[-.020*br*ba,.008*Math.sin(t*.53)*N,0],neck:[.012*br*ba,0,0],head:[.018*Math.sin(t*.61+1)*N+.012*br*ba,.03*Math.sin(t*.37)*N,.02*Math.sin(t*.47+2)*N]};
    for(const l of this.layers)l(this,add,t);
    const rp=this.g('root');B.root.position.set(rp[0],rp[1],rp[2]);const rr=this.g('rootRot');B.root.rotation.set(rr[0],rr[1],rr[2],'YXZ');
    for(const k of ['hips','spine','chest','neck','head']){if(!B[k])continue;const p=this.g(k),a=add[k];B[k].rotation.set(p[0]+a[0],p[1]+a[1],p[2]+a[2],k=='head'||k=='neck'?'XYZ':'YXZ')}
    const sc=1+.018*br*ba;if(B.spine){B.spine.scale.set(sc,1,sc*1.004);if(B.chest)B.chest.scale.set(1/sc,1,1/(sc*1.004))}
    for(const k of ['jaw','browL','browR','earL','earR','tail','tail2','tail3']){if(!B[k])continue;const p=this.g(k),a=add[k]||[0,0,0];B[k].rotation.set(p[0]+a[0],(p[1]||0)+a[1],(p[2]||0)+a[2],'YXZ');if(k.startsWith('brow')){const y=this.g(k+'Y')[0];B[k].position.copy(ch.rest[k]);B[k].position.y+=y}}
    ch.root.updateMatrixWorld(true);
    for(const S of ['L','R']){this.limb('arm'+S,'fore'+S,'hand'+S,S=='L'?1:-1,'elbow'+S);this.limb('thigh'+S,'shin'+S,'foot'+S,S=='L'?1:-1,'knee'+S)}
    // face
    this.blinkT-=dt;if(this.blinkT<0){this.blinkT=1.8+Math.random()*3.6;this.bl=.001}
    if(this.bl){this.bl+=dt;const u=this.bl/.26;this.blink=u>1?0:Math.sin(Math.min(1,u)*Math.PI)**.7;if(u>1)this.bl=0}
    const lid=this.g('lid')[0];ch.lid=Math.min(1,Math.max(lid,this.blink));ch.lidLow=this.g('lidLow')[0];ch.lidTilt=this.g('lidTilt')[0];
    this.sacT-=dt;if(this.sacT<0){this.sacT=.5+Math.random()*2;this.sac=[(Math.random()-.5)*.10,(Math.random()-.5)*.06]}
    const lk=this.g('look');let lx=lk[0]+this.sac[0]*N,ly=lk[1]+this.sac[1]*N;
    if(this.lookAt){B.head.updateWorldMatrix(true,false);_a.copy(this.lookAt).applyMatrix4(_m.copy(B.head.matrixWorld).invert());_a.y-=.15;_a.normalize();lx+=Math.max(-.5,Math.min(.5,_a.x));ly+=Math.max(-.35,Math.min(.35,_a.y))}
    this.lx=this.lx??lx;this.ly=this.ly??ly;const f=1-Math.exp(-dt*22);this.lx+=(lx-this.lx)*f;this.ly+=(ly-this.ly)*f;ch.look.set(this.lx,this.ly,1).normalize();ch.applyFace()}
  // two-bone IK in character space: channel <end> = target position, <end>Rot = world euler, <pole> = bend direction
  limb(u,l,e,s,pole){const B=this.ch.B;if(!B[u]||!B[l]||!B[e])return;const tg=this.x[e];
    const rot=this.g(u);if(!tg){B[u].rotation.set(rot[0],rot[1],rot[2],'YXZ');const r2=this.g(l);B[l].rotation.set(r2[0],r2[1],r2[2],'YXZ');const r3=this.g(e+'Rot');B[e].rotation.set(r3[0],r3[1],r3[2],'YXZ');return}
    const inv=_m.copy(this.ch.root.matrixWorld).invert();const pw=B[u].parent;const S=_a.setFromMatrixPosition(B[u].matrixWorld).applyMatrix4(inv);
    const la=this.ch.rest[l].length(),lb=this.ch.rest[e].length();const d=_b.set(tg[0],tg[1],tg[2]).sub(S);let L=d.length();const mx=(la+lb)*.995;if(L>mx){d.multiplyScalar(mx/L);L=mx}const mn=Math.abs(la-lb)+.02;if(L<mn){d.multiplyScalar(mn/L);L=mn}
    const dir=_c.copy(d).normalize(),p=this.x[pole]||[s,0,0],pl=_d.set(p[0],p[1],p[2]);pl.addScaledVector(dir,-pl.dot(dir)).normalize();
    const ca=(la*la+L*L-lb*lb)/(2*la*L),sa=Math.sqrt(Math.max(0,1-ca*ca));const elbow=_e.copy(dir).multiplyScalar(ca*la).addScaledVector(pl,sa*la);const fore=_f.copy(d).sub(elbow).normalize();elbow.normalize();
    const wq=(o,out)=>{o.getWorldQuaternion(out);this.ch.root.getWorldQuaternion(_q3);return out.premultiply(_q3.invert())};
    // frames built from (bone direction, pole) keep the twist stable
    const ra=this.ch.rest[l].clone().normalize(),rb=this.ch.rest[e].clone().normalize(),rp=(this.restPole||(this.restPole={}))[u]||(this.restPole[u]=restPole(ra,rb,s));
    const Qu=frame(elbow,pl).multiply(frame(ra,rp).invert()),Ql=frame(fore,pl).multiply(frame(rb,rp).invert());
    wq(pw,_q);B[u].quaternion.copy(_q.invert()).multiply(Qu);B[l].quaternion.copy(Qu).invert().multiply(Ql);
    const er=this.x[e+'Rot'];if(er){const f=this.x[e+'Follow']?this.x[e+'Follow'][0]:0;_q2.setFromEuler(E.set(er[0],er[1],er[2],'YXZ'));B[e].quaternion.copy(Ql).invert().multiply(_q2);if(f)B[e].quaternion.slerp(_q.identity(),f)}else B[e].rotation.set(0,0,0)}
}
function restPole(a,b,s){const d=a.clone().add(b).normalize(),p=a.clone().addScaledVector(d,-a.dot(d));return p.length()>.05?p.normalize():new T.Vector3(s,0,0)}
function frame(dir,pole){const x=dir.clone().normalize(),z=pole.clone().addScaledVector(x,-pole.dot(x)).normalize(),y=new T.Vector3().crossVectors(z,x);return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,z))}
