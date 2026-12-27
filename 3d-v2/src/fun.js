// Slapstick kit for any animal on rig.js: jumps, somersaults, rolls, runs, squash and stretch, a wink, being bonked or dizzy.
// const m=fun(rig,{pivot:.55,gait:{...}}) ; steps in rig.play() can be functions: [t,r=>r.mv.jump({h:1,turns:1})]
// The mover drives ch.root in the space of its parent, so put ch.root into a group that holds the place and the scale.
import * as T from 'three/webgpu';
const ss=u=>u*u*(3-2*u),TAU=Math.PI*2,sat=u=>Math.max(0,Math.min(1,u));
export function fun(r,{pivot=.55,gait={}}={}){
  const ch=r.ch,root=ch.root,G={x:.24,y:.07,z:.10,stride:.26,lift:.17,hx:.44,hy:.66,hz:.26,swing:.26,rate:2.6,...gait},pv=new T.Vector3,q=new T.Quaternion,q2=new T.Quaternion,e=new T.Euler;
  const m=r.mv={x:0,z:0,y:0,yaw:0,face:0,faceK:7,sq:0,sv:0,clips:[],run_:0,runG:0,ph:0,dizzy:0,wink:0,winkS:1,bonk:0,shiver:0,hide:false,ground:()=>0,tilt:0,
    kick(v){m.sv+=v},
    // hop to (x,z) with an arc; turns>0 rolls forward, axis 'z' cartwheels
    jump({d=.8,h=.5,x=m.x,z=m.z,turns=0,axis='x',to=null,land=true,ease=0}={}){const x0=m.x,z0=m.z,y0=m.at??m.ground(x0,z0),y1=to??m.ground(x,z);m.sv+=2.6;m.clips.push({t:0,d,f(u,o){m.x=x0+(x-x0)*u;m.z=z0+(z-z0)*u;o.y+=y0+(y1-y0)*u+4*h*u*(1-u);o.g=1;const w=ease?u:ss(sat(u*1.12-.04));o['r'+axis]+=turns*TAU*w},end(){if(land)m.sv-=3.4;m.at=to}});return d},
    // roll along the ground as a ball
    roll({x,z=m.z,d=.8,turns=1,hop=0}){const x0=m.x,z0=m.z;m.clips.push({t:0,d,f(u,o){const k=ss(u);m.x=x0+(x-x0)*k;m.z=z0+(z-z0)*k;o.rz-=turns*TAU*k;o.y+=hop*Math.abs(Math.sin(k*Math.PI*3))}});return d},
    // glide without steps, as on ice
    glide({x,z=m.z,d=1,ease=true}){const x0=m.x,z0=m.z;m.clips.push({t:0,d,f(u){const k=ease?1-(1-u)**2:u;m.x=x0+(x-x0)*k;m.z=z0+(z-z0)*k}});return d},
    // spin on the spot around x, y or z
    spin({axis='y',turns=1,d=1,ease=true}={}){m.clips.push({t:0,d,f(u,o){o['r'+axis]+=turns*TAU*(ease?ss(u):u*u)}});return d},
    run({path,speed=2.2,end}){const P=[[m.x,m.z],...path];const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));const D=L.at(-1),d=D/speed;m.runG=1;m.clips.push({t:0,d,f(u){const s=u*D;let i=1;while(i<P.length-1&&L[i]<s)i++;const k=(s-L[i-1])/Math.max(1e-6,L[i]-L[i-1]);m.x=P[i-1][0]+(P[i][0]-P[i-1][0])*k;m.z=P[i-1][1]+(P[i][1]-P[i-1][1])*k;const a=Math.atan2(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);m.face+=Math.atan2(Math.sin(a-m.face),Math.cos(a-m.face))},end(){m.runG=0;m.face=0;end?.()}});return d},
    place(x,z){m.x=x;m.z=z},stop(){m.clips.length=0;m.runG=0;m.face=0;m.at=null},
    update(dt){const o={y:0,rx:0,ry:0,rz:0,g:0};for(const c of m.clips.slice()){c.t+=dt;const u=Math.min(1,c.t/c.d);c.f(u,o);if(u>=1){m.clips.splice(m.clips.indexOf(c),1);c.end?.()}}
      const n=Math.max(1,Math.ceil(dt/.01)),h=dt/n;for(let i=0;i<n;i++){m.sv+=(-190*m.sq-13*m.sv)*h;m.sq+=m.sv*h}const sq=Math.max(-.30,Math.min(.28,m.sq));
      let df=m.face-m.yaw;df=Math.atan2(Math.sin(df),Math.cos(df));m.yaw+=df*(1-Math.exp(-dt*m.faceK));m.run_+=(m.runG-m.run_)*(1-Math.exp(-dt*9));m.ph+=dt*G.rate*TAU*m.run_;m.dizzy=Math.max(0,m.dizzy-dt);m.bonk*=Math.exp(-dt*5);m.shiver*=Math.exp(-dt*1.6);m.wink=Math.max(0,m.wink-dt);
      const gy=o.g?0:(m.at??m.ground(m.x,m.z));const y=o.y+gy+m.run_*Math.abs(Math.sin(m.ph))*.07,sy=1+sq,sx=1-sq*.55;m.y=y;
      q.setFromEuler(e.set(0,m.yaw+(m.base||0)+o.ry+.16*m.shiver*Math.sin(r.t*46),0));q2.setFromEuler(e.set(o.rx,0,o.rz+m.run_*.07*Math.sin(m.ph)));q.multiply(q2);root.quaternion.copy(q);root.scale.set(sx,sy,sx);pv.set(0,pivot*sy,0).applyQuaternion(q);root.position.set(m.x-pv.x,y+pivot*sy-pv.y,m.z-pv.z)}};
  r.layers.push((_,add,t)=>{const w=m.run_;if(w>.01){const mix=(k,a)=>{const x=r.x[k],v=r.v[k];if(!x)return;for(let i=0;i<3;i++){x[i]+=(a[i]-x[i])*Math.min(1,w*1.2)*.75;v[i]=0}};for(const [S,s,p] of[['L',1,m.ph],['R',-1,m.ph+Math.PI]]){const c=Math.cos(p),n=Math.sin(p);mix('foot'+S,[s*G.x,G.y+G.lift*Math.max(0,n),G.z+G.stride*-c]);mix('foot'+S+'Rot',[1.45-.5*Math.max(0,n)+.25*c,s*.12,0]);mix('hand'+S,[s*G.hx,G.hy+.10*c,G.hz+G.swing*c])}add.chest[1]+=.16*w*Math.cos(m.ph);add.head[1]-=.10*w*Math.cos(m.ph)}
    if(m.dizzy>0){const k=Math.min(1,m.dizzy);add.head[2]+=.24*k*Math.sin(t*5);add.head[0]+=.12*k*Math.cos(t*5);add.chest[2]+=.10*k*Math.sin(t*5-.6);r.lx=.42*k*Math.cos(t*11);r.ly=.36*k*Math.sin(t*11)}
    add.head[0]+=.42*m.bonk;add.neck[0]+=.20*m.bonk;if(m.shiver>.02){add.head[2]+=.30*m.shiver*Math.sin(t*46);add.chest[2]+=.12*m.shiver*Math.sin(t*46+1)}});
  // one eye shut, the other wide
  const af=ch.applyFace;ch.applyFace=function(){if(m.bonk>.25)this.lid=Math.max(this.lid,Math.min(1,m.bonk*1.6));af.call(this);if(m.wink>0){const c=Math.min(1,Math.sin(Math.min(1,m.wink/m.wd)*Math.PI)*2.2);for(const E of this.eyes)if(E.s==m.winkS){E.gu.rotation.x=-.78+1.10*c+(1-c)*(E.gu.rotation.x+.78);E.gd.rotation.x+=(.24-E.gd.rotation.x)*c}}};
  m.doWink=(s=1,d=.75)=>{m.winkS=s;m.wd=m.wink=d};
  const up=r.update.bind(r);r.update=dt=>{dt=Math.min(dt,.05);m.update(dt);up(dt)};return m}

// height of the walkable ground, sampled from up-facing vertices of a few meshes; hole-free grid
export function groundOf(meshes,{lo=[-5,-2],hi=[5,4],cell=.12,top=.8}={}){const nx=Math.ceil((hi[0]-lo[0])/cell)+1,nz=Math.ceil((hi[1]-lo[1])/cell)+1,H=new Float32Array(nx*nz).fill(-9);for(const m of meshes){if(!m)continue;const P=m.geometry.attributes.position,N=m.geometry.attributes.normal;for(let i=0;i<P.count;i++){const y=P.getY(i);if(N.getY(i)<.45||y>top)continue;const x=Math.round((P.getX(i)-lo[0])/cell),z=Math.round((P.getZ(i)-lo[1])/cell);if(x<0||z<0||x>=nx||z>=nz)continue;const k=z*nx+x;if(y>H[k])H[k]=y}}
  for(let p=0;p<12;p++){const O=H.slice();for(let z=0;z<nz;z++)for(let x=0;x<nx;x++){const k=z*nx+x;if(O[k]>-9)continue;let s=0,c=0;for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Z=z+b;if(X>=0&&Z>=0&&X<nx&&Z<nz&&O[Z*nx+X]>-9){s+=O[Z*nx+X];c++}}if(c)H[k]=s/c}}
  return(x,z)=>{const u=Math.max(0,Math.min(nx-1.001,(x-lo[0])/cell)),v=Math.max(0,Math.min(nz-1.001,(z-lo[1])/cell)),i=u|0,j=v|0,a=u-i,b=v-j,g=(X,Z)=>H[Z*nx+X];return(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b}}
