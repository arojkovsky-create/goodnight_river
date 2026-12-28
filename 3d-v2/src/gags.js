// Tricks for four-legged friends: springy jumps, somersaults, galloping along a path, winks, and the farm's own hay and petals.
import * as T from 'three/webgpu';import {vec3,normalWorld,dot,normalize,abs} from 'three/tsl';import {makeFx,acro,wink,ease} from './fx.js';
export {ease};
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),R=(a=1,b)=>b===undefined?Math.random()*a:a+Math.random()*(b-a),pick=a=>a[Math.random()*a.length|0];
const leaf=()=>{const m=new T.MeshBasicNodeMaterial({side:T.DoubleSide,fog:false});m.colorNode=vec3(1).mul(abs(dot(normalWorld,normalize(vec3(-.3,.75,.6)))).mul(.6).add(.40));return m};
const petal=()=>{const g=new T.SphereGeometry(1,12,8).scale(1,.12,.72),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);p.setXYZ(i,x,p.getY(i)+x*x*.35+z*z*.25,z*(1-.30*x))}g.computeVertexNormals();return g};
export function farmFx(app,snd,floor=.02){
  let mute=false;const fx=makeFx(app,{snd:n=>{if(!mute)snd(n)},def:{hay:[()=>new T.TubeGeometry(new T.QuadraticBezierCurve3(V(-1,0,0),V(0,.3,.1),V(1,0,0)),6,.035,4),leaf,200],petal:[petal,leaf,120]}});
  const has=k=>{try{fx.add(k,{p:[0,-9,0],life:.3,s:.001});return k}catch(e){return 'paper'}};
  // one grain of everything under the floor, so all shaders are ready before the first trick
  for(const k of['paper','ribbon','spark','heart','star','note','bubble','drop','puff'])has(k);
  const fling=(k0,c)=>{const k=has(k0);return (p,{n=70,dir=[0,1,0],v=3,wide=1.6,s=.11,life=3.4,fl=.8,g=3,d=1.5}={})=>{for(let i=0;i<n;i++){const q=p.isVector3?p.clone():V(...p),a=R(6.283),r=Math.sqrt(R())*wide,e=R(.45,1)*v;fx.add(k,{p:q.add(V(R(-.12,.12),R(-.06,.06),R(-.12,.12))),v:V(dir[0]*e+Math.cos(a)*r,dir[1]*e+R(-.3,.3)*wide,dir[2]*e+Math.sin(a)*r),c:pick(c),life:life*R(.7,1.2),s:s*R(.6,1.3),g,d,fl,w:R(3,9),floor})}}};
  fx.hay=fling('hay',['#e6b04c','#f4cc70','#c98f34','#ffdf8c']);const pt=fling('petal',['#ffa3bd','#ffc9d8','#ff7fa6','#fff2f2']);fx.petals=(p,o={})=>pt(p,{n:26,v:1.8,wide:.9,s:.045,fl:1.3,g:1.1,...o});
  // clear() forgets everything that was planned (a new evening begins)
  const af=fx.after;let ep=0;fx.after=(t,f)=>{const e=ep;af(t,()=>{if(e==ep)f()})};fx.clear=()=>{ep++;mute=true;for(let i=0;i<90;i++)fx.update(.1);mute=false;fx.flash.setRGB(0,0,0)};return fx}
// a small stage director. A game is a generator: yield a number to wait seconds, a function to wait until it is true.
export class Director{constructor(){this.g=null;this.w=0}get on(){return!!this.g}
  run(gen,end){this.g=gen;this.end=end;this.w=this.wt=0}
  stop(){this.g=null;this.end=null}
  tick(dt){if(!this.g)return;if(typeof this.w=='function'){this.wt=(this.wt||0)+dt;if(!this.w()&&this.wt<14)return;this.w=this.wt=0}else if((this.w-=dt)>0)return;const g=this.g,r=g.next();if(this.g!=g)return;if(r.done){const e=this.end;this.g=this.end=null;e?.()}else this.w=r.value||0}}
export function tricks(app,b,g,{mid=.7,stand,stride=.55,lift=.16}){
  const a=acro(b.root,mid),run={c:null,s:0,L:0,v:0,ph:0,amp:0,w:0,turn:0};let wk=0,wkG=0,wkS='L';const home=a.at.clone();
  // two gaits blended by run.w: 0 gallop (hind pair pushes, front pair catches), 1 walk (four beats, three hooves on the ground)
  const GA=[['handL',.0,.25],['handR',.10,.75],['footL',.50,.0],['footR',.60,.5]];const mx=(a,b,u)=>a+(b-a)*u;
  g.layers.push((g,add,t)=>{const A=run.amp;if(A<.01)return;const W=run.w,w=run.ph*6.2832,D=mx(.42,.64,W),lf=lift*mx(1,.55,W)*mx(1,.7,run.turn),st=stride*mx(1,.80,W)*mx(1,.15,run.turn);
    for(const [k,o0,o1] of GA){const o=W>.5?o1:o0,u=(run.ph+o)%1,q=stand[k];let z,y;if(u<D){z=.5-u/D;y=0}else{const v=(u-D)/(1-D);z=-.5+v*v*(3-2*v);y=Math.sin(v*Math.PI)}
      const x=g.x[k],p=[q[0],q[1]+y*lf,q[2]+z*st];for(let i=0;i<3;i++)x[i]+=(p[i]-x[i])*A;const r=g.x[k+'Rot'];if(r)r[0]=A*y*(z<0?.8:-.3)}
    const G=1-W;add.hips=[.13*Math.sin(w+.6)*A*G,.05*Math.sin(w)*A*W,.045*Math.cos(w)*A*W];add.chest=[add.chest[0]-.10*Math.sin(w+.2)*A*G,add.chest[1]-.05*Math.sin(w)*A*W,add.chest[2]-.03*Math.cos(w)*A*W];
    add.neck=[add.neck[0]+(.09*Math.sin(w+1.4)*G+.045*Math.sin(w*2+.8)*W)*A,add.neck[1]-.03*Math.sin(w)*A*W,0];g.x.root[1]+=A*.012*Math.sin(w*2)});
  // the head looks for a point: aimAt = () => Vector3 or null
  let ax=0,ay=0,aim=0;const hv=V();g.layers.push((g,add)=>{if(aim<.01)return;add.neck[0]+=ax*.45*aim;add.neck[1]+=ay*.45*aim;add.head[0]+=ax*.5*aim;add.head[1]+=ay*.5*aim});
  const T_=(t,d,f)=>a.tw(t,d,(u,q)=>f(u,q));
  const me={a,home,run,
    // crouch, fly, land; dx,dz move the animal for good; onLand is called on the ground
    jump(t,{h=.5,dur=.62,flip=0,spin=0,roll=0,to=null,sq=.15,land}={}){let p0=null;T_(t,.22,(u,q)=>{q.sq=sq*ease.out(u)});T_(t+.22,.10,(u,q)=>{q.sq=sq*(1-u)-.09*u});
      T_(t+.22,dur,(u,q)=>{p0=p0||a.at.clone();const e=ease.io(u);if(to){a.at.x=p0.x+(to[0]-p0.x)*u;a.at.z=p0.z+(to[2]-p0.z)*u;a.at.y=p0.y+(to[1]-p0.y)*u}q.y=h*ease.arc(u);q.flip=flip*6.2832*e;q.spin=(q.sp0||0)+spin*6.2832*e;q.roll=roll*Math.sin(u*Math.PI);if(u>.18&&u<1)q.sq=-.09*(1-ease.io(Math.min(1,(u-.18)/.5)));if(u>=1){q.y=q.flip=q.roll=0;q.spin=q.sp0||0;land?.()}});
      T_(t+.22+dur,.30,(u,q)=>{q.sq=sq*1.15*Math.sin(Math.min(1,u*1.25)*Math.PI)*(1-u*.4);if(u>=1)q.sq=0});return t+.22+dur},
    twirl(t,dur,n){T_(t,dur,(u,q)=>{q.spin=n*6.2832*ease.io(u);if(u>=1)q.spin=0})},
    wink(side='L',on=true){wkS=side;wkG=on?1:0},
    aimAt:null,reach:0,
    walk(pts,{speed=.95,...o}={}){return me.gallop(pts,{speed,walk:1,...o})},
    gallop(pts,{speed=2.6,done,walk=0}={}){const c=new T.CatmullRomCurve3([a.at.clone(),...pts.map(p=>V(...p))],false,'centripetal');Object.assign(run,{c,L:c.getLength(),s:0,v:0,speed,done,w:walk,turn:0});return ()=>!run.c},
    place(p){a.at.set(...p)},stop(){a.stop();run.c=null;run.amp=0;wkG=0;me.aimAt=null;a.at.copy(home)},halt(){run.c=null;me.aimAt=null;wkG=0},
    // returns the yaw to use this frame
    move(yaw,dt){const m=run;let go=0;if(m.c){const left=m.L-m.s;m.v=Math.min(m.speed,m.v+dt*(m.w?2.2:7),m.w?.18+left*2.2:9);m.s+=m.v*dt;const u=Math.min(1,m.s/m.L);m.c.getPointAt(u,a.at);const d=m.c.getTangentAt(u),h=Math.atan2(d.x,d.z),dy=Math.atan2(Math.sin(h-yaw),Math.cos(h-yaw)),s=dy*(1-Math.exp(-dt*(m.w?5:12)));yaw+=m.w?Math.max(-dt*3.2,Math.min(dt*3.2,s)):s;
          const sc=b.root.scale.x,D=m.w?.64:.42;m.ph+=m.v*dt*D/(stride*(m.w?.80:1)*sc);go=1;if(u>=1){m.c=null;m.done?.()}m.turn+=(0-m.turn)*Math.min(1,dt*8)}
      else{const dy=Math.atan2(Math.sin(yaw-(m.y0??yaw)),Math.cos(yaw-(m.y0??yaw)))/Math.max(dt,.001);if(Math.abs(dy)>.35&&a.y<.01&&me.steps!==false){go=Math.min(1,Math.abs(dy)*.9);m.turn=1;m.w=1;m.ph+=Math.min(1.6,.7+Math.abs(dy)*.35)*dt}}
      m.y0=yaw;m.amp+=(go-m.amp)*(1-Math.exp(-dt*(go?12:8)));return yaw},
    after(yaw,dt){a.apply(yaw,dt);const p=me.aimAt?.();if(p){const H=b.B.head;H.getWorldPosition(hv);const dx=p.x-hv.x,dy=p.y-hv.y-.05,dz=p.z-hv.z;let y=Math.atan2(dx,dz)-yaw;y=Math.atan2(Math.sin(y),Math.cos(y));const k=1-Math.exp(-dt*7);ay+=(Math.max(-1.25,Math.min(1.25,y))-ay)*k;ax+=(Math.max(-.7,Math.min(1.1,-Math.atan2(dy,Math.hypot(dx,dz))))-ax)*k}aim+=((p?1:0)-aim)*(1-Math.exp(-dt*6));wk+=(wkG-wk)*(1-Math.exp(-dt*16));wink(b,wk,wkS)}};
  return me}
export const at=(b,o,x,y,z)=>b.B[o].localToWorld(V(x,y,z));
// a guest from Matyusha's version enjoys the effects of this home too: greet(fx), laugh(fx) add the show, show is the wide view with some sky
export function guestFun(app,a,fx,{greet,laugh,show,wide,snd=()=>{}}){
  const A=a.g.actInfo||{},H=a.g.ch.root.parent,box=new T.Box3().setFromObject(H),hh=(box.max.y-box.min.y)/2,free=!A.seat&&!A.swims,ac=free?acro(H,hh/H.scale.x):null;const g0=a.D.greet,l0=a.D.laugh;let on=false;
  a.D.greet=()=>{g0();greet?.()};
  a.D.laugh=()=>{l0();app.look(...show);snd('jump');if(ac){on=true;ac.at.copy(H.position);ac.tw(0,.2,(u,q)=>{q.sq=.14*u});ac.tw(.2,.9,(u,q)=>{q.sq=.14*(1-Math.min(1,u*5));q.y=1.05*ease.arc(u);q.flip=-6.2832*ease.io(u);if(u>=1){q.y=q.flip=0;snd('land')}});ac.tw(1.1,.3,(u,q)=>{q.sq=.16*Math.sin(u*Math.PI);if(u>=1){q.sq=0;fx.after(.02,()=>{on=false;H.position.copy(ac.at);H.scale.setScalar(H.scale.y)})}})}
    fx.after(1.1,laugh);fx.after(5.5,()=>{if(a.state=='full'||a.state=='busy'||a.state=='play')app.look(...wide)})};
  app.upd.push((t,dt)=>{if(on)ac.apply(H.rotation.y,dt);fx.update(dt)});return a}

// a rose or an apple in the air: from p to q with a hop, u 0..1
export const arc=(o,p,q,h,u)=>{o.position.lerpVectors(p,q,u);o.position.y+=4*h*u*(1-u)};
const mix3=(L)=>{const P=[],N=[],C=[];for(const [g0,c] of L){const g=g0.index?g0.toNonIndexed():g0,k=new T.Color(c),n=g.attributes.position.count;P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);for(let i=0;i<n;i++)C.push(k.r,k.g,k.b)}const g=new T.BufferGeometry;for(const [k,a] of[['position',P],['normal',N],['color',C]])g.setAttribute(k,new T.Float32BufferAttribute(a,3));return g};
const solid=(g,L,o={})=>{const m=new T.MeshPhysicalNodeMaterial({vertexColors:true,roughness:.6,side:T.DoubleSide,...o});m.lightsNode=L;const q=new T.Mesh(g,m);q.castShadow=true;return q};
// one garden rose with a stem and two leaves; the stem lies along x, so it can be held between the lips
export function rose(L){const G=[],pt=(a,r,t,k)=>{const g=petal().scale(.055*k,.055*k,.060*k);g.rotateZ(1.25-t);g.translate(r,.02*t,0);g.rotateY(a);return g};for(let i=0;i<15;i++){const u=i/14;G.push([pt(i*2.4,.008+.040*u,.1+u*1.1,.62+.5*u),['#c93a5c','#dc5876','#f08ba0','#f7b3bd'][Math.min(3,u*4|0)]])}
  const st=new T.TubeGeometry(new T.CatmullRomCurve3([V(0,-.02,0),V(.01,-.18,.01),V(-.01,-.36,0)]),14,.009,7);G.push([st,'#4d7a34']);for(const s of[1,-1]){const l=petal().scale(.06,.05,.045);l.translate(.06,0,0);l.rotateZ(.5);if(s<0)l.rotateY(Math.PI);l.translate(0,-.17+s*.03,0);G.push([l,'#5d9040'])}
  const m=solid(mix3(G),L);m.geometry.rotateZ(-Math.PI/2);return m}
// a butterfly with curved wings; fly(t) flaps them
export function butterfly(L){const B=new T.Group,w=(s,up)=>{const g=new T.SphereGeometry(1,14,10),p=g.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)*.5+.5,z=p.getZ(i),k=up?1:.72;p.setXYZ(i,x*.115*k,p.getY(i)*.004+x*x*.018,(z*(.32+.68*x)*.060+(up?.040:-.045)*(.3+x*.9))*k*1.05)}g.computeVertexNormals();if(s<0){g.scale(-1,1,1)}return g};
  const sp=(s,x,z,r,c)=>[new T.SphereGeometry(r,10,8).scale(1,.35,1).translate(s*x,.011+x*x*.9,z),c],W=[1,-1].map(s=>{const m=solid(mix3([[w(s,1),'#ff9a3c'],[w(s,0),'#ff6f9a'],sp(s,.078,.052,.016,'#fff0b0'),sp(s,.050,-.045,.011,'#ffe0f0')]),L,{emissive:0x5a2a18,roughness:.5});B.add(m);return m});
  const an=s=>new T.TubeGeometry(new T.QuadraticBezierCurve3(V(0,.006,.05),V(s*.012,.03,.075),V(s*.03,.035,.10)),8,.0022,5);B.add(solid(mix3([[new T.CapsuleGeometry(.0085,.075,5,10).rotateX(Math.PI/2),'#4a2c20'],[new T.SphereGeometry(.013,12,9).translate(0,.004,.05),'#5a3626'],[an(1),'#4a2c20'],[an(-1),'#4a2c20']]),L));
  B.scale.setScalar(1.5);B.flap=(t,k=1)=>{const a=.25+.95*k*Math.sin(t*(k>.5?19:3));W[0].rotation.z=a;W[1].rotation.z=-a};return B}
