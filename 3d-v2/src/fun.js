// Slapstick kit for any animal on rig.js: jumps, somersaults, rolls, runs, squash and stretch, a wink, being bonked or dizzy.
// const m=fun(rig,{pivot:.55,gait:{...}}) ; steps in rig.play() can be functions: [t,r=>r.mv.jump({h:1,turns:1})]
// The mover drives ch.root in the space of its parent, so put ch.root into a group that holds the place and the scale.
import * as T from 'three/webgpu';
const ss=u=>u*u*(3-2*u),TAU=Math.PI*2,sat=u=>Math.max(0,Math.min(1,u));
export function fun(r,{pivot=.55,gait={}}={}){
  const ch=r.ch,root=ch.root,G={x:.24,y:.07,z:.10,stride:.26,lift:.17,hx:.44,hy:.66,hz:.26,swing:.26,rate:2.6,f4:{},...gait},F={fx:.33,fy:.06,fz:-.02,fs:.17,fl:.09,hx:.26,hy:.045,hz:.62,hs:.17,hl:.10,bob:.03,...G.f4},pv=new T.Vector3,q=new T.Quaternion,q2=new T.Quaternion,e=new T.Euler;
  const m=r.mv={x:0,z:0,y:0,yaw:0,face:0,faceK:7,sq:0,sv:0,clips:[],run_:0,runG:0,rate:G.rate,carry:0,four:0,lie:0,lieG:0,ph:0,dizzy:0,wink:0,winkS:1,bonk:0,shiver:0,hide:false,ground:()=>0,tilt:0,
    kick(v){m.sv+=v},
    // hop to (x,z) with an arc; turns>0 rolls forward, axis 'z' cartwheels
    jump({d=.8,h=.5,x=m.x,z=m.z,turns=0,axis='x',to=null,land=true,ease=0}={}){const x0=m.x,z0=m.z,y0=m.at??m.ground(x0,z0),y1=to??m.ground(x,z);m.sv+=2.6;m.clips.push({t:0,d,f(u,o){m.x=x0+(x-x0)*u;m.z=z0+(z-z0)*u;o.y+=y0+(y1-y0)*u+4*h*u*(1-u);o.g=1;const w=ease?u:ss(sat(u*1.12-.04));o['r'+axis]+=turns*TAU*w},end(){if(land)m.sv-=3.4;m.at=to}});return d},
    // roll along the ground as a ball
    roll({x,z=m.z,d=.8,turns=1,hop=0}){const x0=m.x,z0=m.z;m.clips.push({t:0,d,f(u,o){const k=ss(u);m.x=x0+(x-x0)*k;m.z=z0+(z-z0)*k;o.rz-=turns*TAU*k;o.y+=hop*Math.abs(Math.sin(k*Math.PI*3))}});return d},
    // glide without steps, as on ice
    glide({x,z=m.z,d=1,ease=true}){const x0=m.x,z0=m.z;m.clips.push({t:0,d,f(u){const k=ease?1-(1-u)**2:u;m.x=x0+(x-x0)*k;m.z=z0+(z-z0)*k}});return d},
    // sink into or rise out of something soft
    sink({y,d=.4}){let y0=m.at??m.ground(m.x,m.z);m.clips.push({t:0,d,f(u){m.at=y0+((y??m.ground(m.x,m.z))-y0)*ss(u)},end(){m.at=y??null}});return d},
    // spin on the spot around x, y or z
    spin({axis='y',turns=1,d=1,ease=true}={}){m.clips.push({t:0,d,f(u,o){o['r'+axis]+=turns*TAU*(ease?ss(u):u*u)}});return d},
    run({path,speed=2.2,end,face=0,four=0}){m.at=null;m.four=four;m.rate=speed/(4*(four?F.fs:G.stride));let P=[[m.x,m.z],...path];if(P.length>2){const c=new T.CatmullRomCurve3(P.map(p=>new T.Vector3(p[0],0,p[1])),false,'centripetal');P=c.getPoints(P.length*7).map(v=>[v.x,v.z])}const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const D=L.at(-1),d=D/speed;m.runG=1;m.clips.push({t:0,d,f(u){const s=u*D;let i=1;while(i<P.length-1&&L[i]<s)i++;const k=(s-L[i-1])/Math.max(1e-6,L[i]-L[i-1]);m.x=P[i-1][0]+(P[i][0]-P[i-1][0])*k;m.z=P[i-1][1]+(P[i][1]-P[i-1][1])*k;const a=Math.atan2(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);m.face+=Math.atan2(Math.sin(a-m.face),Math.cos(a-m.face))},end(){m.runG=0;m.face=face;end?.()}});return d},
    place(x,z){m.x=x;m.z=z},stop(){m.clips.length=0;m.runG=0;m.face=0;m.at=null;m.carry=0;m.four=0;m.dizzy=m.shiver=m.bonk=0;m.lieG=0},
    update(dt){const o={y:0,rx:0,ry:0,rz:0,g:0};for(const c of m.clips.slice()){c.t+=dt;const u=Math.min(1,c.t/c.d);c.f(u,o);if(u>=1){m.clips.splice(m.clips.indexOf(c),1);c.end?.()}}
      const n=Math.max(1,Math.ceil(dt/.01)),h=dt/n;for(let i=0;i<n;i++){m.sv+=(-190*m.sq-13*m.sv)*h;m.sq+=m.sv*h}const sq=Math.max(-.30,Math.min(.28,m.sq));
      let df=m.face-m.yaw;df=Math.atan2(Math.sin(df),Math.cos(df));m.lie+=(m.lieG-m.lie)*(1-Math.exp(-dt*5));m.yaw+=df*(1-Math.exp(-dt*m.faceK));m.run_+=(m.runG-m.run_)*(1-Math.exp(-dt*9));m.ph+=dt*m.rate*TAU*m.run_;m.dizzy=Math.max(0,m.dizzy-dt);m.bonk*=Math.exp(-dt*5);m.shiver*=Math.exp(-dt*1.6);m.wink=Math.max(0,m.wink-dt);
      const gy=o.g?0:(m.at??m.ground(m.x,m.z));const y=o.y+gy+m.run_*Math.abs(Math.sin(m.ph))*(m.four?F.bob:Math.min(.07,.024*m.rate+.012)),sy=1+sq,sx=1-sq*.55;m.y=y;
      q.setFromEuler(e.set(0,m.yaw+(m.base||0)+o.ry+.16*m.shiver*Math.sin(r.t*46),0));q2.setFromEuler(e.set(o.rx+m.lie,0,o.rz+m.run_*(m.four?.05:.07)*Math.sin(m.ph)));q.multiply(q2);root.quaternion.copy(q);root.scale.set(sx,sy,sx);pv.set(0,pivot*sy,0).applyQuaternion(q);root.position.set(m.x-pv.x,y+pivot*sy-pv.y,m.z-pv.z)}};
  r.layers.push((_,add,t)=>{const w=m.run_;if(w>.01){const mix=(k,a)=>{const x=r.x[k],v=r.v[k];if(!x)return;for(let i=0;i<3;i++){x[i]+=(a[i]-x[i])*Math.min(1,w*1.2)*.75;v[i]=0}};for(const [S,s,p] of[['L',1,m.ph],['R',-1,m.ph+Math.PI]]){const c=Math.cos(p),n=Math.sin(p);if(m.four){const c2=-c,n2=-n;mix('foot'+S,[s*F.fx,F.fy+F.fl*Math.max(0,n),F.fz-F.fs*c]);mix('foot'+S+'Rot',[1.45-.3*Math.max(0,n),s*.2,0]);mix('hand'+S,[s*F.hx,F.hy+F.hl*Math.max(0,n2),F.hz-F.hs*c2]);continue}mix('foot'+S,[s*G.x,G.y+G.lift*Math.max(0,n),G.z+G.stride*-c]);mix('foot'+S+'Rot',[1.45-.5*Math.max(0,n)+.25*c,s*.12,0]);if(!m.carry)mix('hand'+S,[s*G.hx,G.hy+.10*c,G.hz+G.swing*c])}if(!m.four)add.chest[1]+=(m.carry?.07:.16)*w*Math.cos(m.ph);add.head[1]-=.10*w*Math.cos(m.ph)}
    if(m.dizzy>0){const k=Math.min(1,m.dizzy);add.head[2]+=.24*k*Math.sin(t*5);add.head[0]+=.12*k*Math.cos(t*5);add.chest[2]+=.10*k*Math.sin(t*5-.6);r.lx=.42*k*Math.cos(t*11);r.ly=.36*k*Math.sin(t*11)}
    add.head[0]+=.42*m.bonk;add.neck[0]+=.20*m.bonk;if(m.shiver>.02){add.head[2]+=.30*m.shiver*Math.sin(t*46);add.chest[2]+=.12*m.shiver*Math.sin(t*46+1)}});
  // one eye shut, the other wide
  const af=ch.applyFace;ch.applyFace=function(){if(m.bonk>.25)this.lid=Math.max(this.lid,Math.min(1,m.bonk*1.6));af.call(this);if(m.wink>0){const c=Math.min(1,Math.sin(Math.min(1,m.wink/m.wd)*Math.PI)*2.2);for(const E of this.eyes)if(E.s==m.winkS){E.gu.rotation.x=-.78+1.10*c+(1-c)*(E.gu.rotation.x+.78);E.gd.rotation.x+=(.24-E.gd.rotation.x)*c}}};
  m.doWink=(s=1,d=.75)=>{m.winkS=s;m.wd=m.wink=d};
  const up=r.update.bind(r);r.update=dt=>{dt=Math.min(dt,.05);m.update(dt);up(dt)};return m}

// Way round furniture: circles [x,z,r] in the same space as the points; walls are kept clear by the way points of the home itself
export function route(a,b,circles,pad=.1){let P=[a,b];for(let n=0;n<6;n++){let hit=null;for(let i=0;i<P.length-1&&!hit;i++){const [x0,z0]=P[i],[x1,z1]=P[i+1],dx=x1-x0,dz=z1-z0,L=dx*dx+dz*dz||1e-6;for(const c of circles){const R=c[2]+pad;if(Math.hypot(c[0]-b[0],c[1]-b[1])<R||Math.hypot(c[0]-a[0],c[1]-a[1])<R)continue;const u=((c[0]-x0)*dx+(c[1]-z0)*dz)/L;if(u<=.02||u>=.98)continue;const px=x0+dx*u,pz=z0+dz*u,d=Math.hypot(px-c[0],pz-c[1]);if(d<R-1e-3){let nx=px-c[0],nz=pz-c[1];if(d<1e-3){nx=-dz;nz=dx}const l=Math.hypot(nx,nz);hit=[i+1,[c[0]+nx/l*(R+.04),c[1]+nz/l*(R+.04)]];break}}}if(!hit)break;P.splice(hit[0],0,hit[1])}return P.slice(1)}

// A small score for one activity: walk there, take a pose, do something, all on the clock of the rig.
// const s=score(rig,{H,k,circles,gates,stand,crawl}); s.go(x,z).pose(P.sit,1).run(()=>...).wait(2); s.play(end). Places are in metres of the home.
export function score(r,{H,k,circles=()=>[],stand,crawl,via}){const m=r.mv,W=(x,z)=>[(x-H.position.x)/k,(z-H.position.z)/k];let t=0,at=[H.position.x+m.x*k,H.position.z+m.z*k];const L=[];
  const s={L,get t(){return t},wait(d){t+=d;return s},f(fn,d=0){L.push([t,fn]);t+=d;return s},ev(n,a,d=0){return s.f(()=>r.ev?.(n,a),d)},pose(p,d=0){L.push([t,p]);t+=d;return s},at(dt,x){L.push([t+dt,x]);return s},
    go(x,z,{speed=1.35,face=0,four=0,carry=0,hold=null,straight=0}={}){const P=straight?[[x,z]]:via?via(at,[x,z],circles()):route(at,[x,z],circles());let D=0,q=at;for(const p of P){D+=Math.hypot(p[0]-q[0],p[1]-q[1]);q=p}at=[x,z];if(D<.04){L.push([t,()=>{m.face=face}]);return s}const d=D/speed*1.04;if(D>.25)L.push([t,four?crawl:hold?{...stand,...hold}:stand]);L.push([t+.18,()=>{m.carry=carry;m.run({path:P.map(p=>W(...p)),speed:D/k/d,face,four})}]);t+=d+.30;return s},
    // for jumps and glides that change the place themselves
    to(x,z){at=[x,z];return W(x,z)},W,play(end,opt){L.push([t,()=>end()]);r.play(L);return t}};return s}

// A thing that can be held, thrown and put back. It never disappears: whatever happens, home() brings it to its place.
export class Prop{constructor(o,home,{size=1,hidden=false,q}={}){this.o=o;this.h=home.clone();this.hq=(q||o.quaternion).clone();this.size=size;this.hid=hidden;this.p=home.clone();this.q=this.hq.clone();this.mode='rest';this.b=1;this.s=hidden?0:1;this.sg=this.s;this.fp=home.clone();this.fq=this.hq.clone();this.apply()}
  hold(f){this.fp.copy(this.p);this.fq.copy(this.q);this.f=f;this.mode='held';this.b=0;this.sg=1;return this}
  fly(to,{d=.6,h=.5,spin=0,then,q}={}){this.fp.copy(this.p);this.fq.copy(this.q);this.to=to.clone();this.tq=q||this.hq;this.d=d;this.hh=h;this.spin=spin;this.then=then;this.t=0;this.mode='fly';this.sg=1;return this}
  roll(to,{d=1,r=.12,then}={}){this.fly(to,{d,h:0,then});this.rr=r;return this}
  put(p,q){this.p.copy(p);if(q)this.q.copy(q);this.mode='rest';this.apply();return this}
  home(d=.45){if(this.p.distanceTo(this.h)<.02&&this.mode=='rest'){this.sg=this.hid?0:1;return}this.fly(this.h,{d,h:.35,then:()=>{this.sg=this.hid?0:1}});this.rr=0}
  reset(){this.mode='rest';this.p.copy(this.h);this.q.copy(this.hq);this.s=this.sg=this.hid?0:1;this.rr=0;this.apply()}
  apply(){this.o.position.copy(this.p);this.o.quaternion.copy(this.q);this.o.scale.setScalar(Math.max(1e-4,this.s*this.size))}
  update(dt){this.s+=(this.sg-this.s)*(1-Math.exp(-dt*12));if(this.mode=='held'){this.b=Math.min(1,this.b+dt*4.5);const [p,q]=this.f(),e=ss(this.b);if(this.b<1){this.p.lerpVectors(this.fp,p,e);this.p.y+=.10*Math.sin(Math.PI*e);if(q)this.q.slerpQuaternions(this.fq,q,e)}else{this.p.copy(p);if(q)this.q.copy(q)}}
    else if(this.mode=='fly'){this.t+=dt;const u=Math.min(1,this.t/this.d),k=this.rr?1-(1-u)**1.6:u;this.p.lerpVectors(this.fp,this.to,k);this.p.y+=4*this.hh*u*(1-u);if(this.rr){const dx=this.to.x-this.fp.x,dz=this.to.z-this.fp.z,D=Math.hypot(dx,dz);if(D>.01){PV.set(dz/D,0,-dx/D);PQ.setFromAxisAngle(PV,D*k/this.rr);this.q.copy(PQ).multiply(this.fq)}}else{this.q.slerpQuaternions(this.fq,this.tq,ss(u));if(this.spin){PV.set(1,0,.3).normalize();this.q.premultiply(PQ.setFromAxisAngle(PV,this.spin*u*TAU))}}if(u>=1){this.mode='rest';this.rr=0;const f=this.then;this.then=null;f?.()}}this.apply()}}
const PV=new T.Vector3,PQ=new T.Quaternion;

// height of the walkable ground, sampled from up-facing vertices of a few meshes; hole-free grid
export function groundOf(meshes,{lo=[-5,-2],hi=[5,4],cell=.12,top=.8}={}){const nx=Math.ceil((hi[0]-lo[0])/cell)+1,nz=Math.ceil((hi[1]-lo[1])/cell)+1,H=new Float32Array(nx*nz).fill(-9);for(const m of meshes){if(!m)continue;const P=m.geometry.attributes.position,N=m.geometry.attributes.normal;for(let i=0;i<P.count;i++){const y=P.getY(i);if(N.getY(i)<.45||y>top)continue;const x=Math.round((P.getX(i)-lo[0])/cell),z=Math.round((P.getZ(i)-lo[1])/cell);if(x<0||z<0||x>=nx||z>=nz)continue;const k=z*nx+x;if(y>H[k])H[k]=y}}
  for(let p=0;p<12;p++){const O=H.slice();for(let z=0;z<nz;z++)for(let x=0;x<nx;x++){const k=z*nx+x;if(O[k]>-9)continue;let s=0,c=0;for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Z=z+b;if(X>=0&&Z>=0&&X<nx&&Z<nz&&O[Z*nx+X]>-9){s+=O[Z*nx+X];c++}}if(c)H[k]=s/c}}
  return(x,z)=>{const u=Math.max(0,Math.min(nx-1.001,(x-lo[0])/cell)),v=Math.max(0,Math.min(nz-1.001,(z-lo[1])/cell)),i=u|0,j=v|0,a=u-i,b=v-j,g=(X,Z)=>H[Z*nx+X];return(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b}}
