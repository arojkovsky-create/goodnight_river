// Tricks for four-legged friends: springy jumps, somersaults, galloping along a path, winks, and the farm's own hay and petals.
import * as T from 'three/webgpu';import {vec3,normalWorld,dot,normalize,abs} from 'three/tsl';import {makeFx,acro,wink,ease} from './fx.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0];
const leaf=()=>{const m=new T.MeshBasicNodeMaterial({side:T.DoubleSide,fog:false});m.colorNode=vec3(1).mul(abs(dot(normalWorld,normalize(vec3(-.3,.75,.6)))).mul(.6).add(.40));return m};
const petal=()=>{const g=new T.SphereGeometry(1,12,8).scale(1,.12,.72),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setXYZ(i,x,p.getY(i)+x*x*.35+z*z*.25,z*(1-.30*x))}g.computeVertexNormals();return g};
export function farmFx(app,snd,floor=.02){
  const fx=makeFx(app,{snd,def:{hay:[()=>new T.TubeGeometry(new T.QuadraticBezierCurve3(V(-1,0,0),V(0,.3,.1),V(1,0,0)),6,.035,4),leaf,200],petal:[petal,leaf,120]}});
  const has=k=>{try{fx.add(k,{p:[0,-9,0],life:.3,s:.001});return k}catch(e){return 'paper'}};
  // one grain of everything under the floor, so all shaders are ready before the first trick
  for(const k of['paper','ribbon','spark','heart','star','note','bubble','drop','puff'])has(k);
  const fling=(k0,c)=>{const k=has(k0);return (p,{n=70,dir=[0,1,0],v=3,wide=1.6,s=.11,life=3.4,fl=.8,g=3,d=1.5}={})=>{for(let i=0;i<n;i++){const q=p.isVector3?p.clone():V(...p),a=R(6.283),r=Math.sqrt(R())*wide,e=R(.45,1)*v;fx.add(k,{p:q.add(V(R(-.12,.12),R(-.06,.06),R(-.12,.12))),v:V(dir[0]*e+Math.cos(a)*r,dir[1]*e+R(-.3,.3)*wide,dir[2]*e+Math.sin(a)*r),c:pick(c),life:life*R(.7,1.2),s:s*R(.6,1.3),g,d,fl,w:R(3,9),floor})}}};
  fx.hay=fling('hay',['#e6b04c','#f4cc70','#c98f34','#ffdf8c']);const pt=fling('petal',['#ffa3bd','#ffc9d8','#ff7fa6','#fff2f2']);fx.petals=(p,o={})=>pt(p,{n:26,v:1.8,wide:.9,s:.045,fl:1.3,g:1.1,...o});return fx}
export function tricks(app,b,g,{mid=.7,stand,stride=.55,lift=.16}){
  const a=acro(b.root,mid),run={c:null,s:0,L:0,v:0,ph:0,amp:0};let wk=0,wkG=0,wkS='L';const home=a.at.clone();
  // gallop: hind pair pushes, front pair catches, the back rocks in between
  g.layers.push((g,add,t)=>{const A=run.amp;if(A<.01)return;const w=run.ph*6.2832;for(const [k,o] of [['handL',.0],['handR',.10],['footL',.50],['footR',.60]]){const u=(run.ph+o)%1,q=stand[k];let z,y;if(u<.42){z=.5-u/.42;y=0}else{const v=(u-.42)/.58;z=-.5+v*v*(3-2*v);y=Math.sin(v*Math.PI)}
      const x=g.x[k],p=[q[0],q[1]+y*lift,q[2]+z*stride];for(let i=0;i<3;i++)x[i]+=(p[i]-x[i])*A;const r=g.x[k+'Rot'];if(r)r[0]=A*y*(z<0?.8:-.3)}
    add.hips=[.13*Math.sin(w+.6)*A,0,0];add.chest=[add.chest[0]-.10*Math.sin(w+.2)*A,0,0];add.neck=[add.neck[0]+.09*Math.sin(w+1.4)*A,0,0];g.x.root[1]+=A*.012*Math.sin(w*2)});
  const T_=(t,d,f)=>a.tw(t,d,(u,q)=>f(u,q));
  const me={a,home,run,
    // crouch, fly, land; dx,dz move the animal for good; onLand is called on the ground
    jump(t,{h=.5,dur=.62,flip=0,spin=0,roll=0,to=null,sq=.15,land}={}){let p0=null;T_(t,.22,(u,q)=>{q.sq=sq*ease.out(u)});T_(t+.22,.10,(u,q)=>{q.sq=sq*(1-u)-.09*u});
      T_(t+.22,dur,(u,q)=>{p0=p0||a.at.clone();const e=ease.io(u);if(to){a.at.x=p0.x+(to[0]-p0.x)*u;a.at.z=p0.z+(to[2]-p0.z)*u;a.at.y=p0.y+(to[1]-p0.y)*u}q.y=h*ease.arc(u);q.flip=flip*6.2832*e;q.spin=(q.sp0||0)+spin*6.2832*e;q.roll=roll*Math.sin(u*Math.PI);if(u>.18&&u<1)q.sq=-.09*(1-ease.io(Math.min(1,(u-.18)/.5)));if(u>=1){q.y=q.flip=q.roll=0;q.spin=q.sp0||0;land?.()}});
      T_(t+.22+dur,.30,(u,q)=>{q.sq=sq*1.15*Math.sin(Math.min(1,u*1.25)*Math.PI)*(1-u*.4);if(u>=1)q.sq=0});return t+.22+dur},
    twirl(t,dur,n){T_(t,dur,(u,q)=>{q.spin=n*6.2832*ease.io(u);if(u>=1)q.spin=0})},
    wink(side='L',on=true){wkS=side;wkG=on?1:0},
    gallop(pts,{speed=2.6,done}={}){const c=new T.CatmullRomCurve3([a.at.clone(),...pts.map(p=>V(...p))],false,'centripetal');Object.assign(run,{c,L:c.getLength(),s:0,v:0,speed,done})},
    place(p){a.at.set(...p)},stop(){a.stop();run.c=null;run.amp=0;wkG=0;a.at.copy(home)},
    // returns the yaw to use this frame
    move(yaw,dt){const m=run;if(m.c){m.v=Math.min(m.speed,m.v+dt*7);m.s+=m.v*dt;const u=Math.min(1,m.s/m.L);m.c.getPointAt(u,a.at);const d=m.c.getTangentAt(u),h=Math.atan2(d.x,d.z);yaw+=Math.atan2(Math.sin(h-yaw),Math.cos(h-yaw))*(1-Math.exp(-dt*12));m.ph+=m.v*dt/(stride*b.root.scale.x*2.1);if(u>=1){m.c=null;m.done?.()}}m.amp+=((m.c?1:0)-m.amp)*(1-Math.exp(-dt*12));return yaw},
    after(yaw,dt){a.apply(yaw,dt);wk+=(wkG-wk)*(1-Math.exp(-dt*16));wink(b,wk,wkS)}};
  return me}
export const at=(b,o,x,y,z)=>b.B[o].localToWorld(V(x,y,z));
// a guest from Matyusha's version enjoys the effects of this home too: greet(fx), laugh(fx) add the show, show is the wide view with some sky
export function guestFun(app,a,fx,{greet,laugh,show,wide,snd=()=>{}}){
  const A=a.g.actInfo||{},H=a.g.ch.root.parent,box=new T.Box3().setFromObject(H),hh=(box.max.y-box.min.y)/2,free=!A.seat&&!A.swims,ac=free?acro(H,hh/H.scale.x):null;const g0=a.D.greet,l0=a.D.laugh;let on=false;
  a.D.greet=()=>{g0();greet?.()};
  a.D.laugh=()=>{l0();app.look(...show);snd('jump');if(ac){on=true;ac.at.copy(H.position);ac.tw(0,.2,(u,q)=>{q.sq=.14*u});ac.tw(.2,.9,(u,q)=>{q.sq=.14*(1-Math.min(1,u*5));q.y=1.05*ease.arc(u);q.flip=-6.2832*ease.io(u);if(u>=1){q.y=q.flip=0;snd('land')}});ac.tw(1.1,.3,(u,q)=>{q.sq=.16*Math.sin(u*Math.PI);if(u>=1){q.sq=0;fx.after(.02,()=>{on=false;H.position.copy(ac.at);H.scale.setScalar(H.scale.y)})}})}
    fx.after(1.1,laugh);fx.after(5.5,()=>{if(a.state=='full'||a.state=='busy'||a.state=='play')app.look(...wide)})};
  app.upd.push((t,dt)=>{if(on)ac.apply(H.rotation.y,dt);fx.update(dt)});return a}
