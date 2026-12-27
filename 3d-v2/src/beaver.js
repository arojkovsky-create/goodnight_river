// The beaver: patchwork waistcoat, scaly paddle, front teeth, whiskers; poses and rig.
import * as T from 'three/webgpu';
import {attribute,vec2,vec3,float,mix,smoothstep,sin,abs,fract,floor,hash,uv,length,min,max,step,mx_noise_float,bumpMap,positionLocal,dot} from 'three/tsl';
import {Rig} from './rig.js';import {loadCharacter,rng} from './character.js';

function vestMat(){const M=new T.MeshStandardNodeMaterial({roughness:.93,side:T.DoubleSide});const e=attribute('_extra','vec4'),u=uv(),S=vec2(5.9,5.9);
  const p=u.mul(S).add(vec2(.5,.12)),id=floor(p),f=fract(p),h=hash(id.x.add(20).mul(13).add(id.y.mul(37))),h2=hash(id.x.add(20).mul(29).add(id.y.mul(11)).add(5));
  // six cloths: moss, plum, brick, denim, ochre, teal
  const pal=[[.13,.20,.045],[.17,.055,.15],[.36,.075,.045],[.045,.10,.24],[.42,.23,.045],[.035,.19,.17]].map(c=>vec3(...c));const k=floor(fract(h.add(id.x.mul(.37)).add(id.y.mul(.21))).mul(6));let c=pal[0];for(let i=1;i<6;i++)c=mix(c,pal[i],step(i-.5,k));
  const pt=floor(h2.mul(4)),g=f.mul(5),ging=step(.5,fract(g.x)).add(step(.5,fract(g.y))).mul(.5),dots=smoothstep(.30,.22,length(fract(f.mul(4)).sub(.5))),str=smoothstep(.12,.2,abs(fract(f.x.mul(4)).sub(.5)));
  const light=mix(c,vec3(.78,.70,.55),.72);let pc=mix(mix(c,light,ging),mix(c,light,dots),step(.5,pt));pc=mix(pc,mix(light,c,str),step(1.5,pt));pc=mix(pc,c,step(2.5,pt));
  const ed=min(min(f.x,f.y),min(float(1).sub(f.x),float(1).sub(f.y))),seam=smoothstep(.0,.05,ed),along=mix(f.x,f.y,step(min(f.x,float(1).sub(f.x)),min(f.y,float(1).sub(f.y)))),stitch=smoothstep(.018,.008,abs(ed.sub(.085))).mul(smoothstep(.22,.28,abs(fract(along.mul(9)).sub(.5))));
  const weave=sin(u.x.mul(900)).mul(sin(u.y.mul(900))),nz=mx_noise_float(vec3(u.mul(38),1));pc=pc.mul(mix(.45,1,seam)).mul(nz.mul(.14).add(1)).mul(weave.mul(.05).add(1));pc=mix(pc,vec3(.85,.78,.62),stitch.mul(.85));
  const lining=vec3(.30,.17,.085).mul(nz.mul(.1).add(1));const outer=smoothstep(.030,.040,e.x);M.colorNode=mix(lining,pc,outer).mul(attribute('color','vec4').w);
  M.normalNode=bumpMap(seam.mul(.9).add(stitch.mul(.35)).add(nz.mul(.12)).mul(outer),float(1.1));return M}
function tailMat(){const M=new T.MeshPhysicalNodeMaterial({roughness:.46,clearcoat:.35,clearcoatRoughness:.4});const u=uv(),a=u.x.add(u.y).mul(17),b=u.x.sub(u.y).mul(17),f=vec2(fract(a),fract(b)),ed=min(min(f.x,f.y),min(float(1).sub(f.x),float(1).sub(f.y))),s=smoothstep(.03,.20,ed),h=hash(floor(a).add(90).mul(7).add(floor(b).mul(31)));
  M.colorNode=mix(vec3(.030,.018,.014),vec3(.125,.085,.066),s).mul(h.mul(.5).add(.75)).mul(attribute('color','vec4').w);M.normalNode=bumpMap(s.add(f.x.add(f.y).mul(.18)),float(1.3));return M}
function whiskers(hc){const g=new T.Group,M=new T.MeshStandardNodeMaterial({color:0xe9dcc4,roughness:.5}),R=rng(4);for(const s of [1,-1])for(let i=0;i<5;i++){const y=(i-2)*.020,x0=s*(.135+R()*.02),L=.26+R()*.08,c=new T.CatmullRomCurve3([new T.Vector3(x0,-.070+y,.330-Math.abs(y)*.3),new T.Vector3(x0+s*L*.5,-.055+y*2.2,.345),new T.Vector3(x0+s*L,-.095+y*4,.29)]);
    const t=new T.TubeGeometry(c,14,.0026,5),p=t.attributes.position,q=new T.Vector3;for(let j=0;j<=14;j++){c.getPointAt(j/14,q);const k=1-.8*j/14;for(let m=0;m<=5;m++){const n=j*6+m;p.setXYZ(n,q.x+(p.getX(n)-q.x)*k,q.y+(p.getY(n)-q.y)*k,q.z+(p.getZ(n)-q.z)*k)}}g.add(new T.Mesh(t,M))}g.position.copy(hc);return g}

export async function loadBeaver(base,{furCount=62000}={}){const meta=await(await fetch(base+'beaver.json')).json();
  const ch=await loadCharacter(base+'beaver.glb',{meta,fur:{count:furCount,len:.082,width:.0105},eye:{iris:.98,pupil:.56,c1:0x7a4018,c2:0x36180a,ring:0x140904},eyeYaw:.30,lid:0x5f3118,lash:0x1c0d06});
  const p=ch.parts;p.vest.material=vestMat();p.paddle.material=tailMat();p.buttons.material=new T.MeshPhysicalNodeMaterial({color:0xd9a550,roughness:.35,clearcoat:.6});p.teeth.material=new T.MeshPhysicalNodeMaterial({color:0xfff0d2,roughness:.25,clearcoat:.8});p.claws.material.color.set(0x1c1312);
  const hc=new T.Vector3(...meta.head).sub(ch.B.head.getWorldPosition(new T.Vector3));ch.whisk=whiskers(hc);ch.B.head.add(ch.whisk);return ch}

export const sit={root:[0,0,0],rootRot:[0,0,0],hips:[-.04,0,0],spine:[.03,0,0],chest:[.05,0,0],neck:[.04,0,0],head:[-.02,0,0],jaw:[-.12],
  handL:[.50,.56,.50],handR:[-.50,.56,.50],handLRot:[.2,-.2,0],handRRot:[.2,.2,0],elbowL:[1,-.2,-.5],elbowR:[-1,-.2,-.5],
  footL:[.45,.16,.68],footR:[-.45,.16,.68],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[.35,1,.1],kneeR:[-.35,1,.1],tail:[.02,.80,0],tail2:[0,.45,0],tail3:[0,.25,0],
  lid:-.08,lidLow:.05,lidTilt:0,look:[0,0],browL:[0,0,-.06],browR:[0,0,.06],browLY:0,browRY:0,earL:[0,0,0],earR:[0,0,0]};
export const calm={jaw:[-.12],browL:[0,0,-.06],browR:[0,0,.06],browLY:0,browRY:0,lid:-.08,lidLow:.05};
export const smile={jaw:[.14],browL:[0,0,-.02],browR:[0,0,.02],browLY:.016,browRY:.016,lid:-.16,lidLow:.32};
export const soft={root:[3.4,1],hips:[3.6,.95],spine:[4,.9],chest:[4.5,.88],neck:[5.2,.8],head:[5.8,.74],hand:[5.6,.82],handLRot:[5.6,.9],handRRot:[5.6,.9],foot:[4.6,.94],elbow:[4.5,1],knee:[4.5,1],ear:[12,.36],earL:[12,.36],earR:[12,.36],jaw:[15,.8],lid:[10,1],browL:[9,.8],browR:[9,.8],look:[14,1],tail:[7,.6],tail2:[7,.45],tail3:[7,.38]};
export const beaverRig=(ch,base=sit)=>{const r=new Rig(ch,base,soft);r.layers.push(()=>{if(!r.bl)r.blink=-1});return r};
export const wave1={...sit,...smile,handR:[-.84,1.36,.30],handRRot:[-1.5,.1,.15],elbowR:[-1,-.8,-.2],chest:[.02,0,.05],head:[-.04,.05,-.14]};
export const wave2={handR:[-1.0,1.27,.30],handRRot:[-1.5,.1,.70],head:[-.02,.05,-.06],chest:[.02,0,.02]};
// a branch held like a cob of corn
export const hold={...sit,...calm,handL:[.26,.80,.58],handR:[-.26,.80,.58],handLRot:[.1,-.55,.5],handRRot:[.1,.55,-.5],elbowL:[1,-.5,-.3],elbowR:[-1,-.5,-.3],head:[.14,0,0],look:[0,-.2]};
export const gnaw={...hold,handL:[.27,1.17,.63],handR:[-.27,1.17,.63],handLRot:[-.5,-.55,.4],handRRot:[-.5,.55,-.4],elbowL:[1,-.6,-.1],elbowR:[-1,-.6,-.1],head:[.12,0,0],neck:[.10,0,0],jaw:[.12],lid:.15,lidLow:.25,look:[0,-.25],browLY:.012,browRY:.012};
export const munch={...hold,handL:[.27,.92,.60],handR:[-.27,.92,.60],head:[-.04,.05,.06],lid:.10,lidLow:.4,look:[0,0]};
export const yawn={...sit,jaw:[.55],lid:1,lidLow:.4,browL:[0,0,-.08],browR:[0,0,.08],browLY:.028,browRY:.028,head:[-.24,.05,.07],neck:[-.08,0,0],chest:[-.14,0,0],spine:[-.06,0,0],handR:[-.20,1.24,.66],handRRot:[-1,1.05,0],elbowR:[-1,-.3,.1],handL:[.92,1.42,.12],handLRot:[-1.4,-.2,-.4],elbowL:[.7,-.5,-.6],earL:[.2,0,-.2],earR:[.2,0,.2],tail:[.35,.80,0],tail2:[.2,.45,0]};
export const crouch={...sit,root:[0,-.02,-.24],hips:[.66,0,0],spine:[.12,0,0],chest:[.08,0,0],neck:[.05,0,0],head:[-.62,.08,0],handL:[.40,.08,.82],handR:[-.40,.08,.82],handLRot:[-.3,.1,0],handRRot:[-.3,-.1,0],elbowL:[1,.3,-.5],elbowR:[-1,.3,-.5],tail:[-.5,.6,0],lid:.45};
export const lie={...crouch,root:[0,-.10,-.38],hips:[1.14,0,0],spine:[.12,0,.04],chest:[.08,0,.03],neck:[.10,0,0],head:[-1.20,.22,.08],handL:[.20,.10,.98],handR:[-.22,.10,.96],handLRot:[-.25,-1.1,0],handRRot:[-.25,1.05,0],elbowL:[1,-.6,.2],elbowR:[-1,-.6,.2],footL:[.52,.10,.04],footR:[-.52,.10,.04],footLRot:[1.45,.35,0],footRRot:[1.45,-.35,0],kneeL:[.7,1,.8],kneeR:[-.7,1,.8],tail:[-1.02,.55,0],tail2:[-.05,.4,0],lid:.4};
export const asleep={...lie,neck:[.14,0,0],head:[-1.02,.26,.18],lid:1,lidLow:.6,browL:[0,0,.02],browR:[0,0,-.02],browLY:-.008,browRY:-.008,jaw:[-.12],earL:[.15,0,-.12],earR:[.15,0,.12]};

// ---- as a guest in somebody else's home (guest.js) ----
export const make=async(base,n)=>beaverRig(await loadBeaver(base,n?{furCount:n*.86|0}:{}),sit);
const giggle=n=>[...Array(n)].map((_,i)=>[i*.22,{...sit,...smile,jaw:[.26],lid:.7,lidLow:.6,chest:[-.05+(i%2)*.10,0,0],head:[-.12+(i%2)*.10,.08*(i%2?1:-1),.05],handL:[.36,.74,.60],handR:[-.36,.74,.60],handLRot:[0,-1,0],handRRot:[0,1,0],tail:[(i%2)*.5,.80,0]}]);
export const act={height:1.85,rest:{...sit,...calm},greet:[[0,wave1],[.45,wave2],[.8,wave1],[1.15,wave2],[1.5,wave1]],laugh:[...giggle(6),[1.6,{...sit,...calm}]],sleepy:[[0,{...sit,lid:.5,head:[.08,0,.06]}],[.8,yawn],[2.9,{...sit,lid:.65,head:[.12,0,.10]}],[3.8,crouch],[4.9,lie]],night:[[0,{...lie,lid:.6}],[1.4,asleep]],helmet:.62};
