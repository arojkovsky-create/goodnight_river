// The bear's den: baked cool light + live fire, moss blades, volumetric flame.
import * as T from 'three/webgpu';import {tuft} from './tuft.js';
import * as N from 'three/tsl';
import {attribute,color,float,vec2,vec3,vec4,mix,smoothstep,uv,texture,uniform,pow,saturate,dot,normalize,normalView,normalWorld,positionWorld,positionLocal,cameraPosition,time,sin,cos,mx_noise_float,bumpMap,lights,Fn,Loop,If,Discard,max,min,abs,length,exp,instanceIndex,hash,fract,varying,modelWorldMatrixInverse,transformNormalToView,normalLocal,step} from 'three/tsl';
import {loadPak} from './pak.js';
import {rng} from './character.js';
export const U={cool:uniform(1),fire:uniform(1),flick:uniform(1),t:uniform(0),pulse:uniform(0),burst:uniform(0)};
const tex=(l,u,srgb=true)=>l.loadAsync(u).then(t=>{t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace;t.anisotropy=8;t.generateMipmaps=true;return t});
export async function loadDen(base){
  const L=new T.TextureLoader,[m,tR,tS,tW,tQ]=await Promise.all([loadPak(base+'den.bin'),...['rock','soil','wood','quilt'].map(n=>tex(L,base+`tex/${n}.jpg`))]);
  const G=new T.Group;Object.values(m).forEach(o=>G.add(o));
  const fireP=new T.Vector3(1.30,.46,1.15);
  const fireL=new T.PointLight(0xffae74,10,11,1.5);fireL.position.copy(fireP);fireL.castShadow=true;fireL.shadow.mapSize.set(1024,1024);fireL.shadow.camera.near=.12;fireL.shadow.camera.far=9;fireL.shadow.bias=-.004;fireL.shadow.normalBias=.03;fireL.shadow.radius=5;G.add(fireL);
  const only=lights([fireL]);
  const vc=attribute('color','vec3'),A=attribute('_bakea','vec4'),B=attribute('_bakeb','vec4');
  const soft=v=>v.div(v.mul(.8).add(1));const baked=soft(A.rgb.mul(A.rgb).mul(4)).mul(U.cool).mul(3.4).add(B.rgb.mul(B.rgb).mul(4).mul(U.fire).mul(U.flick).mul(9)).add(vec3(.095,.066,.095).mul(A.a.mul(A.a)));
  const mk=(n,alb,o={})=>{const M=new (o.phys?T.MeshPhysicalNodeMaterial:T.MeshStandardNodeMaterial)({roughness:o.r??.9});M.lightsNode=only;M.colorNode=alb.mul(mix(float(.35),float(1),A.a));M.emissiveNode=alb.mul(baked).add(o.em||0);if(o.bump)M.normalNode=o.bump;Object.assign(M,o.p||{});m[n].material=M;m[n].castShadow=o.cast??true;m[n].receiveShadow=o.recv??true;return M};
  const lum=t=>dot(t.rgb,vec3(.35,.45,.2));
  const rk=texture(tR,uv()),rk2=texture(tR,uv().mul(vec2(.47,.61)).add(vec2(.31,.17))),rc=mix(vec3(.10,.075,.085),mix(rk.rgb,rk2.rgb,.45),.72);mk('rock',rc.mul(vc).mul(2.0),{r:.88,bump:bumpMap(lum(mix(rk,rk2,.45)),float(1.8)),cast:false});
  const pn=mx_noise_float(positionWorld.mul(26)).mul(.5).add(mx_noise_float(positionWorld.mul(70)).mul(.3));mk('stone',vc.mul(pn.mul(.35).add(.78)).mul(.55),{r:.85,bump:bumpMap(pn,float(.5))});
  const so=texture(tS,uv()),so2=texture(tS,uv().mul(2.7).add(.37));mk('soil',mix(so.rgb,so2.rgb,.35).mul(vc).mul(vec3(1.35,1.75,2.1)),{r:.95,bump:bumpMap(lum(so),float(1.6)),cast:false});
  const wd=texture(tW,uv());mk('wood',wd.rgb.mul(vc).mul(1.5),{r:.8,bump:bumpMap(lum(wd),float(1.6))});
  const weave=sin(uv().x.mul(190)).mul(sin(uv().y.mul(190))).mul(.06).add(1);
  mk('quilt',texture(tQ,uv()).rgb.mul(vc).mul(.92).mul(mx_noise_float(positionWorld.mul(60)).mul(.06).add(1)),{r:.95,cast:false});
  mk('cloth',vc.mul(weave).mul(vec3(1.02,.92,.80)),{r:.95});mk('clay',vc.mul(mx_noise_float(positionWorld.mul(vec3(18,60,18))).mul(.10).add(1)),{r:.62});
  mk('leaf',vc,{r:.7,p:{side:T.DoubleSide}});
  const Vd=normalize(cameraPosition.sub(positionWorld)),nv=saturate(dot(normalWorld,Vd)),fr=float(1).sub(nv);
  {const x=saturate(attribute('_extra','vec4')),M=new T.MeshStandardNodeMaterial({roughness:.38});M.lightsNode=only;const pulse=sin(U.t.mul(.7).add(x.z.mul(6.28))).mul(.12).add(1);
    const inner=mx_noise_float(positionWorld.mul(vec3(9,5,9)).add(Vd.mul(.8))).mul(.5).add(.5);
    const c=mix(vec3(.004,.035,.30),vec3(.012,.30,.72),smoothstep(0,1,x.x.mul(.55).add(inner.mul(.5)))).add(vec3(.12,.62,.95).mul(pow(x.y,5)).mul(.55)).add(vec3(.05,.35,.8).mul(pow(fr,2)).mul(.45)).add(vec3(.10,.55,.9).mul(smoothstep(.62,.8,inner)).mul(.35));
    const facet=dot(normalWorld,normalize(vec3(-.3,.6,.7))).mul(.35).add(.85);M.colorNode=vec3(.02,.12,.25);M.emissiveNode=c.mul(facet).mul(pulse).mul(U.pulse.mul(1.6).add(1)).mul(U.cool.mul(.7).add(.3)).mul(vec3(.80,1.02,.98));m.crystal.material=M;m.crystal.castShadow=false}
  {const x=attribute('_extra','vec4'),M=new T.MeshStandardNodeMaterial({roughness:.55});M.lightsNode=only;M.colorNode=vc.mul(.8);const pu=sin(U.t.mul(.9).add(x.z.mul(1.3))).mul(.14).add(1);M.emissiveNode=vc.mul(x.x).mul(1.15).mul(pu).mul(U.cool.mul(.6).add(.4)).mul(mix(.6,1.5,pow(fr,1.5))).add(vc.mul(baked).mul(.5));m.mush.material=M;m.mush.castShadow=false}
  {const x=attribute('_extra','vec4'),M=new T.MeshPhysicalNodeMaterial({roughness:.16,clearcoat:1,clearcoatRoughness:.06});M.lightsNode=only;M.colorNode=mix(vec3(.38,.09,.002),vec3(.85,.34,.012),x.x);
    const glow=mix(vec3(.30,.05,.0005),vec3(1.15,.40,.012),saturate(x.x.mul(.75).add(pow(fr,1.3).mul(.55)).sub(.12)));M.emissiveNode=glow.mul(float(.30).add(U.flick.mul(U.fire).mul(.45)));m.honey.material=M;m.honey.castShadow=true;m.honey.receiveShadow=false}
  {const M=new T.MeshPhysicalNodeMaterial({roughness:.06,transparent:true,depthWrite:false,clearcoat:1,clearcoatRoughness:.03});M.colorNode=vec3(.02,.03,.04);M.opacityNode=mix(float(.07),float(.75),pow(fr,2.0));M.emissiveNode=vec3(1,.72,.42).mul(pow(fr,3)).mul(.32).mul(U.fire).add(vec3(.2,.5,1).mul(pow(fr,4)).mul(.25)).add(vec3(1,.85,.6).mul(smoothstep(.988,.997,dot(normalWorld,normalize(vec3(.55,.35,.75))))).mul(1.1));m.glass.material=M;m.glass.castShadow=false;m.glass.renderOrder=5}
  G.add(moss(m.soil,60000,.070,only,1),moss(m.rock,20000,.055,only,2));
  // cool lights for the characters only: they carry the light of the crystals
  const cl=new T.PointLight(0x3aa0ff,2,7,1.6);cl.position.set(-2.3,1.2,1.7);const cb=new T.PointLight(0x4a6cff,9,6,1.5);cb.position.set(-.9,2.7,-1.5);const key=new T.DirectionalLight(0xffd2a4,2.5);key.position.set(2.2,2.2,4.5);const hemi=new T.HemisphereLight(0x6a78c8,0x6b3a1c,.75);G.add(cl,cb,key,hemi,key.target);
  const charLights=lights([fireL,cl,cb,key,hemi]);
  const flame=fire();flame.position.set(1.30,.06,1.15);G.add(flame);const em=embers(fireP);G.add(em);const mo=motes();G.add(mo);
  let bu=0,pu=0;return {group:G,m,fireL,cl,cb,key,hemi,charLights,flame,burst(){bu=1},pulse(){pu=1},update(t,dt){U.t.value=t;bu*=Math.exp(-dt*1.6);pu*=Math.exp(-dt*1.3);U.pulse.value=pu*Math.sin(pu*9)**2+pu*.4;U.burst.value=bu;const f=.35*bu+.88+.10*Math.sin(t*9.1+Math.sin(t*5.3)*1.7)+.06*Math.sin(t*17.7+1)+.05*Math.sin(t*3.1);U.flick.value=f;const n=U.fire.value;fireL.intensity=10*f*n;fireL.position.set(fireP.x+.025*Math.sin(t*7.3),fireP.y+.03*Math.sin(t*8.9+1),fireP.z+.025*Math.sin(t*6.1+2));cl.intensity=2*U.cool.value;cb.intensity=9*U.cool.value;key.intensity=2.5*n;hemi.intensity=.6+.5*n;flame.visible=n>.02}}}

function moss(src,count,len,only,seed){const g=src.geometry,P=g.attributes.position,Nn=g.attributes.normal,F={getW:i=>g.userData.fur[i]/255},Ab=g.attributes._bakea,Bb=g.attributes._bakeb,I=g.index,R=rng(seed),nt=I.count/3,cdf=new Float32Array(nt);let acc=0;const a=new T.Vector3,b=new T.Vector3,c=new T.Vector3;
  for(let i=0;i<nt;i++){const x=I.getX(i*3),y=I.getX(i*3+1),z=I.getX(i*3+2),f=(F.getW(x)+F.getW(y)+F.getW(z))/3;if(f>.12){a.fromBufferAttribute(P,x);b.fromBufferAttribute(P,y).sub(a);c.fromBufferAttribute(P,z).sub(a);acc+=b.cross(c).length()*f}cdf[i]=acc}
  const pos=new Float32Array(count*5*3),nor=new Float32Array(count*15),col=new Float32Array(count*15),bk=new Float32Array(count*20),idx=new Uint32Array(count*9);const n=new T.Vector3,s=new T.Vector3,p=new T.Vector3,d=new T.Vector3,o=new T.Vector3;
  const pal=[[.13,.13,.016],[.22,.19,.022],[.33,.26,.030],[.09,.12,.025],[.38,.23,.045]];
  for(let i=0;i<count;i++){const x=R()*acc;let lo=0,hi=nt-1;while(lo<hi){const m=lo+hi>>1;cdf[m]<x?lo=m+1:hi=m}let u=R(),w=R();if(u+w>1){u=1-u;w=1-w}const id=[0,1,2].map(q=>I.getX(lo*3+q)),h=[1-u-w,u,w];p.set(0,0,0);n.set(0,0,0);const q=[0,0,0,0,0,0,0];let f=0;
    for(let m=0;m<3;m++){const z=id[m],k=h[m];p.x+=P.getX(z)*k;p.y+=P.getY(z)*k;p.z+=P.getZ(z)*k;n.x+=Nn.getX(z)*k;n.y+=Nn.getY(z)*k;n.z+=Nn.getZ(z)*k;f+=F.getW(z)*k;q[0]+=Ab.getX(z)*k;q[1]+=Ab.getY(z)*k;q[2]+=Ab.getZ(z)*k;q[3]+=Ab.getW(z)*k;q[4]+=Bb.getX(z)*k;q[5]+=Bb.getY(z)*k;q[6]+=Bb.getZ(z)*k}n.normalize();
    const cell=Math.sin(p.x*9+Math.sin(p.z*7)*2)+Math.sin(p.z*11+p.x*3),an=R()*6.283+cell;d.set(Math.cos(an),0,Math.sin(an));d.addScaledVector(n,-d.dot(n)).normalize();s.crossVectors(d,n);const l=len*(.45+f*.7)*(.6+R()*.9)*(1+.25*cell),wd=.0125*(.7+R()*.8),le=.35+R()*.9;const pc=pal[(R()*5+cell*.4+5|0)%5],vr=.75+R()*.6;
    const v0=i*5;for(let j=0;j<5;j++){const hh=[0,0,.55,.55,1][j],sd=[-1,1,-.8,.8,0][j];o.copy(p).addScaledVector(n,l*hh*(1-.25*hh*le)-.004).addScaledVector(d,l*hh*hh*le).addScaledVector(s,sd*wd*.5);const k=(v0+j)*3;pos[k]=o.x;pos[k+1]=o.y;pos[k+2]=o.z;nor[k]=n.x+d.x*.35*hh+s.x*sd*.2;nor[k+1]=n.y;nor[k+2]=n.z+d.z*.35*hh+s.z*sd*.2;const g_=(.35+.95*hh)*vr;col[k]=pc[0]*g_;col[k+1]=pc[1]*g_;col[k+2]=pc[2]*g_;const e=(v0+j)*4,m1=1.5*U.cool.value;
      const sf=v=>{v=v*v*4;return v/(1+v*1.1)*1.7};bk[e]=sf(q[0])+.05*q[3];bk[e+1]=sf(q[1])+.04*q[3];bk[e+2]=sf(q[2])+.06*q[3];bk[e+3]=q[4]*q[4]*4*2.6}
    idx.set([v0,v0+1,v0+2,v0+1,v0+3,v0+2,v0+2,v0+3,v0+4],i*9)}
  const B=new T.BufferGeometry;B.setAttribute('position',new T.BufferAttribute(pos,3));B.setAttribute('normal',new T.BufferAttribute(nor,3));B.setAttribute('mc',new T.BufferAttribute(col,3));B.setAttribute('mb',new T.BufferAttribute(bk,4));B.setIndex(new T.BufferAttribute(idx,1));
  const M=new T.MeshStandardNodeMaterial({roughness:.8,side:T.DoubleSide});M.lightsNode=only;const K=tuft([0,0,.55,.55,1]),c0=K.a('mc','vec3').mul(1.9),mb=K.a('mb','vec4',1);M.colorNode=c0;M.emissiveNode=c0.mul(mb.rgb.mul(U.cool).add(vec3(1,.4,.12).mul(mb.a).mul(U.fire).mul(U.flick)));M.normalNode=normalize(varying(transformNormalToView(normalLocal)));const r=K.mesh(B,M);r.receiveShadow=true;return r}

function fire(){const g=new T.BoxGeometry(.78,1.15,.78);g.translate(0,.575,0);const M=new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,side:T.FrontSide});
  const field=Fn(([p])=>{const y=p.y,tt=U.t;const sway=vec3(sin(tt.mul(1.7).add(y.mul(3))).mul(.05).mul(y),0,cos(tt.mul(1.3).add(y.mul(2.4))).mul(.05).mul(y));const q=p.sub(sway);
    const n1=mx_noise_float(vec3(q.x.mul(6.5),y.mul(3.0).sub(tt.mul(2.3)),q.z.mul(6.5))),n2=mx_noise_float(vec3(q.x.mul(11),y.mul(6.5).sub(tt.mul(4.1)),q.z.mul(11)).add(7));const w=n1.mul(.75).add(n2.mul(.32));
    const lick=mx_noise_float(vec3(q.x.mul(3.6),tt.mul(1.1),q.z.mul(3.6)).add(3)).mul(.30);
    const h=U.fire.mul(.62).add(.16).add(U.burst.mul(.25)).add(lick.mul(1.5));const r=length(q.xz);const env=float(.29).mul(pow(max(float(1).sub(y.div(h)),0),.8)).mul(smoothstep(-.02,.13,y).mul(.45).add(.55));
    return env.sub(r).add(w.mul(.23).mul(smoothstep(0,.4,y).mul(1.1).add(.25)))});
  M.colorNode=Fn(()=>{const ro=modelWorldMatrixInverse.mul(vec4(cameraPosition,1)).xyz,rd=normalize(positionLocal.sub(ro));const st=float(.036).toVar();const p=positionLocal.toVar(),acc=vec3(0).toVar();
    Loop(30,({i})=>{const d=field(p);const de=smoothstep(0,.115,d);const heat=saturate(d.mul(7.5).add(float(.30).sub(p.y.mul(.42))));
      const c=mix(vec3(.75,.075,.004),mix(vec3(1.15,.30,.012),vec3(1.2,.72,.13),smoothstep(.55,1,heat)),smoothstep(.05,.6,heat));acc.addAssign(c.mul(de).mul(st).mul(3.7));p.addAssign(rd.mul(st));
      const e=max(max(abs(p.x),abs(p.z)).sub(.40),max(p.y.sub(1.16),p.y.negate()));If(e.greaterThan(.01),()=>{N.Break()})});
    return acc.mul(U.fire)})();
  M.opacityNode=float(1);const m=new T.Mesh(g,M);m.renderOrder=6;return m}

function embers(c){const n=46,m=new T.InstancedMesh(new T.IcosahedronGeometry(.0075,0),new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending}),n);const i=float(instanceIndex),a=hash(i),b=hash(i.add(71)),d=hash(i.add(143));const life=fract(U.t.mul(a.mul(.16).add(.14)).add(b));const y=life.mul(d.mul(1.5).add(1.0));
  const o=vec3(sin(life.mul(7).add(a.mul(20))).mul(.16).mul(life.add(.3)).add(a.sub(.5).mul(.24)),y,cos(life.mul(6).add(b.mul(20))).mul(.16).mul(life.add(.3)).add(b.sub(.5).mul(.24)));m.material.positionNode=positionLocal.mul(float(1).sub(life).mul(1.5).mul(d.add(.4))).add(o).add(vec3(c.x,c.y-.1,c.z));m.material.colorNode=mix(vec3(2.6,1.3,.35),vec3(1.8,.35,.05),life).mul(smoothstep(0,.08,life)).mul(smoothstep(1,.6,life)).mul(U.fire);m.frustumCulled=false;return m}
function motes(){const n=54,m=new T.InstancedMesh(new T.IcosahedronGeometry(.009,0),new T.MeshBasicNodeMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending}),n);const i=float(instanceIndex),a=hash(i.add(5)),b=hash(i.add(9)),d=hash(i.add(77));const p=vec3(a.sub(.5).mul(6.4),b.mul(2.6).add(.35),d.mul(3.6).sub(1.3));
  const o=vec3(sin(U.t.mul(.21).add(a.mul(30))).mul(.25),sin(U.t.mul(.17).add(b.mul(30))).mul(.2),cos(U.t.mul(.19).add(d.mul(30))).mul(.25));m.material.positionNode=positionLocal.mul(a.mul(.9).add(.4)).add(p).add(o);m.material.colorNode=mix(vec3(.12,.65,1.4),vec3(.55,.3,1.4),step(.6,b)).mul(sin(U.t.mul(d.add(.5)).add(b.mul(40))).mul(.5).add(.55));m.frustumCulled=false;return m}

// honey pot the bear eats from, turned on a wheel: a real lathe, not a sprite
export function honeyPot(den){const g=new T.Group;const pr=[[.001,0],[.13,0],[.155,.012],[.215,.10],[.228,.18],[.200,.27],[.168,.305],[.170,.325],[.196,.345],[.192,.356],[.160,.345],[.150,.30],[.170,.24]].map(p=>new T.Vector2(...p));const cu=new T.SplineCurve(pr);
  const clay=new T.MeshStandardNodeMaterial({roughness:.6,side:T.DoubleSide});const y=positionLocal.y,a=N.atan(positionLocal.z,positionLocal.x);const zz=abs(fract(a.mul(18/6.28318)).sub(.5)).mul(2),h=y.sub(.17).div(.034);const band=step(abs(h),1),line=step(abs(h.sub(zz.mul(1.4).sub(.7))),.34).mul(band),edge=step(abs(abs(h).sub(1.18)),.13);
  clay.colorNode=mix(vec3(.50,.155,.062).mul(mx_noise_float(positionLocal.mul(vec3(14,70,14))).mul(.12).add(1)).mul(float(1).sub(band.mul(.3))),vec3(.86,.58,.30),max(line,edge));clay.lightsNode=den.charLights;clay.emissiveNode=vec3(.5,.155,.06).mul(.05);
  const m=new T.Mesh(new T.LatheGeometry(cu.getPoints(90),64),clay);m.castShadow=m.receiveShadow=true;const hm=new T.MeshPhysicalNodeMaterial({roughness:.3,clearcoat:.7,clearcoatRoughness:.12});hm.colorNode=vec3(.62,.19,.004);hm.emissiveNode=vec3(1,.30,.004).mul(.34);hm.lightsNode=lights([den.fireL]);
  const sg=new T.SphereGeometry(.163,48,16,0,6.2832,0,Math.PI/2);sg.scale(1,.12,1);const s=new T.Mesh(sg,hm);s.position.y=.305;const pts=[];for(let i=0;i<=20;i++){const t=i/20;pts.push(new T.Vector3(Math.cos(1.1)*(.17+.045*Math.sin(t*2.2)+.02*t),.352-.17*t*t-.01,Math.sin(1.1)*(.17+.045*Math.sin(t*2.2)+.02*t)))}
  const dg=new T.TubeGeometry(new T.CatmullRomCurve3(pts),30,.016,12);const dr=new T.Mesh(dg,hm);const drop=new T.Mesh(new T.SphereGeometry(.023,20,16),hm);drop.position.copy(pts[20]);drop.scale.y=1.35;g.add(m,s,dr,drop);
  const smear=new T.Mesh(blob(),hm);smear.visible=false;return {g,smear,hm}}
function blob(){const b=new T.SphereGeometry(1,28,20),p=b.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=1+.12*Math.sin(x*5+1)*Math.sin(z*6)+.1*Math.sin(y*7);p.setXYZ(i,x*.082*k,y*.040*k,z*.070*k)}b.computeVertexNormals();return b}
