// Living water: flow-mapped waves, sky and moon reflections, depth tint, bank foam, tap ripples, winter ice.
// makeWater(app, {size:[w,d], y, flow:[x,z], speed, depth, shallow, deep, foam, reflect}) or {geometry} for a river mesh
// (attributes: uv = across/along in metres, color.rg = flow direction, _extra = depth, distance to bank).
import * as T from 'three/webgpu';import {uniform,uniformArray,vec2,vec3,vec4,float,mix,smoothstep,saturate,dot,normalize,pow,sin,abs,max,min,positionWorld,cameraPosition,texture,Fn,attribute,uv,fract,length,exp,reflect,reflector,Loop,screenUV,step} from 'three/tsl';
import {S,noiseTex,skyBase,aurora} from './sky.js';
const v3=c=>{c=new T.Color(c);return vec3(c.r,c.g,c.b)};
export function makeWater(app,o={}){const g=o.geometry||new T.PlaneGeometry(...(o.size||[12,12]),1,1).rotateX(-Math.PI/2),river=!!o.geometry;const N=noiseTex(),t=uniform(0),sp=o.speed??.35,rip=uniformArray(Array.from({length:8},()=>new T.Vector4(0,0,-99,0)),'vec4');
  const api={every:1};const P=positionWorld,V=normalize(cameraPosition.sub(P)),dist=length(cameraPosition.sub(P));
  const ext=river?attribute('_extra','vec4'):vec4(o.depth??1,9,1,0),depth=ext.x,bank=ext.y,co=river?uv():P.xz;const dirv=o.flow||[.15,1];
  // two-phase flow keeps the pattern from stretching
  const fl=river?vec2(0,1):vec2(dirv[0],dirv[1]);const spd=river?float(sp).mul(smoothstep(.0,1.1,bank).mul(.75).add(.35)):float(sp);
  const samp=(k,s,sh)=>{const ph=fract(t.mul(.16).add(sh));return texture(N,co.mul(k).sub(fl.mul(ph.sub(.5)).mul(spd).mul(6).mul(k)).add(sh*.37).add(s)).toVar()};
  const w1=abs(fract(t.mul(.16)).mul(2).sub(1));const lay=(k,s)=>mix(samp(k,s,0),samp(k,s,.5),w1);
  const a=lay(.085,.1),b=lay(.23,.43),c=texture(N,co.mul(.62).add(vec2(t.mul(.021),t.mul(-.035))));
  const calm=float(o.calm??.5);let nxz=a.xy.sub(.502).mul(.55).add(b.xy.sub(.502).mul(.42)).add(c.xy.sub(.502).mul(.20)).mul(calm).mul(smoothstep(60,6,dist).mul(.75).add(.25));
  const ring=Fn(()=>{const n=vec2(0).toVar(),hi=float(0).toVar();Loop(8,({i})=>{const r=rip.element(i),d=P.xz.sub(r.xy),l=length(d),age=t.sub(r.z),front=l.sub(age.mul(.75));const e=exp(front.mul(front).mul(-9)).mul(exp(age.mul(-1.1))).mul(r.w).mul(step(0,age));const s=sin(front.mul(17)).mul(e);n.addAssign(d.div(l.add(.03)).mul(s).mul(.5));hi.addAssign(max(s,0).mul(.6))});return vec3(n,hi)})().toVar();
  nxz=nxz.add(ring.xy);const ice=S.winter.mul(o.ice??1);const nn=normalize(vec3(nxz.x.mul(mix(1,.10,ice)),1,nxz.y.mul(mix(1,.10,ice))));
  const R0=reflect(V.negate(),nn),R=normalize(vec3(R0.x,abs(R0.y).add(.02),R0.z));const fr=pow(saturate(float(1).sub(dot(V,nn))),4).mul(.92).add(.06);
  let sky=skyBase(R).add(aurora(R));let refl=null;if(o.reflect){refl=reflector({resolutionScale:o.reflect===true?.5:o.reflect,bounces:false,samples:0});refl.target.rotateX(-Math.PI/2);refl.target.position.y=o.y||0;app.scene.add(refl.target);const rb=refl.reflector;rb.getVirtualCamera(app.cam).layers.mask=1|8;const ub=rb.updateBefore.bind(rb);let fc=0;rb.updateBefore=f=>{if(rb.hasOutput&&(fc++%api.every))return;if(api.every<9)return ub(f)};refl.uvNode=refl.uvNode.add(nn.xz.mul(vec2(.10,.16)));sky=mix(sky,refl.rgb,.86)}
  const sh=v3(o.shallow||'#3fae9f'),dp=v3(o.deep||'#0d3a5c'),dayk=mix(float(.95),float(.34),smoothstep(.1,.9,S.night));
  const body=mix(sh,dp,smoothstep(.05,1.05,depth)).mul(dayk).mul(b.a.mul(.5).add(.75));
  // painted current lines, brighter near the banks
  const st=texture(N,vec2(co.x.mul(.55),co.y.mul(.085).sub(t.mul(spd).mul(.095))).add(a.xy.mul(.16))).a,st2=texture(N,vec2(co.x.mul(1.25),co.y.mul(.16).sub(t.mul(spd).mul(.17))).add(b.xy.mul(.10)).add(.5)).a;
  const line=smoothstep(.54,.72,st).mul(smoothstep(.90,.73,st)).mul(.75).add(smoothstep(.56,.71,st2).mul(smoothstep(.88,.72,st2)).mul(.4)).mul(smoothstep(45,8,dist)).mul(river?1:.35);
  const fb=river?smoothstep(.30,.0,bank.add(st2.sub(.5).mul(.55)).add(sin(t.mul(.8).add(co.y.mul(.7))).mul(.05))):float(0);const foam=saturate(line.mul(.30).add(fb.mul(.42).mul(smoothstep(38,10,dist))).mul(o.foam??1));
  const moonR=saturate(dot(R,S.moon)),gl=pow(moonR,420).mul(2.6).add(pow(moonR,46).mul(.07)).mul(b.a.mul(1.6).sub(.1)).mul(smoothstep(.0,.5,S.night).mul(.8).add(.2)),sunR=saturate(dot(R,normalize(vec3(S.sun.x,.10,S.sun.z)))),sg=pow(sunR,70).mul(.55).mul(smoothstep(.75,.1,S.night));
  const foamC=mix(vec3(1,.86,.80),vec3(.50,.66,.95),smoothstep(.2,.8,S.night)).mul(mix(float(.80),float(.42),S.night));
  let col=mix(body,sky,fr).add(vec3(1,.93,.74).mul(gl)).add(vec3(1,.55,.25).mul(sg));col=mix(col,foamC,foam).add(vec3(.75,.85,1).mul(ring.z).mul(.35));
  // ice: milky plates, thin cracks, drifted snow at the banks
  const cr=texture(N,co.mul(.10)).a.sub(texture(N,co.mul(.10).add(.31)).a),cr2=texture(N,co.mul(.27).add(.6)).a.sub(texture(N,co.mul(.27).add(.13)).a),crack=smoothstep(.014,.002,abs(cr)).mul(.8).add(smoothstep(.014,.003,abs(cr2)).mul(.4));const iceC=mix(mix(v3('#2d6fa0'),v3('#0e2f55'),smoothstep(.1,1.2,depth)).mul(.75),sky,fr.mul(.75).add(.16)).add(vec3(1,.95,.82).mul(pow(moonR,240).mul(.9))).add(vec3(.7,.86,1).mul(crack).mul(.33)),drift=smoothstep(.55,.75,texture(N,co.mul(.12).add(.7)).a.add(smoothstep(.9,.0,bank).mul(.35)));
  col=mix(col,mix(iceC,vec3(.62,.72,.95).mul(mix(float(.72),float(.50),S.night)),drift.mul(.85)),ice);
  const M=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,side:T.DoubleSide});M.colorNode=col;M.opacityNode=saturate(mix(smoothstep(.0,.55,depth).mul(.62).add(.22).add(fr).add(foam.mul(.6)).add(gl),smoothstep(0,.06,depth),ice)).mul(smoothstep(-.02,.05,depth));
  const mesh=new T.Mesh(g,M);mesh.position.y=o.y||0;mesh.renderOrder=2;let k=0;return Object.assign(api,{mesh,reflector:refl,update(T_){t.value=T_;S.t.value=T_},ripple(x,z,s=1){rip.array[k].set(x,z,t.value,s);k=(k+1)%8}})}
