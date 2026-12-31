// Shared kit for the farm homes (cowshed, pigpen): baked moonlight + live swinging lantern,
// real straw and grass blades, sky with a solid moon and stars.
import * as T from 'three/webgpu';import {tuft} from './tuft.js';
import * as N from 'three/tsl';
import {attribute,color,float,vec2,vec3,vec4,mix,smoothstep,uv,texture,uniform,pow,saturate,dot,normalize,normalWorld,positionWorld,positionLocal,cameraPosition,sin,cos,mx_noise_float,bumpMap,lights,max,abs,instanceIndex,hash,fract,varying,transformNormalToView,normalLocal,step,exp} from 'three/tsl';
import {loadPak} from './pak.js';import {shadowProxy} from './homekit.js';import {rng} from './character.js';
const V=(x,y,z)=>new T.Vector3(x,y,z);
const tex=(l,u)=>l.loadAsync(u).then(t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t});
let G_fill;
export async function loadFarm(base,name,o){
  const U={cool:uniform(1),lamp:uniform(1),flick:uniform(1),t:uniform(0),gust:uniform(0),moon:uniform(0)};
  const L=new T.TextureLoader,[m,tS,tW]=await Promise.all([loadPak(base+name+'.bin'),tex(L,base+'tex/soil.jpg'),tex(L,base+'tex/wood.jpg')]);
  const G=new T.Group;Object.values(m).forEach(x=>G.add(x));
  const lampL=new T.PointLight(0xffb066,11,12,1.45);lampL.castShadow=true;lampL.shadow.mapSize.set(1024,1024);lampL.shadow.camera.near=.16;lampL.shadow.camera.far=9;lampL.shadow.bias=-.004;lampL.shadow.normalBias=.03;lampL.shadow.radius=6;
  const fill=new T.DirectionalLight(0xffe2c4,.55);fill.position.set(.6,2.2,5);G_fill=fill;const only=lights([lampL,fill]),vc=attribute('color','vec3'),A=attribute('_bakea','vec4'),B=attribute('_bakeb','vec4');
  const soft=v=>v.div(v.mul(.8).add(1)),ck=o.coolK||2.3,wk=o.warmK||7;
  const baked=soft(A.rgb.mul(A.rgb).mul(4)).mul(U.cool).mul(ck).add(B.rgb.mul(B.rgb).mul(4).mul(U.lamp).mul(U.flick).mul(wk)).add(vec3(.055,.060,.105).mul(A.a.mul(A.a)));
  const mk=(n,alb,q={})=>{if(!m[n])return;const M=new T.MeshStandardNodeMaterial({roughness:q.r??.9});M.lightsNode=only;M.colorNode=alb.mul(mix(float(.35),float(1),A.a));M.emissiveNode=alb.mul(baked);if(q.bump)M.normalNode=q.bump;if(q.pos)M.positionNode=q.pos;Object.assign(M,q.p||{});m[n].material=M;m[n].castShadow=q.cast??true;m[n].receiveShadow=q.recv??true;return M};
  const lum=t=>dot(t.rgb,vec3(.35,.45,.2));
  const so=texture(tS,uv()),so2=texture(tS,uv().mul(2.7).add(.37));mk('soil',mix(so.rgb,so2.rgb,.35).mul(vc).mul(vec3(1.08,1.72,2.15)),{r:.95,bump:bumpMap(lum(so),float(1.6)),cast:false});
  const wd=texture(tW,uv()),gr=mx_noise_float(vec3(uv().x.mul(9),uv().y.mul(190),0)).mul(.16).add(1);mk('wood',wd.rgb.mul(vc).mul(gr).mul(vec3(1.38,1.42,1.36)),{r:.8,bump:bumpMap(lum(wd).mul(gr),float(1.9))});
  const pn=mx_noise_float(positionWorld.mul(26)).mul(.5).add(mx_noise_float(positionWorld.mul(70)).mul(.3));mk('stone',vc.mul(pn.mul(.35).add(.78)).mul(.6),{r:.85,bump:bumpMap(pn,float(.5)),cast:false});
  mk('hay',vc.mul(.62).mul(pn.mul(.6).add(.9)),{r:.95,cast:false});mk('thatch',vc.mul(.62).mul(pn.mul(.5).add(.9)),{r:.95});
  {const M=mk('bush',vc.mul(.55),{r:.95,cast:false,recv:false});if(M)M.emissiveNode=vc.mul(.95).mul(baked.add(vec3(.16,.26,.42).mul(A.a.mul(.7).add(.3))))}
  const sway=positionLocal.add(vec3(sin(U.t.mul(1.3).add(positionLocal.x.mul(3)).add(positionLocal.y.mul(2.2))).mul(.010).mul(U.gust.mul(4).add(1)).mul(saturate(positionLocal.y)),0,cos(U.t.mul(1.1).add(positionLocal.x.mul(4))).mul(.006).mul(U.gust.mul(4).add(1))));
  {const M=mk('leaf',vc,{r:.62,p:{side:T.DoubleSide},pos:sway,cast:false});M.emissiveNode=vc.mul(baked.add(vec3(.085,.095,.13)))}
  if(m.cloth){// gingham curtains that breathe in the window
    const g=uv().mul(vec2(1,1)),a=step(.5,fract(g.x)),b=step(.5,fract(g.y)),ch=mix(vec3(.80,.70,.58),mix(vec3(.62,.26,.13),vec3(.46,.12,.055),a.mul(b)),max(a,b)),wv=sin(g.x.mul(80)).mul(sin(g.y.mul(80))).mul(.07).add(1);
    const h=saturate(vc.r),p=positionLocal.add(vec3(sin(U.t.mul(.9).add(positionLocal.y.mul(3))).mul(.018),0,sin(U.t.mul(1.25).add(positionLocal.x.mul(5)).add(positionLocal.y.mul(2.6))).mul(.045).add(U.gust.mul(.22))).mul(h.oneMinus()));
    mk('cloth',ch.mul(wv).mul(vc.g),{r:.95,p:{side:T.DoubleSide},pos:p})}
  const C=o.counts||{};
  G.add(blades(m.soil,U,only,{count:C.grass||34000,len:.125,width:.011,seed:1,kind:'grass',ck,wk}));
  G.add(blades(m.hay,U,only,{count:C.hay||36000,len:.30,width:.0085,seed:2,kind:'hay',ck,wk}));
  if(m.thatch)G.add(blades(m.thatch,U,only,{count:C.thatch||24000,len:.40,width:.0125,seed:3,kind:'thatch',ck,wk}));
  if(m.bush)G.add(blades(m.bush,U,only,{count:C.bush||30000,len:.17,width:.062,seed:4,kind:'bush',ck,wk}));
  // light that only the animals feel: moon behind, soft warm key, deep blue sky fill
  const moonL=new T.DirectionalLight(0x7da2ff,1.6);moonL.position.set(...o.moonDir).multiplyScalar(8);const key=new T.DirectionalLight(0xffd6a8,1.5);key.position.set(...(o.keyDir||[1.2,2,5]));const hemi=new T.HemisphereLight(0x7486d8,0x7a4a22,.8);G.add(fill,fill.target,lampL,moonL,key,hemi,moonL.target,key.target);
  const charLights=lights([lampL,moonL,key,hemi]);
  const sk=sky(U,o);G.add(sk.g);const lan=lantern(U);lan.g.position.set(...o.lamp);lan.g.position.y+=lan.drop;G.add(lan.g);const ff=fireflies(U,o.flies||[[-5,.3,-1],[5,2,3]]);G.add(ff);
  // the lantern casts six ways, so the boards and the straw roof throw their shadows through a light copy
  {const C=['wood','thatch'].filter(k=>m[k]?.castShadow);if(C.length){G.add(shadowProxy(C.map(k=>m[k]),.07,.016));for(const k of C)m[k].castShadow=false}}
  let gu=0,mo=0;const sw={a:0,v:0,b:0,w:0},q=V();
  return {U,m,group:G,lampL,moonL,key,hemi,charLights,only,lantern:lan,lampPos:lampL.position,moonPos:sk.m.position,push(k=1.6){sw.v+=k;sw.w+=k*.5},gust(){gu=1},shine(){mo=1},
    update(t,dt){U.t.value=t;gu*=Math.exp(-dt*.9);mo*=Math.exp(-dt*1.1);U.gust.value=gu*(.6+.4*Math.sin(t*5));U.moon.value=mo;const n=Math.max(1,Math.ceil(dt/.02));for(let i=0;i<n;i++){const h=dt/n;sw.v+=(-13*sw.a-.55*sw.v+Math.sin(t*.8)*.08)*h;sw.a+=sw.v*h;sw.w+=(-12*sw.b-.6*sw.w+Math.sin(t*.63+1)*.06)*h;sw.b+=sw.w*h}
      lan.g.rotation.set(sw.b,0,sw.a);lan.g.updateMatrixWorld(true);lan.flame.getWorldPosition(q);lampL.position.copy(q);
      const f=.95+.04*Math.sin(t*7.1+Math.sin(t*4.3)*1.6)+.03*Math.sin(t*13.7+1)+.02*Math.sin(t*2.3),l=U.lamp.value;U.flick.value=f;lampL.intensity=(o.lampI||8)*f*l;moonL.intensity=1.6*(.6+.4*U.cool.value);key.intensity=(o.keyI||1.5)*(.25+.75*l);hemi.intensity=.5+.4*l;fill.intensity=(o.fillI||.55)*(.35+.65*l)}}}

function blades(src,U,only,{count,len,width,seed,kind,ck,wk}){const g=src.geometry,P=g.attributes.position,Nn=g.attributes.normal,fu=g.userData.fur,Ab=g.attributes._bakea,Bb=g.attributes._bakeb,I=g.index,R=rng(seed),nt=I.count/3,cdf=new Float32Array(nt);let acc=0;const a=V(),b=V(),c=V();
  for(let i=0;i<nt;i++){const x=I.getX(i*3),y=I.getX(i*3+1),z=I.getX(i*3+2),f=(fu[x]+fu[y]+fu[z])/765;if(f>.03){a.fromBufferAttribute(P,x);b.fromBufferAttribute(P,y).sub(a);c.fromBufferAttribute(P,z).sub(a);let k=f;if(kind=='grass'||kind=='bush')k/=1+Math.max(0,-a.z)*.10;if(kind=='bush'&&a.z<-7)k*=.22;acc+=b.cross(c).length()*k}cdf[i]=acc}
  const S=kind=='thatch'||kind=='hay'?3:2,VP=S*2+1,TR=S*2-1,nv=count*VP,pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),col=new Float32Array(nv*3),bk=new Float32Array(nv*4),hh=new Float32Array(nv),idx=new Uint32Array(count*TR*3);
  const n=V(),s=V(),p=V(),d=V(),e=V(),pal={grass:[[.055,.13,.028],[.085,.17,.030],[.12,.20,.035],[.045,.105,.035],[.17,.19,.045]],hay:[[.56,.29,.045],[.68,.40,.075],[.42,.20,.03],[.76,.50,.12],[.50,.27,.05]],thatch:[[.40,.20,.055],[.52,.29,.085],[.30,.145,.04],[.60,.37,.13],[.36,.17,.05]],bush:[[.05,.115,.030],[.075,.15,.035],[.10,.17,.04],[.04,.09,.035],[.12,.17,.05]]}[kind];
  for(let i=0;i<count;i++){const x=R()*acc;let lo=0,hi=nt-1;while(lo<hi){const m=lo+hi>>1;cdf[m]<x?lo=m+1:hi=m}let u=R(),w=R();if(u+w>1){u=1-u;w=1-w}const id=[0,1,2].map(q=>I.getX(lo*3+q)),h=[1-u-w,u,w];p.set(0,0,0);n.set(0,0,0);const q=[0,0,0,0,0,0,0];let f=0;
    for(let m=0;m<3;m++){const z=id[m],k=h[m];p.x+=P.getX(z)*k;p.y+=P.getY(z)*k;p.z+=P.getZ(z)*k;n.x+=Nn.getX(z)*k;n.y+=Nn.getY(z)*k;n.z+=Nn.getZ(z)*k;f+=fu[z]/255*k;q[0]+=Ab.getX(z)*k;q[1]+=Ab.getY(z)*k;q[2]+=Ab.getZ(z)*k;q[3]+=Ab.getW(z)*k;q[4]+=Bb.getX(z)*k;q[5]+=Bb.getY(z)*k;q[6]+=Bb.getZ(z)*k}n.normalize();
    const cell=Math.sin(p.x*7+Math.sin(p.z*5)*2)+Math.sin(p.z*8+p.x*3);let l,le,up,wd=width*(.7+R()*.7);
    if(kind=='thatch'){d.set((R()-.5)*.30+Math.sin(p.x*5)*.06,-1,.0).addScaledVector(n,-d.dot(n));d.set((R()-.5)*.34+Math.sin(p.x*5)*.07,-1,.12);d.addScaledVector(n,-d.dot(n)).normalize();l=len*(.6+R()*.7);up=.10+R()*.20;le=1}
    else{const an=R()*6.283+(kind=='hay'?cell*.35:cell);d.set(Math.cos(an),0,Math.sin(an));d.addScaledVector(n,-d.dot(n)).normalize();l=len*(kind=='hay'?(.35+R()*.95):(.45+f*.7)*(.55+R()*.9)*(1+.22*cell));if(kind=='hay'){up=R()<.10?.5+R()*.5:.05+R()*.28;le=1}else if(kind=='bush'){up=.55;le=.9;l=len*(.6+R()*.8)*(p.z<-7?1.9:1);wd*=p.z<-7?1.9:1}else{up=1;le=.25+R()*.8}}
    s.crossVectors(d,n).normalize();if(kind=='hay'||kind=='thatch'){const r=(R()-.5)*1.2;s.multiplyScalar(Math.cos(r)).addScaledVector(n,Math.sin(r))}
    const pc=pal[(R()*5+cell*.5+5|0)%5],vr=.70+R()*.62,bend=(R()-.5)*.5,v0=i*VP;
    for(let j=0;j<=S;j++){const t=j/S;for(let k=0;k<(j==S?1:2);k++){const sd=j==S?0:k?1:-1,y=v0+j*2+k;const tp=kind=='bush'?Math.sin(Math.min(1,t*1.0+.12)*2.6):kind=='grass'?1-t*.35:1-t*.25;
      if(kind=='grass')e.copy(p).addScaledVector(n,l*t*(1-.25*t*le)-.004).addScaledVector(d,l*t*t*le);
      else e.copy(p).addScaledVector(d,l*(t-(kind=='hay'?.5:.15))*le).addScaledVector(n,l*up*(kind=='hay'?t-.25*(1-t)*0-.12:Math.sin(t*2)*.55)+(kind=='hay'?.012:.004)).addScaledVector(s,bend*l*t*t*.35);
      e.addScaledVector(s,sd*wd*.5*tp);pos[y*3]=e.x;pos[y*3+1]=e.y;pos[y*3+2]=e.z;nor[y*3]=n.x+d.x*.3*t+s.x*sd*.35;nor[y*3+1]=n.y;nor[y*3+2]=n.z+d.z*.3*t+s.z*sd*.35;
      const g_=(kind=='hay'?.50+.62*Math.min(1,t*1.2+up*.3):kind=='thatch'?.42+.75*t:.32+.95*t)*vr;col[y*3]=pc[0]*g_;col[y*3+1]=pc[1]*g_;col[y*3+2]=pc[2]*g_;
      const sf=v=>{v=v*v*4;return v/(1+v*.8)*ck};bk[y*4]=sf(q[0])+.055*q[3];bk[y*4+1]=sf(q[1])+.06*q[3];bk[y*4+2]=sf(q[2])+.105*q[3];bk[y*4+3]=(v=>v/(1+v*.55))(q[4]*q[4]*4*wk*(kind=='hay'?.55:1));hh[y]=kind=='grass'?t:kind=='bush'?t*.5:0}}
    for(let j=0;j<S-1;j++){const A=v0+j*2,k=(i*TR+j*2)*3;idx[k]=A;idx[k+1]=A+1;idx[k+2]=A+2;idx[k+3]=A+1;idx[k+4]=A+3;idx[k+5]=A+2}const A=v0+(S-1)*2,k=(i*TR+(S-1)*2)*3;idx[k]=A;idx[k+1]=A+1;idx[k+2]=A+2}
  const B=new T.BufferGeometry;for(const[k,x,z]of[['position',pos,3],['normal',nor,3],['mc',col,3],['mb',bk,4],['mh',hh,1]])B.setAttribute(k,new T.BufferAttribute(x,z));B.setIndex(new T.BufferAttribute(idx,1));
  const M=new T.MeshStandardNodeMaterial({roughness:kind=='hay'||kind=='thatch'?.62:.75,side:T.DoubleSide});M.lightsNode=only;const K=tuft(S==3?[0,0,1/3,1/3,2/3,2/3,1]:[0,0,.5,.5,1]),c0=K.a('mc','vec3').mul(kind=='grass'||kind=='bush'?1.5:.95),mb=K.a('mb','vec4',1),am=kind=='thatch'?vec3(.34,.20,.07):kind=='hay'?vec3(.03,.02,.01):kind=='bush'?vec3(.11,.17,.25):vec3(.07,.10,.13);M.colorNode=c0;M.emissiveNode=c0.mul(mb.rgb.mul(U.cool).add(am.mul(U.lamp.mul(.6).add(.4))).add(vec3(1,.52,.18).mul(mb.a).mul(U.lamp).mul(U.flick)));M.normalNode=normalize(varying(transformNormalToView(normalLocal)));
  if(kind=='grass'||kind=='bush'){const h=K.t.mul(kind=='bush'?.5:1);M.positionNode=positionLocal.add(vec3(sin(U.t.mul(1.5).add(positionLocal.x.mul(1.9)).add(positionLocal.z.mul(1.1))).mul(.022).add(U.gust.mul(.05)),0,cos(U.t.mul(1.2).add(positionLocal.x.mul(2.3))).mul(.012)).mul(h.mul(h)))}
  const r=K.mesh(B,M);r.receiveShadow=kind!='bush';r.frustumCulled=false;r.name='blades_'+kind;return r}

function sky(U,o){const g=new T.Group,mp=V(...o.moonAt),md=uniform(mp.clone().sub(V(0,1.7,6.4)).normalize());const M=new T.MeshBasicNodeMaterial({side:T.BackSide,depthWrite:false,fog:false});const d=normalize(positionWorld.sub(vec3(0,1.7,6.4))),h=saturate(d.y.mul(1.7).add(.10));
  const cl=mx_noise_float(d.mul(vec3(2.6,6,2.6)).add(vec3(U.t.mul(.006),0,0))).mul(.6).add(mx_noise_float(d.mul(vec3(6,13,6)).add(3)).mul(.3)).mul(.5).add(.5);
  const c=dot(d,md),halo=exp(c.oneMinus().mul(-46)).mul(.24).add(exp(c.oneMinus().mul(-260)).mul(.5)).mul(U.moon.mul(.9).add(1));
  M.colorNode=mix(vec3(.021,.066,.185),vec3(.004,.011,.062),smoothstep(0,.75,h)).mul(cl.mul(.75).add(.62)).add(vec3(.30,.46,.78).mul(halo)).mul(U.cool.mul(.25).add(.75));
  const s=new T.Mesh(new T.SphereGeometry(42,48,32),M);s.renderOrder=-5;s.frustumCulled=false;g.add(s);
  // a solid crescent with a soft bevel
  const sh=new T.Shape;sh.absarc(0,0,1,.95,.95+Math.PI*2-1.9,false);const e0=[Math.cos(.95),Math.sin(.95)];sh.absarc(.62,0,Math.hypot(.62-e0[0],e0[1]),-Math.atan2(e0[1],e0[0]-.62)+Math.PI*2,Math.atan2(e0[1],e0[0]-.62),true);
  const mg=new T.ExtrudeGeometry(sh,{depth:.12,bevelEnabled:true,bevelThickness:.16,bevelSize:.10,bevelOffset:-.06,bevelSegments:8,curveSegments:60});mg.center();const mm=new T.MeshBasicNodeMaterial({fog:false}),mv=dot(normalWorld,normalize(vec3(-.35,.35,.9)));
  mm.colorNode=mix(vec3(1.0,.62,.20),vec3(1.5,1.28,.78),smoothstep(-.1,.9,mv)).mul(mx_noise_float(positionLocal.mul(3.2)).mul(.12).add(.95)).mul(U.moon.mul(.5).add(1));const m=new T.Mesh(mg,mm);m.position.copy(mp);m.scale.setScalar(o.moonR||.62);m.rotation.set(0,0,o.moonTilt??.45);m.lookAt&&0;g.add(m);
  // stars: a few plump five-pointed ones, many tiny ones
  const st=new T.Shape;for(let i=0;i<10;i++){const a=i*Math.PI/5+Math.PI/2,r=i%2?.46:1;st[i?'lineTo':'moveTo'](Math.cos(a)*r,Math.sin(a)*r)}st.closePath();const sg=new T.ExtrudeGeometry(st,{depth:.1,bevelEnabled:true,bevelThickness:.22,bevelSize:.16,bevelOffset:-.1,bevelSegments:4});sg.center();
  const mkS=(geo,n,sz,seed,k)=>{const x=new T.InstancedMesh(geo,new T.MeshBasicNodeMaterial({fog:false}),n),R=rng(seed),q=new T.Object3D;for(let i=0;i<n;i++){let a,e;do{a=(R()-.5)*2.1;e=.03+R()*.40}while(V(Math.sin(a)*Math.cos(e),Math.sin(e),-Math.cos(a)*Math.cos(e)).dot(md.value)>.985);q.position.set(Math.sin(a)*Math.cos(e)*24,1.7+Math.sin(e)*24,6.4-Math.cos(a)*Math.cos(e)*24);q.lookAt(0,1.7,6.4);q.rotateZ(R()*6);q.scale.setScalar(sz*(.6+R()*.8));q.updateMatrix();x.setMatrixAt(i,q.matrix)}const i=float(instanceIndex),b=hash(i.add(seed));x.material.colorNode=mix(vec3(1.3,1.05,.62),vec3(.8,.95,1.35),step(.55,hash(i.add(seed+40)))).mul(sin(U.t.mul(b.mul(1.6).add(.6)).add(b.mul(40))).mul(.38).add(.72)).mul(k);x.frustumCulled=false;return x};
  g.add(mkS(sg,18,.15,31,1.15),mkS(new T.SphereGeometry(1,6,4),190,.042,52,.9));return{g,m}}

export function lantern(U){const g=new T.Group,met=new T.MeshPhysicalNodeMaterial({roughness:.38,metalness:.55,color:0x6a4a2c,clearcoat:.3}),R=[];met.emissiveNode=vec3(.10,.045,.012).mul(U.lamp).add(vec3(.006,.010,.022));
  const dk=met,add=(geo,mt=dk)=>{const m=new T.Mesh(geo,mt);m.castShadow=false;inner.add(m);return m},inner=new T.Group,drop=.60;g.add(inner);inner.position.y=-drop;// inner origin = flame
  const la=(p,n=48)=>new T.LatheGeometry(new T.SplineCurve(p.map(q=>new T.Vector2(...q))).getPoints(p.length*7),n);
  add(la([[.001,-.215],[.135,-.215],[.150,-.200],[.150,-.170],[.128,-.150],[.120,-.120],[.085,-.098],[.060,-.085],[.001,-.082]]));add(la([[.075,.150],[.112,.150],[.118,.165],[.098,.185],[.075,.215],[.070,.255],[.088,.262],[.090,.275],[.052,.305],[.018,.315],[.001,.317]]));
  for(const s of[1,-1]){const c=new T.CatmullRomCurve3([V(s*.128,-.175,0),V(s*.180,-.08,0),V(s*.182,.09,0),V(s*.150,.20,0),V(s*.082,.235,0)]);add(new T.TubeGeometry(c,28,.0125,10))}
  for(const s of[1,-1])add(new T.TubeGeometry(new T.CatmullRomCurve3([V(-s*.085,-.10,.085),V(0,.03,.128),V(s*.085,.15,.075)]),20,.005,8));add(new T.TorusGeometry(.105,.006,8,40).rotateX(Math.PI/2)).position.y=.03;
  add(new T.TubeGeometry(new T.CatmullRomCurve3([V(-.17,.16,0),V(-.165,.32,0),V(-.08,.47,0),V(0,.505,0),V(.08,.47,0),V(.165,.32,0),V(.17,.16,0)]),50,.0085,8));add(new T.TorusGeometry(.032,.009,8,24)).position.y=.535;const hook=new T.Mesh(new T.CylinderGeometry(.008,.008,.12,8),dk);hook.position.y=.01;g.add(hook);
  const gl=new T.MeshPhysicalNodeMaterial({roughness:.06,transparent:true,depthWrite:false}),nv=saturate(dot(normalWorld,normalize(cameraPosition.sub(positionWorld))));gl.colorNode=vec3(.05);gl.opacityNode=mix(float(.75),float(.20),nv);gl.emissiveNode=mix(vec3(.80,.27,.035),vec3(1.0,.42,.075),nv).mul(U.lamp).mul(U.flick).mul(.62).add(vec3(.04,.07,.14));
  const gm=add(la([[.062,-.095],[.098,-.055],[.110,.0],[.098,.075],[.074,.130],[.070,.155]]),gl);gm.renderOrder=4;
  const fm=new T.MeshBasicNodeMaterial();const fy=saturate(positionLocal.y.div(.13).add(.4));fm.colorNode=mix(vec3(3.2,1.5,.35),vec3(4.2,3.0,1.2),smoothstep(.75,.15,fy)).mul(U.lamp.mul(.9).add(.1));const fg=new T.SphereGeometry(1,20,20),fp=fg.attributes.position;for(let i=0;i<fp.count;i++){const y=fp.getY(i),k=y>0?(1-y)**.55*.030*(1+.2*(1-y)):.030*Math.sqrt(1-y*y)*1.2;const a=Math.atan2(fp.getZ(i),fp.getX(i));fp.setXYZ(i,Math.cos(a)*k,y>0?y*.085:y*.03,Math.sin(a)*k)}fm.positionNode=positionLocal.mul(vec3(1,U.flick.mul(U.lamp.mul(.7).add(.3)),1)).add(vec3(sin(U.t.mul(6)).mul(.006).mul(fy),0,0));const flame=add(fg,fm);
  // warm air around the glass: a true volume falloff on a sphere
  const am=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false});am.colorNode=vec3(1,.48,.13).mul(pow(nv,3.4)).mul(.30).mul(U.lamp).mul(U.flick);const au=add(new T.SphereGeometry(.62,40,28),am);au.renderOrder=6;
  return{g,inner,flame,drop,met}}

function fireflies(U,[a,b]){const n=30,m=new T.InstancedMesh(new T.IcosahedronGeometry(.012,0),new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}),n),i=float(instanceIndex),x=hash(i.add(5)),y=hash(i.add(9)),z=hash(i.add(77)),lo=vec3(...a),hi=vec3(...b);
  const o=vec3(sin(U.t.mul(.23).add(x.mul(30))).mul(.5),sin(U.t.mul(.31).add(y.mul(30))).mul(.25),cos(U.t.mul(.19).add(z.mul(30))).mul(.5));m.material.positionNode=positionLocal.add(mix(lo,hi,vec3(x,y,z))).add(o);m.material.colorNode=vec3(1.5,1.7,.45).mul(pow(sin(U.t.mul(z.add(.6)).add(y.mul(40))).mul(.5).add(.5),2.5)).mul(1.3);m.frustumCulled=false;return m}
export const furLit=(b,L)=>b.root.traverse(m=>{if(m.isMesh)m.material.lightsNode=L});
export const strands=(n,L,seed,mat,spread=.02)=>{const R=rng(seed),g=new T.Group;for(let i=0;i<n;i++){const l=L*(.7+R()*.6),a=(R()-.5)*.8,c=new T.QuadraticBezierCurve3(V(-l/2,(R()-.5)*spread,(R()-.5)*spread),V(0,(R()-.5)*spread+.01,(R()-.5)*spread),V(l/2,(R()-.5)*spread*3-.03*R(),(R()-.5)*spread*3+a*.06));const m=new T.Mesh(new T.TubeGeometry(c,10,.0056,5),mat);m.castShadow=true;g.add(m)}return g};
