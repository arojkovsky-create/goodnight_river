// Free life between taps: little scripts an animal runs on its own, props cut loose from a baked set, swimming along curves.
import * as T from 'three/webgpu';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
// A script is a generator. `yield 1.2` waits, `yield dt=>done` waits until it answers true. `finally` puts props back, also when a tap interrupts.
export class Actor{
  constructor(){this.g=null;this.w=0;this.c=null;this.done=null;this.name=''}
  get busy(){return !!this.g}
  run(gen,name='',done){this.stop();this.g=gen;this.name=name;this.w=0;this.c=null;this.done=done}
  stop(){const g=this.g;this.g=this.c=this.done=null;this.name='';g?.return()}
  update(dt){if(!this.g)return;if(this.c){if(!this.c(dt))return;this.c=null}else if((this.w-=dt)>0)return;
    const G=this.g,r=G.next();if(this.g!==G)return;if(r.done){const d=this.done;this.g=this.done=null;this.name='';d?.()}else if(typeof r.value=='function')this.c=r.value;else this.w=r.value||0}}
// deck of plays: every one comes up before any repeats
export const deck=names=>{let L=[];const n=names.slice();return{next(){if(!L.length){L=n.slice();for(let i=L.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[L[i],L[j]]=[L[j],L[i]]}}return L.pop()},reset(){L=[]}}};
// Cut whole connected pieces out of baked meshes by a test on the piece's centre. The parts share vertex data with the set, so they cost nothing.
const parts=g=>{if(g.userData.parts)return g.userData.parts;const I=g.index.array,n=g.attributes.position.count,P=g.attributes.position.array,f=new Int32Array(n);for(let i=0;i<n;i++)f[i]=i;const root=a=>{while(f[a]!=a)a=f[a]=f[f[a]];return a};
  // seams split vertices, so weld equal positions first
  const H=new Map;for(let i=0;i<n;i++){const k=Math.round(P[i*3]*4e3)*73856093^Math.round(P[i*3+1]*4e3)*19349663^Math.round(P[i*3+2]*4e3)*83492791,o=H.get(k);if(o===undefined)H.set(k,i);else if(Math.abs(P[o*3]-P[i*3])+Math.abs(P[o*3+1]-P[i*3+1])+Math.abs(P[o*3+2]-P[i*3+2])<8e-4){const a=root(i),b=root(o);if(a!=b)f[a]=b}}
  for(let i=0;i<I.length;i+=3){const a=root(I[i]),b=root(I[i+1]),c=root(I[i+2]);if(a!=b)f[a]=b;const d=root(b);if(c!=d)f[c]=d}
  const B=new Map,id=new Int32Array(n);for(let i=0;i<n;i++){const r=id[i]=root(i);let b=B.get(r);if(!b)B.set(r,b=[1e9,1e9,1e9,-1e9,-1e9,-1e9]);for(let k=0;k<3;k++){const v=P[i*3+k];if(v<b[k])b[k]=v;if(v>b[k+3])b[k+3]=v}}
  return g.userData.parts={id,B}};
export function carve(meshes,test,pivot=[0,0,0]){const G=new T.Group;G.position.set(...pivot);G.userData.rest=G.position.clone();G.userData.box=new T.Box3;
  for(const m of meshes){if(!m)continue;const g=m.geometry,{id,B}=parts(g),take=new Set,c=V(),s=V();for(const [r,b] of B){c.set((b[0]+b[3])/2,(b[1]+b[4])/2,(b[2]+b[5])/2);s.set(b[3]-b[0],b[4]-b[1],b[5]-b[2]);if(test(c,s,m.name)){take.add(r);G.userData.box.expandByPoint(V(b[0],b[1],b[2]));G.userData.box.expandByPoint(V(b[3],b[4],b[5]))}}
    if(!take.size)continue;const I=g.index.array,a=[],k=[];for(let i=0;i<I.length;i+=3)(take.has(id[I[i]])?a:k).push(I[i],I[i+1],I[i+2]);g.setIndex(new T.BufferAttribute(new Uint32Array(k),1));if(!k.length)m.visible=false;
    const q=new T.BufferGeometry;for(const n in g.attributes)q.setAttribute(n,g.attributes[n]);q.setIndex(new T.BufferAttribute(new Uint32Array(a),1));const o=new T.Mesh(q,m.material);o.name=m.name;o.castShadow=m.castShadow;o.receiveShadow=m.receiveShadow;o.layers.mask=m.layers.mask;o.renderOrder=m.renderOrder;o.frustumCulled=false;o.position.set(-pivot[0],-pivot[1],-pivot[2]);G.add(o)}
  return G}
// a value on a spring: x follows to; kick() it
export class Sp{constructor(w=9,z=.35,x=0){Object.assign(this,{w,z,x,v:0,to:x,x0:x})}kick(v){this.v+=v}reset(){this.x=this.to=this.x0;this.v=0}step(dt){const n=Math.max(1,Math.ceil(dt/.01)),h=dt/n;for(let i=0;i<n;i++){this.v+=(this.w*this.w*(this.to-this.x)-2*this.z*this.w*this.v)*h;this.x+=this.v*h}return this.x}}
const near=(a,b)=>{while(a-b>Math.PI)a-=2*Math.PI;while(a-b<-Math.PI)a+=2*Math.PI;return a};
// swimming for FishRig: along a smooth curve, nose first
export function swimmer(g){const at=()=>V(...g.x.pos);
  const S={at,norm(){const k=Math.round(g.goal.rot[1]/6.28319)*6.28319;if(k){g.goal.rot[1]-=k;g.x.rot[1]-=k}},
    face(yaw,pitch=0,roll=0){g.goal.rot=[pitch,near(yaw,g.x.rot[1]),roll]},
    faceTo(p,pitch){const a=at(),dx=p.x-a.x,dz=p.z-a.z;S.face(Math.atan2(dx,dz),pitch??Math.max(-.8,Math.min(.8,-Math.atan2(p.y-a.y,Math.hypot(dx,dz)))))},
    to(pts,{speed=1.25,pose,near:nr=.16,max=14}={}){S.norm();if(pose)g.set(pose);const P=[at(),...pts.map(p=>p.isVector3?p.clone():V(...p))].filter((p,i,a)=>!i||p.distanceTo(a[i-1])>.02);if(P.length<2)return()=>true;const c=new T.CatmullRomCurve3(P,false,'centripetal'),L=Math.max(.01,c.getLength());let s=0,t=0;const end=P[P.length-1];
      return dt=>{t+=dt;s+=speed*dt*Math.min(1,t*1.6+.25);const x=at(),p=c.getPointAt(Math.min(1,s/L));g.goal.pos=[p.x,p.y,p.z];const q=c.getPointAt(Math.min(1,(s+.25)/L)),d=q.sub(x),h=Math.hypot(d.x,d.z);if(h>.14&&end.distanceTo(x)>.25)g.goal.rot=[Math.max(-.75,Math.min(.75,-Math.atan2(d.y,h+.2)*.8)),near(Math.atan2(d.x,d.z),g.x.rot[1]),0];return(s>=L&&end.distanceTo(x)<nr)||t>max}}};return S}

// drop single triangles, for a hole in a wall: test gets the triangle's centre
export function cut(m,test){const g=m.geometry,I=g.index.array,P=g.attributes.position.array,k=[],c=V();for(let i=0;i<I.length;i+=3){const a=I[i]*3,b=I[i+1]*3,d=I[i+2]*3;c.set((P[a]+P[b]+P[d])/3,(P[a+1]+P[b+1]+P[d+1])/3,(P[a+2]+P[b+2]+P[d+2])/3);if(!test(c))k.push(I[i],I[i+1],I[i+2])}g.setIndex(new T.BufferAttribute(new Uint32Array(k),1));return m}
