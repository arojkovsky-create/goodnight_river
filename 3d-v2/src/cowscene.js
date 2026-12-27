// The cow at home. Same shape as denScene(app,base,snd).
import * as T from 'three/webgpu';import {mx_noise_float,positionLocal,vec3,uniform,normalWorld,dot,normalize,saturate,pow,mix,float,smoothstep} from 'three/tsl';
import {rim} from './character.js';import {loadFarm,furLit,strands} from './farm.js';import * as P from './cow.js';import {hint} from './app.js';import {guestActor} from './guest.js';
export const sounds=['cow_moo','cow_hungry','cow_laugh','hay_take','cow_chew','cow_yum','cow_yawn','cow_lie','cow_breath','cow_tail','lamp_swing','lamp_out','milk_can','moon','roses'];
export async function cowScene(app,base,snd=()=>{},o={}){
  const s=app.scene;s.background=new T.Color(0x050a1c);s.fog=new T.FogExp2(0x16264f,.030);
  app.dim.g=1;app.minFov=24;rim.coolAmt.value=.42;rim.warmAmt.value=.12;const WIDE=[[0,1.72,6.4],[0,1.36,0],3.25,2.06];
  const farm=()=>loadFarm(base,'cowshed',{lamp:[-1.28,1.90,.72],moonDir:[-.62,.50,-.45],moonAt:[-9.15,3.70,-12],moonR:.62,lampI:8.5,flies:[[-5,.3,-.5],[5,1.7,2.8]],counts:app.counts});
  if(o.guest){const home=await farm(),U=home.U,can=milkCan(home);can.position.set(1.52,.03,1.50);s.add(home.group,can);let f=1;const a=await guestActor(app,{base,guest:o.guest,snd,at:[.30,.10,-.05],yaw:-.30,size:1.45,lights:home.charLights,cams:{wide:WIDE,face:[[-.05,1.75,5.2],[.25,1.05,0],1.6,1.25],sleep:[[-.05,1.60,5.2],[.25,.80,0],1.8,1.15]},lamp:{at:home.lampPos,r:.42,off(){f=.13;home.push(.8);snd('lamp_out')}},
      update(t,dt){U.lamp.value+=(f-U.lamp.value)*(1-Math.exp(-dt*.8));U.cool.value+=((f<1?1.25:1)-U.cool.value)*(1-Math.exp(-dt*.7));rim.coolAmt.value=.42*U.cool.value;rim.warmAmt.value=.10*U.lamp.value+.02;home.update(t,dt)}});app.look(...WIDE,true);return a}
  const [home,b]=await Promise.all([farm(),P.load(base,{furCount:app.furCount})]);
  const U=home.U;s.add(home.group,b.root);furLit(b,home.charLights);const X0=.44,Z0=-.36;b.root.position.set(X0,.09,Z0);b.root.scale.setScalar(1.1);
  const g=P.rig(b,P.stand);let chew=0,chewG=0,tw=0;g.layers.push((r,add,t)=>{const a=t*6.6;add.jaw=[(.055+.06*Math.sin(a))*chew,.10*Math.cos(a)*chew,.05*Math.cos(a)*chew];add.head[0]+=.015*Math.sin(a+1)*chew;const w=Math.sin(t*1.1)*.10;add.tail=[0,0,w+tw];add.tail2=[0,0,w*1.3];add.tail3=[0,0,w*1.5]});
  const straw=new T.MeshStandardNodeMaterial({color:0xd49a38,roughness:.7});straw.lightsNode=home.charLights;const wisp=strands(34,.46,5,straw,.065);b.B.jaw.add(wisp);const jw=b.rest.jaw;wisp.position.set(0,-.055,.41);wisp.visible=false;let ws=0,wsG=0;
  const can=milkCan(home);can.position.set(1.52,.03,1.50);s.add(can);let cv=0,ca=0;
  const h=hint(s),V=(x,y,z)=>new T.Vector3(x,y,z);let state='rest',idle=0,yaw=-.82,yawG=-.82,lampG=1,coolG=1,lifeT=2;
  const cams={wide:WIDE,face:[[-.25,1.75,5.2],[-.02,1.45,.1],1.65,1.30],eat:[[-.75,1.72,5.2],[-.32,1.12,.2],1.7,1.25],sleep:[[-.15,1.55,5.3],[.12,.88,.1],1.95,1.25]};
  const cam=k=>app.look(...cams[k]),go=n=>{state=n;idle=0;h.hide()},on=()=>{g.lookAt=app.cam.position},off=()=>{g.lookAt=null};
  const ear=(S,t=0)=>[[t,{['ear'+S]:[.25,0,S=='L'?-.5:.5]}],[t+.13,{['ear'+S]:[0,0,0]}]],swish=(t=0,k=1)=>[[t,()=>{tw=.75*k;g.set({tail:[-.15,0,0]});snd('cow_tail')}],[t+.35,()=>{tw=-.6*k}],[t+.75,()=>{tw=.25*k}],[t+1.1,()=>{tw=0;g.set({tail:[0,0,0]})}]];
  const hungryPose={...P.look,neck:[.10,-.06,0],head:[.06,.10,-.08],look:[-.15,-.25]};
  const D={
    greet(){go('busy');cam('face');on();yawG=-.62;g.play([[0,{...P.look,lid:.05,lidLow:.05,browLY:.015,browRY:.015}],...ear('L',.15),...ear('R',.35),[.9,{...P.look,root:[0,-.02,-.02],neck:[.06,.26,0],jaw:[-.06,0,0]}],[1.35,()=>snd('cow_moo')],[1.35,P.moo],[2.9,{...P.moo,jaw:[.26,0,0],head:[-.22,.36,.05]}],[3.4,{...P.look,...P.smile}],...swish(3.4),[4.0,P.nod],[4.35,{...P.look,...P.smile}],[4.7,P.nod],[5.05,{...P.look,...P.smile}],[6.1,{...P.look,...P.calm}],[6.3,()=>{go('hungry');cam('wide');snd('cow_hungry');yawG=-.82}],[6.5,hungryPose],[7.6,{...P.look,...P.smile}]])},
    laugh(){if(state!='hungry'&&state!='full')return;const p=state;state='busy';on();snd('cow_laugh');const q=[];for(let i=0;i<5;i++)q.push([i*.24,{...P.look,...P.smile,jaw:[i%2?.10:.28,0,0],lid:.7,lidLow:.6,neck:[-.06+(i%2)*.08,.28,0],head:[-.10+(i%2)*.10,.42,i%2?.12:.02]}]);q.push([1.5,{...P.look,...P.smile}],...ear('R',1.6),...swish(1.2),[2.4,{...P.look,...P.calm}],[2.5,()=>{state=p}]);g.play(q)},
    eat(){go('busy');cam('eat');off();yawG=-.86;const q=[];let t=0;for(let i=0;i<3;i++){q.push([t,()=>{chewG=0}],[t,{...P.graze,jaw:[-.02,0,0],look:[0,-.25]}],[t+.9,{jaw:[.24,0,0]}],[t+1.25,()=>{wsG=1;snd('hay_take')}],[t+1.35,{jaw:[.03,0,0]}],[t+1.5,{neck:[.40,.06,0],head:[.06,.06,.08]}],[t+1.75,{neck:[.45,-.05,0],head:[.10,-.10,-.06]}],[t+2.05,{...P.chew,jaw:[.0,0,0]}],[t+2.5,()=>{chewG=1;wsG=.0;on();snd('cow_chew')}],...ear(i%2?'L':'R',t+3.4),...(i==1?swish(t+3.2,-1):[]));t+=5.4}
      q.push([t,()=>{chewG=0;snd('cow_yum')}],[t,{...P.look,...P.smile,lid:.86,lidLow:.6,head:[-.06,.40,.14]}],[t+1.7,{...P.look,...P.calm}],[t+1.8,()=>{go('full');cam('wide')}]);g.play(q)},
    sleepy(){go('busy');cam('face');off();chewG=0;g.play([[0,{...P.drowsy,neck:[.10,.24,0],head:[.08,.34,.06]}],[.8,()=>snd('cow_yawn')],[.8,P.yawn],[2.9,{...P.drowsy,neck:[.14,.24,0],head:[.10,.34,.10]}],...ear('L',3.1),[3.8,()=>{cam('sleep');snd('cow_lie')}],[3.8,P.kneel],[5.0,P.lie],[6.6,()=>{go('bed');on()}]])},
    night(){go('asleep');cam('sleep');off();snd('lamp_out');home.push(.8);lampG=.13;coolG=1.25;app.dim.g=.9;g.play([[.3,{lid:.8}],[1.2,{lid:.6}],[2.0,{lid:.9}],[2.6,P.asleep],[3.6,()=>{g.breath.rate=.15;g.noise=.35;snd('cow_breath')}],...ear('L',6.2)]);if(!app.manual)setTimeout(()=>app.on.asleep&&app.on.asleep('cow'),9000)},
    wake(){go('busy');lampG=1;coolG=1;app.dim.g=1;g.breath.rate=.22;g.noise=1;g.play([[0,P.lie],[1,P.kneel],[2,P.drowsy],[2.8,()=>{state='rest';idle=0;cam('wide')}]])}};
  const head=()=>b.B.head.localToWorld(V(0,.02,.22)),mang=V(-1.02,.78,.42);
  app.taps.push({name:'cow',r:.62,at:()=>head().lerp(b.B.chest.getWorldPosition(V()),.4),do(){({rest:D.greet,hungry:D.laugh,full:D.sleepy,bed:D.night,asleep(){g.play([...ear('R',0),[.3,{head:[-.30,.42,.10]}],[1.6,{head:P.asleep.head}]]);snd('cow_breath')}})[state]?.()}},
    {name:'manger',r:.50,bias:1,at:()=>mang,do(){if(state=='hungry')D.eat();else if(state=='rest')D.greet();else snd('hay_take')}},
    {name:'lamp',r:.42,bias:2,at:()=>home.lampPos,do(){home.push(1.7);snd('lamp_swing');if(state=='bed')D.night()}},
    {name:'can',r:.36,bias:1,at:()=>can.position.clone().add(V(0,.3,0)),do(){cv+=2.2;snd('milk_can')}},
    {name:'moon',r:1.6,at:()=>home.moonPos,do(){home.shine();snd('moon')}},
    {name:'rosesL',r:.42,at:()=>V(-2.1,1.4,1.1),do(){home.gust();snd('roses')}},{name:'rosesR',r:.42,at:()=>V(2.1,1.4,1.1),do(){home.gust();snd('roses')}});
  app.look(...cams.wide,true);on();g.set(P.look);g.snap();
  app.upd.push((t,dt)=>{idle+=dt;yaw+=(yawG-yaw)*(1-Math.exp(-dt*2));b.root.rotation.y=yaw;U.lamp.value+=(lampG-U.lamp.value)*(1-Math.exp(-dt*.8));U.cool.value+=(coolG-U.cool.value)*(1-Math.exp(-dt*.7));rim.coolAmt.value=.42*U.cool.value;rim.warmAmt.value=.10*U.lamp.value+.02;
    chew+=(chewG-chew)*(1-Math.exp(-dt*5));g.update(dt);
    ws+=(wsG-ws)*(1-Math.exp(-dt*(wsG?16:.62)));wisp.visible=ws>.06;wisp.scale.set(ws,.5+.5*ws,.5+.5*ws);
    {const n=Math.max(1,Math.ceil(dt/.01));for(let i=0;i<n;i++){const z=dt/n;cv+=(-150*ca-3.2*cv)*z;ca+=cv*z}can.rotation.z=ca;can.userData.handle.rotation.x=.5+ca*2}
    home.update(t,dt);
    if(state=='rest'&&idle>1.5)h.show(head().add(V(0,.05,0)),.5);else if(state=='hungry'&&idle>1.6)h.show(mang.clone().add(V(0,.05,0)),.55);else if(state=='full'&&idle>1.2)h.show(head(),.5);else if(state=='bed'&&idle>.6)h.show(home.lampPos,.30);h.update(t,dt);
    if(app.auto!==false&&idle>(app.autoDelay||14)){if(state=='rest')D.greet();else if(state=='hungry')D.eat();else if(state=='full')D.sleepy();else if(state=='bed')D.night()}
    lifeT-=dt;if(lifeT<0){lifeT=2.5+Math.random()*3;if(!g.q.length&&state!='busy'){const r=Math.random();if(state=='asleep'||state=='bed'){if(r<.4)g.play(ear(r<.2?'L':'R'))}else if(r<.3)g.play([...ear('L'),...ear('R',.2)]);else if(r<.62)g.play(swish(0,r<.45?1:-1));else if(r<.8)g.play([[0,P.paw],[.55,{handL:P.stand.handL,handLRot:[0,0,0],chest:[0,0,0]}]]);else g.play([[0,{neck:[.05,.12,0],head:[.04,.25,-.10],look:[-.2,-.1]}],[1.6,{neck:P.look.neck,head:P.look.head,look:[0,0]}]])}}});
  return{home,den:home,b,g,D,can,get state(){return state}}}
function milkCan(home){const g=new T.Group,m=new T.MeshPhysicalNodeMaterial({roughness:.34,metalness:.35,clearcoat:.25,side:T.DoubleSide});const n=normalWorld;m.colorNode=vec3(.46,.49,.54).mul(mx_noise_float(positionLocal.mul(vec3(9,30,9))).mul(.10).add(1)).mul(smoothstep(-.05,.10,positionLocal.y).mul(.35).add(.65));
  m.emissiveNode=vec3(.10,.17,.36).mul(smoothstep(.1,.9,n.x.mul(.55).add(n.y.mul(.6)))).mul(.35).add(vec3(1,.55,.2).mul(pow(saturate(n.x.mul(-.93).add(n.z.mul(.3))),7)).mul(home.U.lamp).mul(.38));m.lightsNode=home.charLights;
  const L=(p,k=10)=>new T.LatheGeometry(new T.SplineCurve(p.map(q=>new T.Vector2(...q))).getPoints(p.length*k),64),add=(x,p=g)=>{const o=new T.Mesh(x,m);o.castShadow=o.receiveShadow=true;p.add(o);return o};
  add(L([[.001,.0],[.175,.0],[.195,.012],[.197,.05],[.190,.06],[.192,.20],[.190,.38],[.194,.392],[.186,.405],[.165,.455],[.120,.505],[.108,.53],[.108,.575],[.118,.583],[.150,.612],[.153,.622],[.146,.624],[.108,.592],[.100,.55]]));
  for(const y of[.09,.36])add(new T.TorusGeometry(.193,.0075,8,64).rotateX(Math.PI/2)).position.y=y;
  const H=new T.Group;H.position.y=.50;g.add(H);add(new T.TubeGeometry(new T.CatmullRomCurve3([[-.155,0,0],[-.178,.03,.02],[-.165,.14,.03],[-.09,.215,.03],[.09,.215,.03],[.165,.14,.03],[.178,.03,.02],[.155,0,0]].map(q=>new T.Vector3(...q))),60,.0078,10),H);const gr=add(new T.CylinderGeometry(.020,.020,.13,20).rotateZ(Math.PI/2),H);gr.position.set(0,.219,.03);const wm=new T.MeshStandardNodeMaterial({color:0x9a5c2c,roughness:.7});wm.lightsNode=home.charLights;gr.material=wm;H.rotation.x=.5;g.userData.handle=H;return g}
