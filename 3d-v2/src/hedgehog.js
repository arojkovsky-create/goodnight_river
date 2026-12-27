// The hedgehog: real quills on top of the shared character, its poses and its rig.
import * as T from 'three/webgpu';
import {attribute,vec3,mix,smoothstep,float,normalWorld,cameraPosition,positionWorld,normalize,dot,saturate,pow} from 'three/tsl';
import {Rig} from './rig.js';import {loadCharacter,rng,rim} from './character.js';

// ---- quills: tapered, banded, skinned needles with one "bristle" morph ----
export function buildQuills(body,{count=6200,len=.185,rad=.0082,seed=11}={}){
  const g=body.geometry,P=g.attributes.position,N=g.attributes.normal,X=g.attributes._extra,J=g.attributes.skinIndex,W=g.attributes.skinWeight,I=g.index,R=rng(seed),nt=I.count/3,cdf=new Float32Array(nt);let acc=0;
  const a=new T.Vector3,b=new T.Vector3,c=new T.Vector3;
  for(let i=0;i<nt;i++){const x=I.getX(i*3),y=I.getX(i*3+1),z=I.getX(i*3+2),f=(X.getW(x)+X.getW(y)+X.getW(z))/3;if(f>.10){a.fromBufferAttribute(P,x);b.fromBufferAttribute(P,y).sub(a);c.fromBufferAttribute(P,z).sub(a);acc+=b.cross(c).length()*(.35+.65*f)*(f<.8?1.7:1)}cdf[i]=acc}
  const S=4,H=[0,.10,.55,.86],RD=[.55,1,.86,.42],VP=S*4+1,TP=S*2*3+S,nv=count*VP,pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),mo=new Float32Array(nv*3),q4=new Float32Array(nv*4),si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4),idx=new Uint32Array(count*TP*3);
  const p=new T.Vector3,n=new T.Vector3,d=new T.Vector3,s=new T.Vector3,u=new T.Vector3,o=new T.Vector3,d2=new T.Vector3,m=new T.Vector3;let v=0,k=0;
  const grid=new Map,cell=.013,key=(x,y,z)=>x*73856093^y*19349663^z*83492791;let made=0,tries=0;
  while(made<count&&tries<count*9){tries++;const x=R()*acc;let lo=0,hi=nt-1;while(lo<hi){const q=lo+hi>>1;cdf[q]<x?lo=q+1:hi=q}let e=R(),w=R();if(e+w>1){e=1-e;w=1-w}const h=[1-e-w,e,w],id=[0,1,2].map(i=>I.getX(lo*3+i));p.set(0,0,0);n.set(0,0,0);d.set(0,0,0);let L=0;const ac={};
    for(let i=0;i<3;i++){const z=id[i],t=h[i];p.x+=P.getX(z)*t;p.y+=P.getY(z)*t;p.z+=P.getZ(z)*t;n.x+=N.getX(z)*t;n.y+=N.getY(z)*t;n.z+=N.getZ(z)*t;d.x+=X.getX(z)*t;d.y+=X.getY(z)*t;d.z+=X.getZ(z)*t;L+=X.getW(z)*t;for(let j=0;j<4;j++){const B=J.getComponent(z,j),y=W.getComponent(z,j)*t;if(y)ac[B]=(ac[B]||0)+y}}
    // even spacing: reject a needle that would grow right next to another
    const gx=Math.round(p.x/cell),gy=Math.round(p.y/cell),gz=Math.round(p.z/cell),kk=key(gx,gy,gz);if(grid.has(kk)&&tries<count*7)continue;grid.set(kk,1);
    n.normalize();const j=()=>(R()-.5)*.34;d.normalize().add(o.set(j(),j(),j())).normalize();const l=len*(.30+.70*Math.min(1,L*1.15))*(.78+R()*.42),r=rad*(.8+R()*.4)*(.6+.4*L),tone=.78+R()*.44,ban=(R()-.5)*.12;
    s.crossVectors(d,Math.abs(d.y)>.9?o.set(1,0,0):o.set(0,1,0)).normalize();u.crossVectors(d,s);d2.copy(d).lerp(n,.75).normalize();
    const ws=Object.entries(ac).sort((A,B)=>B[1]-A[1]).slice(0,4),sum=ws.reduce((A,B)=>A+B[1],0),jj=[0,0,0,0],wj=[0,0,0,0];let left=255;ws.forEach((q,i)=>{jj[i]=+q[0];wj[i]=Math.min(left,Math.round(q[1]/sum*255));left-=wj[i]});wj[0]+=left;const v0=v;
    const put=(hh,rr,an)=>{const ca=Math.cos(an)*rr,sa=Math.sin(an)*rr;const z=l*hh-.010,bend=l*.10*hh*hh;pos[v*3]=p.x+d.x*z+n.x*bend+s.x*ca+u.x*sa;pos[v*3+1]=p.y+d.y*z+n.y*bend+s.y*ca+u.y*sa;pos[v*3+2]=p.z+d.z*z+n.z*bend+s.z*ca+u.z*sa;
      m.copy(d2).sub(d).multiplyScalar(l*hh*1.1).addScaledVector(d2,l*hh*.12);mo[v*3]=m.x;mo[v*3+1]=m.y;mo[v*3+2]=m.z;
      o.set(0,0,0).addScaledVector(s,Math.cos(an)).addScaledVector(u,Math.sin(an)).addScaledVector(n,.55).normalize();nor[v*3]=o.x;nor[v*3+1]=o.y;nor[v*3+2]=o.z;q4[v*4]=hh+ban*(hh>.1&&hh<1?1:0);q4[v*4+1]=tone;q4[v*4+2]=L;q4[v*4+3]=hh;for(let y=0;y<4;y++){si[v*4+y]=jj[y];sw[v*4+y]=wj[y]}v++};
    for(let i=0;i<4;i++)for(let q=0;q<S;q++)put(H[i],r*RD[i],q/S*6.2832);put(1,0,0);
    for(let i=0;i<3;i++)for(let q=0;q<S;q++){const A=v0+i*S+q,B=v0+i*S+(q+1)%S;idx.set([A,B,A+S,B,B+S,A+S],k);k+=6}for(let q=0;q<S;q++){idx.set([v0+3*S+q,v0+3*S+(q+1)%S,v0+4*S],k);k+=3}made++}
  const G=new T.BufferGeometry,A=(x,z,nn)=>new T.BufferAttribute(x,z,nn);G.setAttribute('position',A(pos.slice(0,v*3),3));G.setAttribute('normal',A(nor.slice(0,v*3),3));G.setAttribute('qd',A(q4.slice(0,v*4),4));G.setAttribute('skinIndex',A(si.slice(0,v*4),4));G.setAttribute('skinWeight',A(sw.slice(0,v*4),4,true));G.setIndex(A(idx.slice(0,k),1));G.morphAttributes.position=[A(mo.slice(0,v*3),3)];G.morphTargetsRelative=true;
  const M=new T.MeshPhysicalNodeMaterial({roughness:.46,clearcoat:.25,clearcoatRoughness:.4});const q=attribute('qd','vec4'),h=q.x;
  let col=mix(vec3(.10,.045,.020),vec3(.60,.38,.18),smoothstep(.02,.24,h));col=mix(col,vec3(.085,.034,.014),smoothstep(.34,.46,h));col=mix(col,vec3(.86,.64,.37),smoothstep(.76,.88,h));
  M.colorNode=col.mul(q.y).mul(mix(float(.22),float(1),smoothstep(0,.55,q.w)));
  const V=normalize(cameraPosition.sub(positionWorld)),f=pow(saturate(float(1).sub(dot(normalWorld,V))),2),cl=saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.7).add(.3)),wm=saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.7).add(.3));
  M.emissiveNode=rim.cool.mul(rim.coolAmt).mul(cl).add(rim.warm.mul(rim.warmAmt).mul(wm)).mul(f).mul(.55).mul(q.w);
  const mesh=new T.SkinnedMesh(G,M);mesh.name='quills';mesh.bind(body.skeleton,body.bindMatrix);mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=true;G.userData.blades=S*21;mesh.morphTargetInfluences=[0];return mesh}

export async function loadHedgehog(base,{furCount=42000,quills=6200}={}){const meta=await(await fetch(base+'hedgehog.json')).json();
  const ch=await loadCharacter(base+'hedgehog.glb',{meta,fur:{count:furCount,len:.062,width:.0085},eye:{iris:1.0,pupil:.56,c1:0x5a2f14,c2:0x2a1408,ring:0x120804},eyeYaw:.36,lid:0x8a5c3a,lash:0x2a160c});
  ch.quills=buildQuills(ch.parts.body,{count:quills});ch.parts.body.parent.add(ch.quills);ch.parts.claws.material.color.set(0x5a3b30);return ch}

// ---- poses ----
export const sit={root:[0,0,0],rootRot:[0,0,0],hips:[-.04,0,0],spine:[.03,0,0],chest:[.05,0,0],neck:[.04,0,0],head:[-.02,0,0],jaw:[-.10],
  handL:[.40,.47,.44],handR:[-.40,.47,.44],handLRot:[.2,-.2,0],handRRot:[.2,.2,0],elbowL:[1,-.3,-.5],elbowR:[-1,-.3,-.5],
  footL:[.345,.14,.58],footR:[-.345,.14,.58],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[.35,1,.1],kneeR:[-.35,1,.1],
  lid:-.26,lidLow:0,lidTilt:0,look:[0,0],browL:[0,0,.08],browR:[0,0,-.08],browLY:.004,browRY:.004,earL:[0,0,0],earR:[0,0,0],puff:0};
export const calm={jaw:[-.10],browL:[0,0,.08],browR:[0,0,-.08],browLY:.004,browRY:.004,lid:-.26,lidLow:0};
export const smile={jaw:[.12],browL:[0,0,.14],browR:[0,0,-.14],browLY:.016,browRY:.016,lid:-.30,lidLow:.34};
export const soft={root:[3.6,1],hips:[3.8,.95],spine:[4.2,.9],chest:[4.8,.86],neck:[5.6,.78],head:[6.4,.72],hand:[6,.8],handLRot:[6,.9],handRRot:[6,.9],foot:[5,.92],elbow:[5,1],knee:[5,1],ear:[13,.34],earL:[13,.34],earR:[13,.34],jaw:[14,.8],lid:[11,1],browL:[10,.8],browR:[10,.8],look:[14,1],puff:[9,.45]};
export const hedgehogRig=(ch,base=sit)=>{const r=new Rig(ch,base,soft);r.layers.push(()=>{if(!r.bl)r.blink=-1;if(ch.quills)ch.quills.morphTargetInfluences[0]=r.g('puff')[0]});return r};
export const loaf={...sit,root:[0,-.10,-.30],hips:[1.02,0,0],spine:[.10,0,0],chest:[.05,0,0],neck:[-.25,0,0],head:[-.86,0,0],
  handL:[.27,.045,.62],handR:[-.27,.045,.62],handLRot:[-.30,.15,0],handRRot:[-.30,-.15,0],elbowL:[1,.2,-.6],elbowR:[-1,.2,-.6],footL:[.33,.06,.10],footR:[-.33,.06,.10],footLRot:[1.45,.2,0],footRRot:[1.45,-.2,0],kneeL:[.7,1,.6],kneeR:[-.7,1,.6]};
export const curl={...sit,root:[0,-.06,-.16],hips:[.55,0,0],spine:[.62,0,0],chest:[.58,0,0],neck:[.42,0,0],head:[.42,0,0],handL:[.20,.30,.55],handR:[-.20,.30,.55],handLRot:[.6,-.9,0],handRRot:[.6,.9,0],elbowL:[1,-.4,.2],elbowR:[-1,-.4,.2],
  footL:[.20,.16,.50],footR:[-.20,.16,.50],footLRot:[-.2,0,0],footRRot:[-.2,0,0],lid:1,lidLow:.5,earL:[.2,0,-.25],earR:[.2,0,.25],jaw:[-.10],puff:.12};
export const wave1={...sit,...smile,handR:[-.66,1.06,.30],handRRot:[-1.5,.1,.15],elbowR:[-1,-.8,-.2],chest:[.02,0,.06],head:[-.04,.05,-.15]};
export const hold={...sit,...calm,handL:[.165,.68,.53],handR:[-.165,.68,.53],handLRot:[-.2,-1.25,.2],handRRot:[-.2,1.25,-.2],elbowL:[1,-.5,-.2],elbowR:[-1,-.5,-.2],head:[.16,0,0],look:[0,-.2]};
export const yawn={...sit,jaw:[.66],lid:1,lidLow:.4,browL:[0,0,-.08],browR:[0,0,.08],browLY:.026,browRY:.026,head:[-.20,.05,.06],neck:[-.06,0,0],chest:[-.14,0,0],spine:[-.06,0,0],handR:[-.17,.98,.56],handRRot:[-1,1.05,0],elbowR:[-1,-.3,.1],handL:[.72,1.06,.12],handLRot:[-1.4,-.2,-.4],elbowL:[.7,-.5,-.6],earL:[.2,0,-.2],earR:[.2,0,.2],puff:.35};
export const sleep={...loaf,root:[0,-.15,-.30],hips:[1.10,0,0],spine:[.12,0,.05],chest:[.10,0,.04],neck:[-.16,.10,0],head:[-.98,.24,.14],handL:[.12,.10,.86],handR:[-.17,.09,.80],handLRot:[-.2,-1.1,0],handRRot:[-.2,1.0,0],lid:1,lidLow:.6,browL:[0,0,.02],browR:[0,0,-.02],browLY:-.008,browRY:-.008,earL:[.15,0,-.12],earR:[.15,0,.12]};
export const bite={...hold,handL:[.175,.925,.55],handR:[-.175,.925,.55],handLRot:[-.5,-1.1,.2],handRRot:[-.5,1.1,-.2],elbowL:[1,-.55,-.3],elbowR:[-1,-.55,-.3],head:[.10,0,0],neck:[.10,0,0],jaw:[.46],lid:.05,browLY:.016,browRY:.016};
export const chew={...hold,handL:[.17,.74,.55],handR:[-.17,.74,.55],head:[-.04,.04,.07],lid:.12,lidLow:.45,look:[0,0]};

// ---- as a guest in somebody else's home (guest.js) ----
export const make=async(base,n)=>hedgehogRig(await loadHedgehog(base,n?{furCount:n*.6|0}:{}),sit);
const giggle=n=>[...Array(n)].map((_,i)=>[1.5+i*.2,{...sit,...smile,jaw:[.24],lid:.7,lidLow:.6,chest:[-.04+(i%2)*.09,0,0],head:[-.12+(i%2)*.09,.08*(i%2?1:-1),.05],handL:[.26,.62,.50],handR:[-.26,.62,.50],handLRot:[0,-1,0],handRRot:[0,1,0],puff:0}]);
const lowav={handR:[-.80,1.00,.30],handRRot:[-1.5,.1,.70],head:[-.02,.05,-.06]};
export const act={height:1.60,rest:{...sit,...calm},greet:[[0,wave1],[.4,lowav],[.75,wave1],[1.1,lowav],[1.45,wave1]],laugh:[[0,{...curl,puff:1}],[.9,{puff:.15}],...giggle(5),[2.7,{...sit,...calm}]],sleepy:[[0,{...sit,lid:.5,head:[.06,0,.06]}],[.7,yawn],[2.6,{...sit,lid:.65,head:[.12,0,.10]}],[3.6,{...loaf,lid:.45}]],night:[[0,{...loaf,lid:.6}],[1.3,sleep]],helmet:.62};
