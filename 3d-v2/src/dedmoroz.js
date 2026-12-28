// data: ded.glb, ded.json, ded.hair.bin (kit/ded.py)
// Ded Moroz: the children's head, eyes, hands and strand hair with his own body, coat and gestures. makeDed(base,{hair,snd}) -> HeroRig with .act
import * as T from 'three/webgpu';import {attribute,color,float,vec2,vec3,mix,smoothstep,uniform,pow,saturate,dot,normalize,length,sin,cos,abs,min,mod,atan,mx_noise_float,normalWorld,positionWorld,positionGeometry,positionLocal,cameraPosition,fract} from 'three/tsl';
import {loadHero,HeroRig,LIT} from './hero.js';import {poses} from './heropose.js';import {rim} from './character.js';import {S} from './sky.js';
const Vd=()=>normalize(cameraPosition.sub(positionWorld)),edge=e=>pow(float(1).sub(saturate(dot(normalWorld,Vd()))),e),rimN=k=>rim.cool.mul(rim.coolAmt).mul(edge(2.4)).mul(k);
// six-armed silver snowflake drawn in the flat coordinates of each motif; negative inside
export const flake=p=>{const r=length(p),k=float(Math.PI/3),a=abs(mod(atan(p.x,p.y).add(k.mul(.5)),k).sub(k.mul(.5))),x=r.mul(sin(a)),y=r.mul(cos(a));const arm=x.sub(.050).max(y.sub(.92)),br=(c,l)=>{const q=y.sub(c),u=q.mul(.5).add(x.mul(.866)),v=abs(q.mul(.866).sub(x.mul(.5)));return v.sub(.042).max(u.sub(l)).max(u.negate())};return min(min(arm,br(.30,.30)),min(br(.56,.26),r.sub(.13)))};
function velvet(o={}){const M=new T.MeshStandardNodeMaterial({roughness:.72});const c=attribute('color','vec4'),p=positionGeometry,n=mx_noise_float(p.mul(9)).mul(.10).add(mx_noise_float(p.mul(170)).mul(.10)).add(1);let b=c.rgb.mul(n),si=float(0);if(o.flakes){const d=flake(attribute('uv','vec2'));si=smoothstep(.030,-.025,d)}
  const ao=mix(vec3(.30,.10,.14),vec3(1),smoothstep(.2,1,c.a)),tw=pow(mx_noise_float(p.mul(420).add(S.t.mul(.35))).mul(.5).add(.5),5);b=mix(b,vec3(.86,.90,1),si);M.colorNode=b.mul(ao);M.roughnessNode=mix(float(.72),float(.32),si);M.emissiveNode=c.rgb.mul(vec3(1,.42,.46)).mul(edge(2)).mul(.75).mul(LIT.col).mul(si.oneMinus()).add(vec3(.75,.88,1).mul(si).mul(tw.mul(.9).add(.10))).add(c.rgb.mul(.07)).add(rimN(.5));return M}
function wool(k=1){const M=new T.MeshStandardNodeMaterial({roughness:.98});const c=attribute('color','vec4'),n=mx_noise_float(positionGeometry.mul(60)).mul(.10).add(1),b=c.rgb.mul(n).mul(smoothstep(-.15,1,c.a));M.colorNode=b;M.emissiveNode=b.mul(.10*k).add(b.mul(edge(2)).mul(.22)).add(rimN(.5));return M}
function gold(){const M=new T.MeshPhysicalNodeMaterial({roughness:.28,clearcoat:.8});M.colorNode=attribute('color','vec4').rgb;M.emissiveNode=vec3(.35,.20,.04).add(vec3(.9,.65,.25).mul(edge(1.6)).mul(.6));return M}
// ice staff with a snowflake that glows
export function makeStaff(){const G=new T.Group,glow=uniform(.35),ice=new T.MeshPhysicalNodeMaterial({roughness:.12,clearcoat:1});const p=positionLocal,tw=smoothstep(-.2,.6,sin(p.y.mul(26).add(atan(p.z,p.x).mul(2))));ice.colorNode=mix(vec3(.30,.52,.78),vec3(.80,.93,1),tw);ice.emissiveNode=vec3(.16,.40,.72).mul(tw.mul(.6).add(.3)).mul(glow.mul(1.1).add(.25)).add(vec3(.6,.85,1).mul(edge(2)).mul(.8));
  const add=(g,m=ice,y=0)=>{const o=new T.Mesh(g,m);o.position.y=y;o.castShadow=true;o.frustumCulled=false;G.add(o);return o};const pr=[];for(let i=0;i<=60;i++){const y=i/60*1.62;pr.push(new T.Vector2(.0125+.0045*Math.sin(i*.9)*(i%7<2?1:.3)+(i>56?(i-56)*.003:0),y))}add(new T.LatheGeometry(pr,18));
  const sg=new T.MeshPhysicalNodeMaterial({roughness:.1,clearcoat:1});sg.colorNode=vec3(.72,.90,1);sg.emissiveNode=vec3(.30,.66,1.1).mul(glow).add(vec3(.7,.9,1).mul(edge(1.5)).mul(.7));const st=new T.Group;st.position.y=1.76;G.add(st);
  const bar=(l,r,x,y,a,par)=>{const o=new T.Mesh(new T.CylinderGeometry(r*.35,r,l,6).translate(0,l/2,0),sg);o.position.set(x,y,0);o.rotation.z=a;o.castShadow=true;par.add(o)};for(let i=0;i<6;i++){const q=new T.Group;q.rotation.z=i*Math.PI/3;st.add(q);bar(.155,.0125,0,0,0,q);for(const s of[1,-1]){bar(.060,.008,0,.055,s*1.0,q);bar(.042,.007,0,.098,s*1.0,q)}}
  st.add(new T.Mesh(new T.OctahedronGeometry(.036,1).scale(1,1,.6),sg));add(new T.SphereGeometry(.030,20,14),ice,1.62);return {group:G,star:st,glow}}
export async function makeDed(base,o={}){const ch=await loadHero(base,'ded',{hair:o.hair??1}),pt=ch.parts;for(const n in pt){const m=pt[n];if(/top/.test(n))m.material=velvet({flakes:1});else if(/cap_|hands_/.test(n))m.material=velvet();else if(/buckle/.test(n))m.material=gold();else if(/trim|band|cuff|collar|brim|boots|belt/.test(n))m.material=wool(n=='boots'?.6:1.5);m.castShadow=!/lash|teeth|tongue|band|buckle/.test(n)}
  ch.hair.castShadow=false;const P=poses(ch),h=P.h,g=new HeroRig(ch,P.stand);g.P=P;g.breath={rate:.20,amt:1.1};g.wind=.5;
  // an old man's calm: arms rest wide of the coat, small steps under the hem
  const kind={smile:[1.05],squint:[.55],open:[0],laugh:[0],ooh:[0],lid:[.02],browL:[0,0,.02],browR:[0,0,-.02],browLY:[.002],browRY:[.002],winkL:[0],winkR:[0]};
  Object.assign(P.stand,kind,{handL:h(1,.44,-.80,.20),handR:h(-1,.72,-.30,.46),elbowL:[1,.1,-.6],elbowR:[-1,-.3,-.5],handRFollow:[0],handRRot:[.0,.10,0],gripR:[.95,.95,.8],wristR:[0,0,0],gripL:[.35,.4,.3],footLRot:[0,.22,0],footRRot:[0,-.22,0]});g.set(P.stand,true);g.snap();
  const st=makeStaff(),SG=new T.Group;SG.add(st.group);ch.root.add(SG);g.staff=st;let stOn=1,stS=1;const hd=new T.Vector3,ax=ch.meta.axes,palm=new T.Vector3(-(ax.palm[0]-ax.wrist[0]),ax.palm[1]-ax.wrist[1],ax.palm[2]-ax.wrist[2]);let tilt=[0,0],lift=0,tg={tilt:[0,0],lift:0};
  g.staffShow=v=>{stOn=v?1:0};g.staffMove=(l=0,tx=0,tz=0)=>{tg.lift=l;tg.tilt=[tx,tz]};
  const up=g.update.bind(g);let gl=.35;g.shine=v=>{gl=v};
  g.update=dt=>{up(dt);ch.root.updateMatrixWorld(true);const e=1-Math.exp(-dt*6);stS+=(stOn-stS)*e;lift+=(tg.lift-lift)*e;tilt[0]+=(tg.tilt[0]-tilt[0])*e;tilt[1]+=(tg.tilt[1]-tilt[1])*e;SG.visible=stS>.03;SG.scale.setScalar(Math.max(.01,stS));ch.root.worldToLocal(ch.B.handR.localToWorld(hd.copy(palm)));
    // the staff goes through the fist; it stands on the ground unless it is raised
    SG.rotation.set(tilt[0],0,tilt[1],'ZXY');SG.position.copy(hd).sub(new T.Vector3(0,hd.y-lift,0).applyEuler(SG.rotation));st.star.rotation.y=Math.sin(g.t*.8)*.5;st.glow.value+=(gl-st.glow.value)*(1-Math.exp(-dt*4))};
  P.hold={handL:h(1,.10,-.36,.66),handR:h(-1,.10,-.36,.66),elbowL:[1,-.5,-.3],elbowR:[-1,-.5,-.3],gripL:[.25,.3,.1],gripR:[.25,.3,.1],handRFollow:[0],handLRot:[0,-.6,1.2],handRRot:[0,.6,-1.2]};
  P.raise={handR:h(-1,.62,.42,.42),elbowR:[-1,-.6,-.2],chest:[-.05,0,0],head:[-.16,-.10,0],...kind,open:[.35],smile:[1]};
  P.belly2={handL:h(1,-.05,-.55,.62),elbowL:[1,-.1,-.2],gripL:[.2,.25,.2]};
  const back=t=>[t,()=>{g.staffShow(true);g.staffMove();g.shine(.35);g.set(P.stand)}],play=(L,o)=>g.play(L,o);
  const talk=(t0,s)=>{const L=[];for(let t=t0;t<t0+s;t+=.17)L.push([t,{open:[.12+.45*Math.random()],smile:[.75]}]);L.push([t0+s,{open:[0],smile:[.9]}]);return L};
  g.act={talk:(s=2)=>play(talk(0,s),{clear:false}),
    hoho:()=>{const L=[[0,{...P.belly2,...P.laughF,browL:[0,0,.02],browR:[0,0,-.02]}]];for(let i=0;i<9;i++)L.push([.10+i*.2,{chest:[i%2?.07:-.05,0,0],spine:[i%2?.03:-.02,0,0],head:[i%2?.02:-.14,0,i%2?.04:-.04],root:[0,i%2?-.016:0,0]}]);return play([...L,...talk(2.1,3.2).filter(q=>q[0]<5),[2.0,{...kind,chest:[.01,0,0],head:[-.02,0,0]}],back(5.4)])},
    wave:()=>play([[0,{handL:h(1,.66,.46,.24),elbowL:[1,-.8,-.2],gripL:[0,.05,0],...kind,head:[-.03,.05,.08]}],[.45,{handL:h(1,.40,.52,.28)}],[.9,{handL:h(1,.66,.46,.24)}],[1.35,{handL:h(1,.40,.52,.28)}],[1.8,{handL:h(1,.66,.46,.24)}],back(2.5)]),
    // three knocks, then the staff rises and the light goes out of it
    magic:(cb)=>{const L=[];for(let i=0;i<3;i++)L.push([i*.62,()=>{g.staffMove(.13);g.set({handR:h(-1,.72,-.10,.46),head:[-.06,0,0]})}],[i*.62+.30,()=>{g.staffMove(0);g.set({handR:h(-1,.72,-.30,.46),head:[.05,0,0]})}]);return play([...L,...talk(.1,1.7),[2.0,()=>{g.staffMove(.55,.18,.16);g.shine(3.4);g.set(P.raise)}],[2.5,()=>cb&&cb()],back(4.6)])},
    give:(cb)=>play([[0,()=>{g.staffShow(false);g.set({handL:h(1,.30,-.75,-.20),handR:h(-1,.30,-.75,-.20),spine:[.06,.2,0],head:[.05,.2,0]})}],[.75,()=>{cb&&cb();g.set({...P.stand,...P.hold,...kind,smile:[1],head:[.10,0,.05]})}],[2.6,{handL:h(1,.14,-.30,.86),handR:h(-1,.14,-.30,.86),spine:[.12,0,0],head:[-.05,0,-.05]}],[4.0,{...P.stand,...kind,handR:h(-1,.44,-.80,.20)}],back(4.7)]),
    shh:()=>play([[0,{...P.shhL,handLRot:[0,0,0],...kind,ooh:[.6],smile:[.3],head:[.07,0,.09],lid:[.2]}],back(2.8)]),
    yawn:()=>play([[0,{open:[1],ooh:[.4],smile:[-.1],lid:[1],head:[-.22,0,.06],handL:h(1,.10,.42,.50),elbowL:[1,-.6,0]}],[1.9,{open:[0],ooh:[0],lid:[.4],smile:[.5]}],back(2.8)])};
  g.name='ded';g.walk(0,{stride:.36,swing:.12,lift:.10,sway:1.6});
  // walking keeps the staff in the fist and the free arm clear of the coat
  const w0=P.walk;P.walk=(u,q)=>{const p=w0(u,q),c=Math.cos(u*6.2832);p.handL=h(1,.46,-.78,.12-.16*c);delete p.handR;p.footL[0]+=.012;p.footR[0]-=.012;return p};
  return g}
