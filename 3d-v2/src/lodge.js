// The beaver's lodge on its islet: sticks, lamplit room, amber window, night river around it.
import * as T from 'three/webgpu';import {vec2,vec3,float,mix,smoothstep,uv,attribute,sin,abs,positionWorld,mx_noise_float,exp,saturate,texture,uniform,uniformArray,normalize,dot,pow,reflect,length,cameraPosition,Fn,Loop,step} from 'three/tsl';
import {loadHome,moss,lampFlame,fireflies} from './homekit.js';import {makeSky,S,noiseTex,skyBase} from './sky.js';
// a quiet pool at night seen almost edge-on: long painted glints under the moon, dark glassy troughs, tap rings, ice in winter
function nightWater(y){const N=noiseTex(),t=uniform(0),rip=uniformArray(Array.from({length:6},()=>new T.Vector4(0,0,-99,0)),'vec4'),P=positionWorld,V=normalize(cameraPosition.sub(P)),dist=length(cameraPosition.sub(P)),q=P.xz;
  const ring=Fn(()=>{const n=vec2(0).toVar(),hi=float(0).toVar();Loop(6,({i})=>{const r=rip.element(i),d=q.sub(r.xy),l=length(d),age=t.sub(r.z),f=l.sub(age.mul(.7)),e=exp(f.mul(f).mul(-10)).mul(exp(age.mul(-1.1))).mul(r.w).mul(step(0,age)),s=sin(f.mul(18)).mul(e);n.addAssign(d.div(l.add(.03)).mul(s).mul(.5));hi.addAssign(s.max(0))});return vec3(n,hi)})().toVar();
  const a=texture(N,q.mul(vec2(.07,.19)).add(vec2(t.mul(.006),t.mul(.010)))),b=texture(N,q.mul(vec2(.19,.52)).sub(vec2(t.mul(.012),t.mul(.014)))),c=texture(N,q.mul(vec2(.43,1.2)).add(vec2(t.mul(.02),t.mul(-.03))));const wave=a.a.mul(.45).add(b.a.mul(.35)).add(c.a.mul(.20));
  const ice=S.winter,nxz=a.xy.sub(.502).mul(.5).add(b.xy.sub(.502).mul(.35)).add(c.xy.sub(.502).mul(.16)).mul(mix(float(.6),float(.08),ice)).add(ring.xy),n=normalize(vec3(nxz.x,1,nxz.y)),R0=reflect(V.negate(),n),R=normalize(vec3(R0.x,abs(R0.y).add(.04),R0.z)),fr=pow(saturate(float(1).sub(dot(V,n))),3).mul(.75).add(.08);
  const body=mix(vec3(.008,.050,.095),vec3(.030,.130,.190),smoothstep(.38,.66,wave));let col=mix(body,skyBase(R).mul(vec3(.75,.95,1.1)),fr);
  const h=normalize(vec3(V.x.negate(),0,V.z.negate())),mh=normalize(vec3(S.moon.x,0,S.moon.z)),m=pow(saturate(dot(h,mh)),38);const crest=smoothstep(.520,.575,wave).mul(smoothstep(.66,.60,wave)),fine=smoothstep(.55,.62,c.a).mul(smoothstep(.47,.55,b.a));
  col=col.add(vec3(.80,.90,1).mul(crest.mul(.50).add(fine.mul(.45))).mul(m)).add(vec3(.20,.42,.62).mul(crest).mul(.20)).add(vec3(.6,.8,1).mul(ring.z).mul(.45));
  const cr=smoothstep(.016,.002,abs(texture(N,q.mul(.11)).a.sub(texture(N,q.mul(.11).add(.31)).a)));col=mix(col,mix(vec3(.12,.26,.42),vec3(.46,.58,.78),smoothstep(.42,.68,texture(N,q.mul(.13).add(.7)).a)).mul(.8).add(vec3(.5,.7,.9).mul(cr).mul(.3)).add(vec3(.5,.6,.8).mul(m).mul(.25)),ice);
  const M=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false});M.colorNode=col;M.opacityNode=mix(float(.86),float(1),saturate(dist.sub(5).div(6)));const mesh=new T.Mesh(new T.PlaneGeometry(46,30).rotateX(-Math.PI/2),M);mesh.position.y=y;mesh.renderOrder=2;let k=0;
  return{mesh,update(T_){t.value=T_},ripple(x,z,s=1){rip.array[k].set(x,z,t.value,s);k=(k+1)%6}}}
export async function loadLodge(app,base){
  S.night.value=1;S.moon.value.set(-.375,.150,-.91).normalize();
  const J=await fetch(base+'lodge.json').then(r=>r.json()),l=J.lantern,s=.98;
  const h=await loadHome(base,{file:'lodge.bin',lamp:{p:[l[0],l[1]+.17*s,l[2]],col:0xffbe78,power:11,dist:8,near:.16},dry:[[.75,.2,.1],[1.85,1.9,1.75]],coolGain:3.2,warmGain:10,amb:[.045,.05,.085],back:[0x7fa0ff,7,8,1.3],backP:[-1.9,2.4,2.4],key:1.35,keyP:[-.6,1.9,4.6],mats:{
    shave({mk,vc}){mk('shave',vc.mul(mix(.72,1.12,smoothstep(0,.5,abs(uv().x.sub(.5))))).mul(1.15),{r:.62,p:{side:T.DoubleSide},snow:false,cast:false})},
    book({mk,vc}){mk('book',vc.mul(mx_noise_float(positionWorld.mul(60)).mul(.10).add(1)),{r:.6,snow:false})},
    pane({m,U}){const M=new T.MeshBasicNodeMaterial,r=uv().x,n=mx_noise_float(positionWorld.mul(7)).mul(.10);M.colorNode=mix(vec3(1.35,.80,.30),vec3(.95,.36,.07),smoothstep(.1,1,r.add(n))).mul(U.lamp.mul(U.flick).mul(.95).add(.05));m.pane.material=M;m.pane.castShadow=false}}});
  const U=h.U,sky=makeSky(app),w=nightWater(J.water);w.mesh.position.z=-3;app.scene.add(w.mesh);
  // lamplight lying on the water in front of the door and under the window
  {const N=noiseTex(),p=positionWorld,t=U.t,wv=texture(N,vec2(p.x.mul(.09).add(t.mul(.010)),p.z.mul(.62).sub(t.mul(.022)))).a.mul(.6).add(texture(N,vec2(p.x.mul(.20).sub(t.mul(.013)),p.z.mul(1.3).add(t.mul(.03)))).a.mul(.4)),rip=smoothstep(.50,.60,wv);
    const spot=(x,z,sx,sz)=>exp(p.x.sub(x).div(sx).pow(2).add(p.z.sub(z).div(sz).pow(2)).negate());const M=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending});M.colorNode=vec3(1,.50,.14).mul(rip.mul(1.1).add(.05)).mul(spot(.75,3.0,1.25,.95).mul(.62).add(spot(-1.95,2.6,.42,.9).mul(.55))).mul(U.lamp).mul(U.flick);
    const m=new T.Mesh(new T.PlaneGeometry(9,4.5).rotateX(-Math.PI/2),M);m.position.set(0,J.water+.004,3.7);m.renderOrder=3;h.group.add(m)}
  h.group.add(moss(h,h.m.soil,52000,.070,1,{width:.012}),moss(h,h.m.stone,9000,.045,3),lampFlame(U,new T.Vector3(l[0],l[1]+.108*s,l[2]),1.25),fireflies(U,{n:26,box:[[-3.8,.2,-.2],[3.8,2.8,2.8]]}));
  h.water=w;h.window=new T.Vector3(...J.window);const up=h.update;h.update=(t,dt)=>{up(t,dt);sky.update(t);w.update(t,dt)};app.scene.add(h.group);return h}
