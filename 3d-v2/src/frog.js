// The frog: wet skin, knitted turtleneck, a vocal sac that really swells. +Z forward, L = +X, metres.
import * as T from 'three/webgpu';
import {uniform,attribute,color,float,vec2,vec3,mix,smoothstep,normalView,positionView,pow,saturate,dot,normalize,length,atan,sin,cos,floor,fract,abs,mx_noise_float,normalWorld,cameraPosition,positionWorld,step,sign,max,min} from 'three/tsl';
import {loadCharacter,buildFur} from './character.js';import {Rig} from './rig.js';import {rimGlow,envGloss,tilt} from './aquafish.js';
export async function loadFrog(base){
  const meta=await fetch(base+'frog.json').then(r=>r.json());
  const ch=await loadCharacter(base+'frog.glb',{meta,fur:{count:1,len:.0001,width:.0001},eyeYaw:.26,lid:0x86b83a,lash:0x24481a,eye:{iris:.80,pupil:.46,c1:0xffc23a,c2:0xc86a10,ring:0x3a2408}});ch.fur.visible=false;ch.fur.removeFromParent();
  const P=attribute('position','vec3'),vc=attribute('color','vec4');
  {const x=attribute('_extra','vec4'),m=smoothstep(.05,.6,x.x),nm=float(1).sub(m),M=new T.MeshPhysicalNodeMaterial({clearcoatRoughness:.20});M.clearcoatNode=nm.mul(.8);M.roughnessNode=mix(float(.40),float(.85),m);
    const b1=mx_noise_float(P.mul(62)),b2=mx_noise_float(P.mul(62).add(9.3)),b3=mx_noise_float(P.mul(150));M.normalNode=normalize(normalView.add(vec3(b1.add(b3.mul(.4)),b2.sub(b3.mul(.4)),0).mul(.085).mul(nm)));
    const c=vc.rgb.mul(vc.a.mul(.65).add(.35));M.colorNode=mix(c.mul(b3.mul(.14).add(1)),vec3(.20,.03,.05).mul(vc.a),m);
    const thin=x.z.mul(.35);const gp=P.sub(vec3(0,1.17,.13));ch.gulp=uniform(0);M.emissiveNode=vec3(1.5,1.5,.22).mul(dot(gp,gp).mul(-34).exp()).mul(ch.gulp).add(rimGlow(2.2).add(envGloss(normalWorld,.35)).mul(nm).add(c.mul(float(.05).add(thin.mul(.35)))));ch.parts.body.material=M;ch.skin=M}
  {const M=new T.MeshPhysicalNodeMaterial({roughness:.4,clearcoat:.6,color:0xc05060});ch.parts.tongue.material=M}
  {// stockinette: every stitch is a pair of slanted loops
    const u=attribute('uv','vec2'),x=attribute('_extra','vec4'),k=x.z,rib=smoothstep(.2,.8,u.y);const ta=atan(P.x,P.z.add(.012)),sa=atan(x.x.sub(4),x.y.sub(4));
    const N1=vec2(ta.mul(66/6.2832),P.y.mul(52)),N2=vec2(sa.mul(26/6.2832),u.x.mul(52)),pick=step(.5,k),st=mix(N1,N2,pick);
    const col=fract(st.x),s=abs(col.sub(.5)),sd=sign(col.sub(.5)),row=fract(st.y.sub(s.mul(1.5))),xx=s.sub(.25).div(.25),yy=row.sub(.5).mul(2);
    const h=pow(saturate(float(1).sub(xx.mul(xx))),.6).mul(pow(saturate(float(1).sub(yy.mul(yy))),.5));
    const rx=fract(st.x.mul(.5)),rh=sin(rx.mul(3.1416));const H=mix(h,rh.mul(h.mul(.3).add(.7)),rib);
    const far=smoothstep(9,3.5,length(positionView));const t=mix(vec2(xx.mul(sd).mul(.75),yy.mul(.55)),vec2(rx.sub(.5).mul(2.2),yy.mul(.15)),rib);
    const M=new T.MeshStandardNodeMaterial({roughness:.92});M.normalNode=tilt(mix(N1,N2,pick),t.mul(far));
    // patches, sewn on with real-looking stitches
    let c=vc.rgb;let over=float(0);const patch=(cx,cy,w,hh,r,c1,c2,kind)=>{const p0=vec2(ta.sub(cx).mul(.215),P.y.sub(cy)),cs=Math.cos(r),sn=Math.sin(r),p=vec2(p0.x.mul(cs).add(p0.y.mul(sn)),p0.y.mul(cs).sub(p0.x.mul(sn)));const d=max(abs(p.x).sub(w),abs(p.y).sub(hh)),f=float(1).sub(k.step(.4).oneMinus()),in_=smoothstep(.002,-.002,d).mul(step(k,.4)).mul(step(P.z,-.02).oneMinus());
      const pl=kind?step(.5,fract(p.x.mul(55))).mul(.35).add(step(.5,fract(p.y.mul(55))).mul(.35)):sin(p.x.mul(420)).mul(sin(p.y.mul(420))).mul(.10);let pc=mix(color(c1),color(c2),pl);
      const along=mix(p.x,p.y,step(abs(p.y).sub(hh),abs(p.x).sub(w))),stc=smoothstep(.0028,.0014,abs(d.add(.0065))).mul(step(.45,fract(along.mul(62))));pc=mix(pc,vec3(.86,.76,.56),stc);
      const edge=smoothstep(.010,0,d).mul(.35).oneMinus();c=mix(c.mul(mix(float(1),edge,step(k,.4))),pc,in_);over=max(over,in_)};
    patch(-.62,.93,.036,.034,.12,0x4a7fb0,0x8fc0e0,1);patch(.18,.865,.040,.036,-.14,0xc4483a,0xf0a070,1);patch(.86,.80,.034,.040,.10,0x5a6ab8,0xa8b4ea,0);
    M.colorNode=c.mul(mix(H.mul(.62).add(.42),float(.95),over)).mul(vc.a.mul(.6).add(.4));M.emissiveNode=rimGlow(1.8).mul(.8).add(c.mul(.04));ch.parts.sweater.material=M;
    const w=buildFur(ch.parts.sweater,{count:15000,len:.030,width:.0016,lift:1.1,seed:3});w.layers.set(1);w.castShadow=false;ch.parts.sweater.parent.add(w);ch.wool=w}
  {const M=new T.MeshPhysicalNodeMaterial({roughness:.42,clearcoat:.7,clearcoatRoughness:.25,side:T.DoubleSide,color:0x8fc040});M.emissiveNode=rimGlow();for(const e of ch.eyes)for(const g of[e.gu,e.gd])g.children[0].material=M}
  ch.applyFace=function(){for(const e of this.eyes){const c=Math.max(this.lid,(this.wink||0)*(e.s>0?1:0),(this.wink||0)*(e.s<0?-1:0));e.gu.rotation.set(-1.0+1.34*c,0,e.s*this.lidTilt);e.gd.rotation.x=1.05-.75*Math.max(c,this.lidLow);const l=this.look.clone();l.applyAxisAngle(new T.Vector3(0,1,0),-e.g.rotation.y);e.look.value.copy(l).normalize()}};
  return ch}
export class FrogRig extends Rig{apply(dt=0){this.ch.wink=this.g('wink')[0];const s=this.g('sac')[0]+.05*Math.max(0,Math.sin(this.t*2.1))*this.noise;const B=this.ch.B;if(B.sac)B.sac.scale.set(1+s*.42,1+s*1.55,1+s*.62);super.apply(dt)}}
export const soft={root:[7,.8],hips:[5,.8],spine:[5,.75],chest:[5.5,.75],neck:[6,.75],head:[6.5,.7],hand:[7,.78],handLRot:[7,.85],handRRot:[7,.85],foot:[9,.85],elbow:[5,1],knee:[5,1],jaw:[14,.75],sac:[13,.5],lid:[10,1],wink:[16,1],look:[14,1],browL:[9,.8],browR:[9,.8],rootRot:[5,.85]};
// ---- poses, sitting on a chair whose seat is .5 high ----
export const sit={root:[0,0,0],rootRot:[0,0,0],hips:[-.03,0,0],spine:[.03,0,0],chest:[.04,0,0],neck:[.02,0,0],head:[-.02,0,0],jaw:[-.05],sac:0,
  handL:[.255,.715,.38],handR:[-.255,.715,.38],handLRot:[.30,-.55,0],handRRot:[.30,.55,0],elbowL:[1,.0,-.5],elbowR:[-1,.0,-.5],
  footL:[.29,.085,.52],footR:[-.29,.085,.52],footLRot:[0,0,0],footRRot:[0,0,0],kneeL:[.25,1,.8],kneeR:[-.25,1,.8],wink:0,lid:.10,lidLow:.10,lidTilt:0,look:[0,0],browL:[0,0,0],browR:[0,0,0],browLY:0,browRY:0};
export const calm={jaw:[-.05],lid:.10,lidLow:.10,sac:0,head:[-.02,0,0],neck:[.02,0,0],chest:[.04,0,0],spine:[.03,0,0]};
export const smile={jaw:[.10],lid:.08,lidLow:.42};
export const wave1={...sit,...smile,handR:[-.56,1.18,.24],handRRot:[-1.5,0,.25],elbowR:[-1,-.7,-.1],head:[-.05,.04,-.13],chest:[.02,0,.05]};
export const wave2={handR:[-.66,1.12,.22],handRRot:[-1.5,0,.75],head:[-.03,.04,-.05]};
export const breatheIn={...sit,chest:[-.08,0,0],head:[-.14,0,0],neck:[-.05,0,0],lid:.35,sac:.25,handL:[.26,.72,.36],handR:[-.26,.72,.36]};
export const croak={...sit,chest:[.05,0,0],head:[-.10,0,0],jaw:[.22],sac:1.15,lid:.72,lidLow:.4};
export const squat={...sit,root:[0,-.20,.30],hips:[.42,0,0],spine:[.10,0,0],chest:[-.05,0,0],neck:[-.18,0,0],head:[-.26,0,0],handL:[.24,.24,.92],handR:[-.24,.24,.92],handLRot:[.1,-.2,0],handRRot:[.1,.2,0],footL:[.33,.085,.60],footR:[-.33,.085,.60],kneeL:[.9,.8,.5],kneeR:[-.9,.8,.5],lid:.05,elbowL:[1,.3,-.3],elbowR:[-1,.3,-.3]};
export const leap={hips:[.55,0,0],spine:[-.05,0,0],chest:[-.10,0,0],neck:[-.2,0,0],head:[-.30,0,0],jaw:[.30],lid:.02,lidLow:.3,elbowL:[1,.2,-.3],elbowR:[-1,.2,-.3],kneeL:[.8,.4,.4],kneeR:[-.8,.4,.4]};
export const yawn={...sit,jaw:[.42],lid:1,lidLow:.4,sac:0,head:[-.36,.05,.06],neck:[-.08,0,0],chest:[-.12,0,0],spine:[-.05,0,0],handR:[-.12,1.22,.50],handRRot:[-1.1,.9,0],elbowR:[-1,-.4,.1],handL:[.68,1.26,.05],handLRot:[-1.5,-.2,-.5],elbowL:[.7,-.5,-.5]};
export const drowsy={...sit,lid:.62,lidLow:.2,head:[.14,.04,.07],neck:[.06,0,0],chest:[.08,0,.02]};
export const asleep={...sit,lid:1,lidLow:.5,jaw:[-.05],head:[.20,.12,.20],neck:[.10,0,.06],chest:[.10,0,.04],spine:[.06,0,.02],handL:[.12,.73,.40],handR:[-.10,.76,.42],handLRot:[.2,-1.0,0],handRRot:[.2,1.0,0]};
export const make=async base=>new FrogRig(await loadFrog(base),sit,soft);

const quake=n=>[...Array(n)].flatMap((_,i)=>[[i*.55,breatheIn],[i*.55+.22,{...croak,lid:.9}]]);
// as a guest in somebody else's home (guest.js)
export const act={walk:squat,fly:leap,down:{...squat,lid:.10,lidLow:.12,head:[-.18,0,0]},height:1.6,seat:.5,seatZ:0,helmet:.40,helmetAt:[0,.19,.05],rest:{...sit,...calm},greet:[[0,wave1],[.4,wave2],[.75,wave1],[1.1,wave2],[1.45,wave1]],laugh:[...quake(3),[1.9,{...sit,...smile}]],sleepy:[[0,drowsy],[.9,yawn],[2.9,drowsy]],night:[[0,{...drowsy,lid:.8}],[1.2,asleep]]};
