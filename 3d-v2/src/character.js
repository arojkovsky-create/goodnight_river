// A sculpted character: skinned skin + real 3D fur blades + live eyes, lids and springs.
import * as T from 'three/webgpu';
import {attribute,color,float,vec3,vec4,mix,smoothstep,normalView,normalLocal,positionLocal,positionViewDirection,uniform,vertexColor,pow,saturate,dot,normalize,length,atan,sin,mx_noise_float,varying,normalWorld,cameraPosition,positionWorld,max,clamp} from 'three/tsl';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';

export function rng(seed){let a=seed>>>0;return()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}

// rim: soft light catching the edge of the fur; its colours are driven by the scene
export const rim={cool:uniform(new T.Color(0x3a6cff)),coolDir:uniform(new T.Vector3(-.6,.5,-.6)),coolAmt:uniform(.0),warm:uniform(new T.Color(0xff8a3a)),warmDir:uniform(new T.Vector3(.8,.2,.4)),warmAmt:uniform(.0)};
const rimNode=()=>{const V=normalize(cameraPosition.sub(positionWorld));const f=pow(saturate(float(1).sub(dot(normalWorld,V))),2.6);
  const c=saturate(dot(normalWorld,normalize(rim.coolDir)).mul(.7).add(.3)),w=saturate(dot(normalWorld,normalize(rim.warmDir)).mul(.7).add(.3));
  return rim.cool.mul(rim.coolAmt).mul(f).mul(c).add(rim.warm.mul(rim.warmAmt).mul(f).mul(w))};

export function buildFur(body,{count=60000,len=.075,width=.0105,lift=.42,seed=7}={}){
  const g=body.geometry,P=g.attributes.position,N=g.attributes.normal,C=g.attributes.color,F=g.attributes._fur,J=g.attributes.skinIndex,W=g.attributes.skinWeight,I=g.index,R=rng(seed);
  const nt=I.count/3,cdf=new Float32Array(nt);let acc=0;const a=new T.Vector3,b=new T.Vector3,c=new T.Vector3,e=new T.Vector3,d=new T.Vector3;
  for(let i=0;i<nt;i++){const i0=I.getX(i*3),i1=I.getX(i*3+1),i2=I.getX(i*3+2);a.fromBufferAttribute(P,i0);b.fromBufferAttribute(P,i1);c.fromBufferAttribute(P,i2);
    const ar=e.subVectors(b,a).cross(d.subVectors(c,a)).length();const f=(F.getW(i0)+F.getW(i1)+F.getW(i2))/3;acc+=f<.04?0:ar/Math.max(.12,Math.pow(f,1.15));cdf[i]=acc}
  const SEG=3,VP=SEG*2+1,nv=count*VP,pos=new Float32Array(nv*3),nor=new Float32Array(nv*3),col=new Uint8Array(nv*4),si=new Uint8Array(nv*4),sw=new Uint8Array(nv*4),idx=new Uint32Array(count*(SEG*2-1)*3);
  let v=0,k=0;const n=new T.Vector3,fl=new T.Vector3,s=new T.Vector3,p=new T.Vector3,q=new T.Vector3,o=new T.Vector3,nn=new T.Vector3;
  const wb=new Float32Array(256);
  for(let i=0;i<count;i++){const x=R()*acc;let lo=0,hi=nt-1;while(lo<hi){const m=lo+hi>>1;cdf[m]<x?lo=m+1:hi=m}
    let u=R(),w=R();if(u+w>1){u=1-u;w=1-w}const t=1-u-w,id=[I.getX(lo*3),I.getX(lo*3+1),I.getX(lo*3+2)],bw=[t,u,w];
    p.set(0,0,0);n.set(0,0,0);fl.set(0,0,0);let L=0,cr=0,cg=0,cb=0,ca=0;const acc2={};
    for(let m=0;m<3;m++){const z=id[m],h=bw[m];p.x+=P.getX(z)*h;p.y+=P.getY(z)*h;p.z+=P.getZ(z)*h;n.x+=N.getX(z)*h;n.y+=N.getY(z)*h;n.z+=N.getZ(z)*h;fl.x+=F.getX(z)*h;fl.y+=F.getY(z)*h;fl.z+=F.getZ(z)*h;L+=F.getW(z)*h;cr+=C.getX(z)*h;cg+=C.getY(z)*h;cb+=C.getZ(z)*h;ca+=C.getW(z)*h;
      for(let j=0;j<4;j++){const b_=J.getComponent(z,j),w_=W.getComponent(z,j)*h;if(w_)acc2[b_]=(acc2[b_]||0)+w_}}
    n.normalize();
    const ws=Object.entries(acc2).sort((A,B)=>B[1]-A[1]).slice(0,4);let sum=ws.reduce((A,B)=>A+B[1],0);const jj=[0,0,0,0],wj=[0,0,0,0];let left=255;ws.forEach((q_,m)=>{jj[m]=+q_[0];const r=Math.round(q_[1]/sum*255);wj[m]=Math.min(left,r);left-=wj[m]});wj[0]+=left;
    // clumps: neighbours share a lean so the coat reads as brushed locks
    const cl=Math.sin(p.x*23+Math.sin(p.y*17)*2)+Math.sin(p.y*29+p.z*19),cl2=Math.sin(p.z*31+p.x*13)+Math.sin(p.y*37);
    s.crossVectors(fl,n).normalize();fl.addScaledVector(s,cl*.16+(R()-.5)*.5).normalize();s.crossVectors(fl,n).normalize();
    const len_=len*L*(.7+R()*.55)*(1+cl2*.09),wd=width*(.55+.45*Math.min(1,L))*(.7+R()*.6),lf=lift*(.7+R()*.6)*(L<.3?.6:1),vr=(R()-.5)*.26+cl*.035,warm=(R()-.5)*.10;
    const v0=v;
    for(let j=0;j<=SEG;j++){const h=j/SEG,z=len_*h;q.copy(p).addScaledVector(fl,z*(1-.10*h)).addScaledVector(n,len_*lf*Math.sin(h*1.9)*.62-Math.min(.004,len_*.05));
      const ww=wd*(1-Math.pow(h,1.6))*(j==0?.8:1);
      for(let m=0;m<(j==SEG?1:2);m++){const sd=j==SEG?0:m?1:-1;o.copy(q).addScaledVector(s,sd*ww*.5);pos[v*3]=o.x;pos[v*3+1]=o.y;pos[v*3+2]=o.z;
        nn.copy(n).addScaledVector(s,sd*.28).addScaledVector(fl,.18*h+vr*.6).normalize();nor[v*3]=nn.x;nor[v*3+1]=nn.y;nor[v*3+2]=nn.z;
        const sh=(.50+.62*h)*(1+vr)*(.55+.45*ca);col[v*4]=Math.min(255,Math.sqrt(Math.max(0,cr*sh*(1+warm)))*255);col[v*4+1]=Math.min(255,Math.sqrt(Math.max(0,cg*sh))*255);col[v*4+2]=Math.min(255,Math.sqrt(Math.max(0,cb*sh*(1-warm)))*255);col[v*4+3]=h*255;
        for(let y=0;y<4;y++){si[v*4+y]=jj[y];sw[v*4+y]=wj[y]}v++}}
    for(let j=0;j<SEG-1;j++){const A=v0+j*2;idx[k++]=A;idx[k++]=A+1;idx[k++]=A+2;idx[k++]=A+1;idx[k++]=A+3;idx[k++]=A+2}
    const A=v0+(SEG-1)*2;idx[k++]=A;idx[k++]=A+1;idx[k++]=A+2}
  const G=new T.BufferGeometry;G.setAttribute('position',new T.BufferAttribute(pos,3));G.setAttribute('normal',new T.BufferAttribute(nor,3));G.setAttribute('furCol',new T.BufferAttribute(col,4,true));G.setAttribute('skinIndex',new T.BufferAttribute(si,4));G.setAttribute('skinWeight',new T.BufferAttribute(sw,4,true));G.setIndex(new T.BufferAttribute(idx,1));G.userData.blades=(SEG-1)*6+3;
  const M=new T.MeshStandardNodeMaterial({roughness:.78,metalness:0,side:T.DoubleSide});const fc=attribute('furCol','vec4');
  M.colorNode=fc.rgb.mul(fc.rgb);M.emissiveNode=rimNode().mul(fc.a.mul(.8).add(.2));
  // keep the body's own normal on both faces of a blade: no black undersides
  M.normalNode=normalLocalView();
  const m=new T.SkinnedMesh(G,M);m.bind(body.skeleton,body.bindMatrix);m.frustumCulled=false;m.receiveShadow=true;m.castShadow=false;m.name='fur';return m}
import {transformNormalToView} from 'three/tsl';
function normalLocalView(){return normalize(varying(transformNormalToView(normalLocal)))}

const eyeMat=(look,o)=>{const m=new T.MeshPhysicalNodeMaterial({roughness:.18,clearcoat:1,clearcoatRoughness:.05});const d=normalize(attribute('position','vec3')),L=normalize(look),c=dot(d,L),ang=float(1).sub(c).mul(2).max(0).sqrt();// ~angle
  const up=vec3(0,1,0),rx=normalize(up.cross(L)),ry=L.cross(rx),x=dot(d,rx),y=dot(d,ry),th=atan(y,x);
  const fib=mx_noise_float(vec3(th.mul(9),ang.mul(5),1)).mul(.35).add(sin(th.mul(34)).mul(.08));
  const ri=o.iris,rp=o.pupil;const inner=color(o.c1),outer=color(o.c2);
  let ir=mix(inner,outer,smoothstep(rp,ri,ang.add(fib.mul(.10)))).mul(fib.add(1));ir=ir.mul(mix(1.5,.65,smoothstep(float(-ri),float(ri),y)));
  ir=mix(ir,color(o.ring),smoothstep(ri*.80,ri*.99,ang));ir=mix(vec3(.006,.004,.004),ir,smoothstep(rp*.92,rp*1.08,ang));
  const scl=mix(vec3(.80,.77,.74),vec3(.42,.24,.20),smoothstep(.85,1.6,ang));
  let col=mix(ir,scl,smoothstep(ri*.97,ri*1.05,ang));
  col=col.mul(mix(.45,1,smoothstep(1.0,.25,d.y)));// lid shadow
  m.colorNode=col;const g1=smoothstep(.17,.13,length(vec3(x.add(.19),y.sub(.24),0))),g2=smoothstep(.075,.05,length(vec3(x.sub(.17),y.add(.20),0)));
  m.emissiveNode=vec3(1,.97,.92).mul(g1.mul(.9).add(g2.mul(.35))).mul(o.glint).mul(smoothstep(0,.4,d.z)).add(col.mul(.04));return m};

export async function loadCharacter(url,o={}){
  const gl=await new GLTFLoader().loadAsync(url),meta=o.meta,root=new T.Group;root.add(gl.scene);
  const B={},parts={};gl.scene.traverse(x=>{if(x.isBone)B[x.name]=x;if(x.isMesh)parts[x.name]=x});
  const body=parts.body;for(const n in parts){const m=parts[n];m.frustumCulled=false;m.castShadow=true;m.receiveShadow=true}
  const sk=new T.MeshStandardNodeMaterial({roughness:.82});const vc=attribute('color','vec4');sk.colorNode=vc.rgb.mul(vc.a.mul(.6).add(.4)).mul(mix(.92,.62,smoothstep(.05,.5,attribute('_fur','vec4').w)));sk.emissiveNode=rimNode().mul(smoothstep(.05,.3,attribute('_fur','vec4').w)).mul(.5);body.material=sk;
  if(parts.nose){parts.nose.material=new T.MeshPhysicalNodeMaterial({roughness:.42,clearcoat:.55,clearcoatRoughness:.35});parts.nose.material.colorNode=attribute('color','vec4').rgb.mul(attribute('color','vec4').a)}
  if(parts.tongue){parts.tongue.material=new T.MeshStandardNodeMaterial({roughness:.7,color:0x7a2f38})}
  if(parts.claws){parts.claws.material=new T.MeshPhysicalNodeMaterial({color:0x2a1d1b,roughness:.35,clearcoat:.4})}
  const fur=buildFur(body,o.fur);body.parent.add(fur);
  // eyes
  const glint=uniform(1),eyes=[];const hp=new T.Vector3;gl.scene.updateMatrixWorld(true);B.head.getWorldPosition(hp);
  const lidMat=new T.MeshStandardNodeMaterial({roughness:.8,side:T.DoubleSide});const lu=attribute('uv','vec2');lidMat.colorNode=color(o.lid||0x7a4422).mul(mx_noise_float(vec3(lu.x.mul(90),lu.y.mul(7),0)).mul(.22).add(1)).mul(mix(1.12,.62,smoothstep(.35,.02,lu.y)));const lashMat=new T.MeshStandardNodeMaterial({color:o.lash||0x1a0c07,roughness:.6});
  for(const s of [1,-1]){const g=new T.Group;g.position.set(meta.eye.c[0]*s,meta.eye.c[1],meta.eye.c[2]).sub(hp);const r=meta.eye.r;const look=uniform(new T.Vector3(0,0,1));
    const ball=new T.Mesh(new T.SphereGeometry(1,48,36),eyeMat(look,{iris:.62,pupil:.30,c1:0xe08a2a,c2:0x7a3a10,ring:0x2a1206,...o.eye,glint}));ball.scale.setScalar(r);g.add(ball);
    const lg=new T.SphereGeometry(r*1.075,40,18,0,Math.PI*2,0,Math.PI/2);const up=new T.Mesh(lg,lidMat),lo=new T.Mesh(lg,lidMat);lo.scale.y=-1;up.castShadow=lo.castShadow=false;const gu=new T.Group,gd=new T.Group;const lash=new T.Mesh(new T.TorusGeometry(r*1.078,r*.050,8,40,Math.PI),lashMat);lash.rotation.x=Math.PI/2;gu.add(up,lash);gd.add(lo);g.add(gu,gd);ball.receiveShadow=true;g.rotation.y=s*(o.eyeYaw??.22);B.head.add(g);eyes.push({g,look,gu,gd,s})}
  const rest={};for(const k in B)rest[k]=B[k].position.clone();
  const ch={gl,root,B,rest,parts,fur,eyes,glint,meta,lid:0,lidLow:0,lidTilt:0,look:new T.Vector3(0,0,1),
    // lid: 0 wide open .. 1 closed
    applyFace(){for(const e of eyes){const c=this.lid;e.gu.rotation.set(-.78+(.78+.32)*c,0,e.s*this.lidTilt);e.gd.rotation.x=.72-(.72-.30)*Math.max(c*1.0,this.lidLow);const l=this.look.clone();l.applyAxisAngle(new T.Vector3(0,1,0),-e.g.rotation.y);e.look.value.copy(l).normalize()}},
    pose(p){for(const k in B){const r=p[k];if(r)B[k].rotation.set(r[0],r[1],r[2],'YXZ');else B[k].rotation.set(0,0,0)}if(p.rootPos)B.root.position.set(...p.rootPos);else B.root.position.copy(rest.root)}};
  ch.applyFace();return ch}
