// Walking for four-legged rigs: diagonal steps, paws planted through IK while the body glides along a curve.
import * as T from 'three/webgpu';
export class Gait{
  constructor(g,root,{stride=.34,lift=.10,bob=.018,stand}){Object.assign(this,{g,root,stride,lift,bob,stand,ph:0,amp:0,ampG:0,mv:null});
    g.layers.push((g,add,t)=>{if(this.amp<.01)return;const a=this.amp,st=this.stand,s=this.root.scale.x;for(const [k,o] of [['handL',0],['footR',.06],['handR',.5],['footL',.56]]){const u=(this.ph+o)%1,b=st[k];let z,y;if(u<.58){z=.5-u/.58;y=0}else{const v=(u-.58)/.42;z=-.5+v*v*(3-2*v);y=Math.sin(v*Math.PI)}
        const x=g.x[k],q=[b[0],b[1]+y*this.lift,b[2]+z*this.stride];for(let i=0;i<3;i++){x[i]+=(q[i]-x[i])*a}
        const r=g.x[k+'Rot'];if(r)r[0]=r[0]*(1-a)+a*y*(z<0?.7:-.35)}
      const w=this.ph*Math.PI*2;add.chest=[add.chest[0],add.chest[1]+a*.05*Math.sin(w),add.chest[2]+a*.05*Math.cos(w)];add.hips=[a*.02*Math.sin(w*2),a*-.05*Math.sin(w),a*.03*Math.cos(w)];add.head=[add.head[0]-a*.02*Math.sin(w*2),add.head[1]-a*.04*Math.sin(w),add.head[2]];g.x.root[1]+=a*this.bob*Math.sin(w*2)*.12})}
  // go(to [x,y,z], final yaw, speed) -> seconds; the path leaves along the current heading
  go(to,yaw,speed=.85){const p0=this.root.position.clone(),p3=new T.Vector3(...to),y0=this.root.rotation.y,d=p0.distanceTo(p3);const dir=Math.atan2(p3.x-p0.x,p3.z-p0.z);const f=a=>new T.Vector3(Math.sin(a),0,Math.cos(a)).multiplyScalar(d*.38);const near=(a,b)=>b+Math.atan2(Math.sin(a-b),Math.cos(a-b));
    const L=d*1.12,D=Math.max(.7,L/speed+.35);this.mv={p0,p1:p0.clone().add(f(near((y0+near(dir,y0))/2,y0))),p2:p3.clone().sub(f(near((yaw+near(dir,yaw))/2,yaw))),p3,y0,y1:near(yaw,y0),t:0,D,last:p0.clone()};this.ampG=1;return D}
  update(dt){const m=this.mv;if(m){m.t=Math.min(m.D,m.t+dt);let u=m.t/m.D;u=u*u*(3-2*u);const v=1-u,p=new T.Vector3().addScaledVector(m.p0,v*v*v).addScaledVector(m.p1,3*v*v*u).addScaledVector(m.p2,3*v*u*u).addScaledVector(m.p3,u*u*u);
      const ey=u*u*(3-2*u);p.y=m.p0.y+(m.p3.y-m.p0.y)*ey+(Math.abs(m.p3.y-m.p0.y)>.05?.10*Math.sin(ey*Math.PI):0);const d=Math.hypot(p.x-m.last.x,p.z-m.last.z)+Math.abs(m.y1-m.y0)*.12*dt/m.D;this.ph=(this.ph+d/(this.stride*this.root.scale.x/.58))%1;m.last.copy(p);this.root.position.copy(p);
      const tx=v*v,ty=2*v*u,tz=u*u,q=new T.Vector3().addScaledVector(m.p1.clone().sub(m.p0),tx).addScaledVector(m.p2.clone().sub(m.p1),ty).addScaledVector(m.p3.clone().sub(m.p2),tz);let h=Math.atan2(q.x,q.z);h=m.y0+Math.atan2(Math.sin(h-m.y0),Math.cos(h-m.y0));const e=Math.min(1,u/.22),f=Math.max(0,(u-.72)/.28);let yw=m.y0+(h-m.y0)*e*e*(3-2*e);yw=yw+(m.y1-yw)*f*f*(3-2*f);this.root.rotation.y=yw;
      if(m.t>=m.D-.25)this.ampG=0;if(m.t>=m.D)this.mv=null}
    this.amp+=(this.ampG-this.amp)*(1-Math.exp(-dt*9))}}
