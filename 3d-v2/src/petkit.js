// small helpers shared by the cat and dog scenes
import * as T from 'three/webgpu';
export const V=(x,y,z)=>new T.Vector3(x,y,z);
export const ear=(S,t=0)=>[[t,{['ear'+S]:[.1,0,S=='L'?-.45:.45]}],[t+.12,{['ear'+S]:[0,0,0]}]];
export const ease=(a,b,dt,k)=>a+(b-a)*(1-Math.exp(-dt*k));
// a ball that rolls to a goal and turns as it goes
export class Roller{constructor(o,r){this.o=o;this.r=r;this.v=V(0,0,0);this.goal=o.position.clone();this.k=26;this.d=7}
  kick(x,z){this.goal.x=x;this.goal.z=z}
  update(dt){const n=Math.max(1,Math.ceil(dt/.016)),h=dt/n,p=this.o.position;for(let i=0;i<n;i++){const ax=(this.goal.x-p.x)*this.k-this.v.x*this.d,az=(this.goal.z-p.z)*this.k-this.v.z*this.d;this.v.x+=ax*h;this.v.z+=az*h;const dx=this.v.x*h,dz=this.v.z*h,l=Math.hypot(dx,dz);p.x+=dx;p.z+=dz;if(l>1e-6)this.o.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(V(dz/l,0,-dx/l),l/this.r))}}}
