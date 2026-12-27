// The cat's porch at night: baked moon and window light, live lantern, roses that sway.
import * as T from 'three/webgpu';import * as N from 'three/tsl';
import {attribute,float,vec2,vec3,mix,smoothstep,uv,texture,pow,saturate,dot,normalize,normalWorld,positionWorld,positionLocal,cameraPosition,sin,cos,mx_noise_float,bumpMap,lights,fract,abs,hash} from 'three/tsl';
import {loadPak} from './pak.js';import {rng} from './character.js';import {mkU,loadTex,baker,lum,sway,grass,sky,fireflies,flameDrop,V3} from './setlib.js';
export const LAMP=V3(3.29,1.307,-.62);
export async function loadPorch(base){const U=mkU(),[m,[tW,tQ,tP,tS]]=await Promise.all([loadPak(base+'porch.bin'),loadTex(['wood','quilt','print','soil'],base)]);const G=new T.Group;Object.values(m).forEach(o=>G.add(o));
  const lamp=new T.PointLight(0xffa552,9,10,1.5);lamp.position.copy(LAMP);// its light on the set is baked, live only on characters and leaves

  const moon=new T.DirectionalLight(0xb4c8ff,1.15);moon.position.set(-2.6,5.0,6.2);moon.castShadow=true;moon.shadow.mapSize.set(2048,2048);Object.assign(moon.shadow.camera,{left:-4.6,right:4.6,top:3.8,bottom:-3.2,near:1,far:15});moon.shadow.bias=-.0008;moon.shadow.normalBias=.025;moon.shadow.radius=6;
  G.add(lamp,moon,moon.target);const set=lights([moon]),leafL=lights([lamp,moon]);const {vc,A,B,baked,mk}=baker(m,U,set,{cool:2.0,warm:7});
  const wd=texture(tW,uv());mk('wood',wd.rgb.mul(vc).mul(1.55),{r:.78,bump:bumpMap(lum(wd),float(1.5))});
  const wp=texture(tW,uv().mul(vec2(1,1.3)));const wear=smoothstep(.18,.05,lum(wp));mk('paint',mix(vc.mul(lum(wp).mul(.55).add(.78)),vec3(.30,.20,.13),wear.mul(.25)),{r:.55,bump:bumpMap(lum(wp),float(.8))});
  const weave=sin(uv().x.mul(420)).mul(sin(uv().y.mul(420))).mul(.07).add(1);
  mk('quilt',texture(tQ,uv()).rgb.mul(vc).mul(.95),{r:.95});mk('print',texture(tP,uv()).rgb.mul(vc).mul(weave),{r:.92});mk('cloth',vc.mul(mx_noise_float(positionWorld.mul(80)).mul(.10).add(1)),{r:.9,p:{side:T.DoubleSide}});
  mk('brass',vc.mul(mx_noise_float(positionWorld.mul(14)).mul(.22).add(.95)),{r:.34,metal:.55});mk('china',vc,{phys:true,r:.22,p:{clearcoat:1,clearcoatRoughness:.08}});mk('milk',vc,{phys:true,r:.25,p:{clearcoat:.6}});
  const so=texture(tS,uv());mk('soil',so.rgb.mul(vc),{r:.95,cast:false});
  const back=N.normalize(N.varying(N.transformNormalToView(N.normalLocal)));
  // leaves let some lantern light through; petals glow softly from inside
  mk('leaf',vc.mul(1.15),{r:.55,lights:leafL,cast:true,pos:sway(U,.012),p:{side:T.DoubleSide}});mk('petal',vc.mul(mix(.75,1.15,attribute('_extra','vec4').x)),{r:.6,pos:sway(U,.012),p:{side:T.DoubleSide},em:vc.mul(vec3(.10,.05,.07)).mul(U.cool),lights:leafL});
  const Vd=normalize(cameraPosition.sub(positionWorld)),fr=float(1).sub(saturate(dot(normalWorld,Vd)));
  {const M=new T.MeshBasicNodeMaterial(),q=uv(),r=N.length(q.mul(vec2(.8,1)).sub(vec2(.05,-.25)));const n=mx_noise_float(positionWorld.mul(vec3(3,5,1))).mul(.12);M.colorNode=mix(vec3(2.1,1.32,.48),vec3(.95,.36,.07),smoothstep(.05,1.25,r.add(n))).mul(U.warm.mul(.95).add(.05));m.glow.material=M;m.glow.castShadow=false}
  {const M=new T.MeshPhysicalNodeMaterial({roughness:.08,transparent:true,depthWrite:false});M.lightsNode=set;M.colorNode=vec3(.05,.04,.03);M.opacityNode=mix(float(.22),float(.8),pow(fr,1.6));M.emissiveNode=mix(vec3(1.5,.72,.17),vec3(.9,.42,.10),fr).mul(U.warm).mul(U.flick).mul(.75).add(vec3(.10,.16,.30).mul(pow(fr,2)));m.glass.material=M;m.glass.castShadow=false;m.glass.renderOrder=5}
  G.add(grass(m.soil,U,set,{count:26000,len:.30,width:.026,keep:(x,y,z)=>z>-5&&z<4&&x>.5||x<-2.5&&z>1.8?1:.12}));
  G.add(sky(U,[8.4,6.6,-30]));const fl=flameDrop(U,.12);fl.position.copy(LAMP).add(V3(0,-.075,0));G.add(fl,fireflies(U,34,[-2,6.5,.1,2.9,-6,-1.9]),fireflies(U,9,[-3.2,3.4,.4,2.2,1.6,2.8],{seed:50,size:.010}));
  // lights only for characters and toys
  const key=new T.DirectionalLight(0xffe2c4,1.55);key.position.set(.8,2.6,5);const rimL=new T.PointLight(0x5c86ff,7,6,1.5);rimL.position.set(-2.2,2.5,-1.0);const hemi=new T.HemisphereLight(0x7f97e6,0x7a5236,.85);G.add(key,key.target,rimL,hemi);const charLights=lights([lamp,moon,key,rimL,hemi]);
  let bu=0;return{group:G,m,U,lamp,moon,key,rimL,hemi,charLights,set,burst(){bu=1},update(t,dt){U.t.value=t;bu*=Math.exp(-dt*1.8);const f=.93+.04*Math.sin(t*6.3+Math.sin(t*3.1)*1.6)+.03*Math.sin(t*13.7+1)+bu*.5;U.flick.value=f;const n=U.warm.value,c=U.cool.value;lamp.intensity=14*f*n;moon.intensity=1.15*c;key.intensity=.35+1.2*n;hemi.intensity=.55*c+.3*n;rimL.intensity=7*c}}}
// a ball of yarn: dozens of real strands wound round a core
export function yarn(P,col=0xc2546a){const g=new T.Group,R=rng(4),M=new T.MeshStandardNodeMaterial({roughness:.95}),c=new T.Color(col),q=uv();M.colorNode=vec3(c.r,c.g,c.b).mul(sin(q.x.mul(520).add(q.y.mul(12.56))).mul(.22).add(.95)).mul(hash(float(N.instanceIndex)).mul(.3).add(.8));M.lightsNode=P.charLights;const r=.165,n=96,im=new T.InstancedMesh(new T.TorusGeometry(r,.0095,7,64),M,n),X=new T.Matrix4,Q=new T.Quaternion,V=new T.Vector3;let ax=V3(1,0,0);
  for(let i=0;i<n;i++){if(i%8==0)ax=V3(R()-.5,R()-.5,R()-.5).normalize();const e=ax.clone().add(V3(R()-.5,R()-.5,R()-.5).multiplyScalar(.10)).normalize();const off=((i%8)-3.5)*.0175,k=Math.sqrt(1-(off/r)**2);Q.setFromUnitVectors(V3(0,0,1),e);const s=k*(1+(i/n)*.05);X.compose(V.copy(e).multiplyScalar(off),Q,V3(s,s,1));im.setMatrixAt(i,X)}
  const core=new T.Mesh(new T.SphereGeometry(r*.985,40,28),M.clone());core.material.colorNode=vec3(c.r,c.g,c.b).mul(.35);core.material.lightsNode=P.charLights;im.castShadow=core.castShadow=im.receiveShadow=true;g.add(im,core);
  const mat=new T.MeshStandardNodeMaterial({roughness:.95});mat.colorNode=vec3(c.r,c.g,c.b).mul(sin(uv().x.mul(420).add(uv().y.mul(6.28))).mul(.2).add(.95));mat.lightsNode=P.charLights;return{g,mat,r:r+.012,thread(pts){return new T.TubeGeometry(new T.CatmullRomCurve3(pts),70,.0095,7)}}}
// a grey felt mouse
export function toyMouse(P){const g=new T.Group,M=new T.MeshStandardNodeMaterial({roughness:.98});const n=mx_noise_float(positionLocal.mul(95)).mul(.16).add(mx_noise_float(positionLocal.mul(30)).mul(.10));M.colorNode=vec3(.20,.185,.20).mul(n.add(1));M.lightsNode=P.charLights;
  const b=new T.SphereGeometry(1,40,28),p=b.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=z>0?1-.72*Math.pow(z,1.5):1;p.setXYZ(i,x*.078*k,Math.max(-.052,y*.080*k)-(z>0?.012*z:0),z*.150)}b.computeVertexNormals();const add=(ge,mt,...pos)=>{const o=new T.Mesh(ge,mt);o.position.set(...pos);o.castShadow=o.receiveShadow=true;g.add(o);return o};add(b,M,0,.052,0);
  const pk=new T.MeshStandardNodeMaterial({color:0xd98c8c,roughness:.9});pk.lightsNode=P.charLights;const bk=new T.MeshPhysicalNodeMaterial({color:0x0a0808,roughness:.15,clearcoat:1});bk.lightsNode=P.charLights;
  for(const s of[1,-1]){const e=new T.SphereGeometry(.040,24,16);e.scale(1,1,.28);const a=add(e,M,s*.048,.125,.035);a.rotation.set(-.25,s*.5,-s*.3);const e2=new T.SphereGeometry(.029,24,16);e2.scale(1,1,.25);const a2=add(e2,pk,s*.050,.125,.046);a2.rotation.copy(a.rotation);add(new T.SphereGeometry(.0105,16,12),bk,s*.036,.078,.096)}add(new T.SphereGeometry(.013,16,12),pk,0,.042,.150);
  add(new T.TubeGeometry(new T.CatmullRomCurve3([V3(0,.04,-.14),V3(.02,.02,-.22),V3(.10,.012,-.28),V3(.17,.012,-.22),V3(.24,.012,-.26)]),40,.009,8),pk,0,0,0);return g}
