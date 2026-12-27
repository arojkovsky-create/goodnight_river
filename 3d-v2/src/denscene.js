import * as T from 'three/webgpu';import {loadCharacter,rim} from './character.js';import {loadDen,U,honeyPot} from './den.js';import * as P from './bear.js';import {hint} from './app.js';
export async function denScene(app,base,snd=()=>{}){
  const s=app.scene;s.background=new T.Color(0x04030a);s.fog=new T.FogExp2(0x0b0a22,.028);rim.coolAmt.value=.55;rim.warmAmt.value=.35;
  const [den,b]=await Promise.all([loadDen(base),fetch(base+'bear.json').then(r=>r.json()).then(meta=>loadCharacter(base+'bear.glb',{meta,fur:{count:app.furCount||72000,len:.095,width:.0125}}))]);
  s.add(den.group,b.root);b.root.traverse(m=>{if(m.isMesh)m.material.lightsNode=den.charLights});b.root.scale.setScalar(1.42);b.root.position.set(-.42,.10,-.34);
  const g=P.bearRig(b,P.lie),hp=honeyPot(den);hp.g.scale.setScalar(1.36);const potHome=new T.Vector3(.30,.13,1.42),potT={u:0,g:0};s.add(hp.g);b.B.handR.add(hp.smear);hp.smear.position.set(0,-.045,.185);const h=hint(s);
  let state='rest',idle=0,yaw=-.60,yawG=-.60,sm=0,smG=0,fireG=1,coolG=1,wob=0,mood=0;const at=(x,y,z)=>new T.Vector3(x,y,z).applyMatrix4(b.root.matrixWorld);const V=(x,y,z)=>new T.Vector3(x,y,z);
  const cams={wide:[[0,1.72,6.4],[0,1.14,0],3.0,1.95],face:[[.05,1.9,5.3],[-.46,1.60,.1],1.6,1.55],eat:[[.25,2.0,5.1],[-.46,1.50,.2],1.6,1.48],sleep:[[-.05,1.5,4.9],[-.50,.80,.2],1.9,1.15]};
  const cam=k=>app.look(...cams[k]);const go=(n)=>{state=n;idle=0;h.hide()};
  const lookOn=()=>{g.lookAt=app.cam.position},lookOff=()=>{g.lookAt=null};
  const ear=(S,t=0)=>[[t,{['ear'+S]:[.1,0,S=='L'?-.55:.55]}],[t+.12,{['ear'+S]:[0,0,0]}]];
  const D={
    greet(){go('busy');cam('face');lookOn();snd('bear_hello');yawG=-.30;const L=g.play([[0,{...P.lie,head:[-1.60,.42,.05],lid:.08,browLY:.02,browRY:.02}],...ear('L',.25),...ear('R',.45),[.9,P.crouch],[1.9,{...P.sit,...P.calm}],[3.0,P.wave1],[3.45,P.wave2],[3.8,P.wave1],[4.15,P.wave2],[4.5,P.wave1],[4.85,P.wave2],[5.3,{...P.sit,...P.smile}],[6.6,{...P.sit,...P.calm}],[6.8,()=>{go('hungry');cam('wide');snd('bear_hungry')}]]);return L},
    laugh(){if(state!='hungry'&&state!='full')return;const p=state;state='busy';snd('bear_laugh');const st=[];for(let i=0;i<5;i++)st.push([i*.22,{...P.sit,...P.smile,jaw:[.26],lid:.75,lidLow:.6,chest:[-.06+(i%2)*.10,0,0],head:[-.12+(i%2)*.10,.08*(i%2?1:-1),.05],handL:[.46,.62,.60],handR:[-.46,.62,.60],handLRot:[0,-1,0],handRRot:[0,1,0]}]);st.push([1.4,{...P.sit,...P.smile}],...ear('R',1.5),[2.2,{...P.sit,...P.calm}],[2.3,()=>{state=p}]);g.play(st)},
    eat(){go('busy');potT.g=1;cam('eat');snd('honey_take');lookOff();const st=[[0,{...P.sit,...P.smile,look:[.1,-.2],head:[.12,.14,0]}],[1.0,P.pot]];let t=1.6;for(let i=0;i<3;i++){st.push([t,P.dip],[t+.75,{handR:[-.05,.52,.70]}],[t+1.0,()=>{smG=1;snd('honey_dip')}],[t+1.35,P.lick],[t+2.1,()=>snd('bear_lick')],[t+2.0,{jaw:[.02],head:[.02,-.10,-.10]}],[t+2.3,{jaw:[.20],head:[.08,-.10,-.14]}],[t+2.6,{jaw:[.0],head:[.02,-.10,-.10]}],[t+2.75,()=>{smG=0}],[t+2.9,{jaw:[.18],head:[.07,-.10,-.14]}],[t+3.2,i==1?P.yum:{...P.pot,...P.smile,jaw:[-.08]}],...ear(i%2?'L':'R',t+3.4));t+=4.1}
      st.push([t,()=>{lookOn();snd('bear_yum')}],[t,{...P.pot,...P.smile,head:[-.06,.05,.10],neck:[.02,0,0]}],[t+1.6,()=>{potT.g=0;go('full');cam('wide')}],[t+1.7,{...P.sit,...P.calm}]);g.play(st)},
    sleepy(){go('busy');cam('face');lookOff();smG=0;potT.g=0;snd('bear_yawn');yawG=-.60;g.play([[0,{...P.sit,lid:.55,head:[.08,0,.06]}],[.8,P.yawn],[3.0,{...P.sit,lid:.7,jaw:[-.10],head:[.12,0,.10]}],[3.9,{lid:.4}],[4.2,P.crouch],[4.6,()=>cam('sleep')],[5.6,P.lie],[6.2,{lid:.62}],[7.0,()=>{go('bed')}]])},
    night(){go('asleep');cam('sleep');snd('fire_out');fireG=.30;coolG=.62;app.dim.g=.86;g.play([[0,{lid:.75}],[1.2,{lid:.55}],[2.0,{lid:.85}],[2.6,P.asleep],[3.4,()=>{g.breath.rate=.16;g.breath.amt=2.6;g.noise=.35;snd('bear_snore')}],...ear('L',6)]);setTimeout(()=>app.on.asleep&&app.on.asleep('bear'),app.manual?1e9:9000)},
    wake(){go('busy');fireG=1;coolG=1;app.dim.g=1;g.breath.rate=.22;g.breath.amt=1;g.noise=1;g.play([[0,P.lie],[1,()=>{state='rest';cam('wide')}]])}};
  const head=()=>b.B.head.getWorldPosition(new T.Vector3);
  app.taps.push({name:'bear',r:.62,at:()=>head().lerp(b.B.chest.getWorldPosition(new T.Vector3),.4),do(){({rest:D.greet,hungry:D.laugh,full:D.sleepy,bed:D.night,asleep(){g.play([...ear('R',0),[.3,{head:[-1.10,.25,.24]}],[1.6,{head:P.asleep.head}]]);snd('bear_snore')}})[state]?.()}},
    {name:'pot',r:.34,bias:3,at:()=>hp.g.position.clone().add(V(0,.2,0)),do(){wob=1;if(state=='hungry')D.eat();else if(state=='rest')D.greet();snd('pot')}},
    {name:'fire',r:.5,at:()=>V(1.3,.4,1.15),do(){den.burst();snd('fire');if(state=='bed')D.night()}},
    {name:'shelf',r:.75,at:()=>V(2.3,1.2,-.3),do(){snd('jar');if(state=='hungry')D.eat()}},
    {name:'crystalL',r:.6,at:()=>V(-2.4,1,1.7),do(){den.pulse();snd('crystal')}},{name:'crystalR',r:.55,at:()=>V(2.9,2.3,.75),do(){den.pulse();snd('crystal')}});
  app.minFov=26;app.look(...cams.wide.slice(0,4),true);
  app.upd.push((t,dt)=>{idle+=dt;const k=1-Math.exp(-dt*2.2);yaw+=(yawG-yaw)*k;b.root.rotation.y=yaw;U.fire.value+=(fireG-U.fire.value)*(1-Math.exp(-dt*.8));U.cool.value+=(coolG-U.cool.value)*(1-Math.exp(-dt*.7));rim.coolAmt.value=.55*U.cool.value;rim.warmAmt.value=.35*U.fire.value;g.update(dt);
    potT.u+=(potT.g-potT.u)*(1-Math.exp(-dt*3.2));const u=potT.u,e=u*u*(3-2*u),lap=at(0,.02,.68);hp.g.position.lerpVectors(potHome,lap,e);hp.g.position.y+=Math.sin(Math.PI*Math.min(1,Math.max(0,e)))*.42;wob*=Math.exp(-dt*2.6);hp.g.rotation.z=Math.sin(t*15)*.16*wob+Math.sin(e*Math.PI)*.22;hp.g.rotation.y=.4-e*.9;sm+=(smG-sm)*(1-Math.exp(-dt*(smG?14:3)));hp.smear.visible=sm>.03;hp.smear.scale.setScalar(Math.max(.01,sm));
    den.update(t,dt);
    if(state=='rest'&&idle>1.5)h.show(head().add(V(0,.05,.1)),.55);else if(state=='hungry'&&idle>.8)h.show(hp.g.position.clone().add(V(0,.25,0)),.42);else if(state=='full'&&idle>1.2)h.show(head(),.55);else if(state=='bed'&&idle>.6)h.show(V(1.3,.45,1.15),.66);h.update(t,dt);
    if(app.auto!==false&&idle>(app.autoDelay||14)){if(state=='rest')D.greet();else if(state=='hungry')D.eat();else if(state=='full')D.sleepy();else if(state=='bed')D.night()}
    if(state=='hungry'&&!g.q.length&&Math.random()<dt*.22)g.play([...ear(Math.random()<.5?'L':'R'),[.2,{head:[.05,.32,.04],look:[.2,-.2]}],[1.5,{head:P.sit.head,look:[0,0]}]]);if(state=='rest'&&!g.q.length&&Math.random()<dt*.25)g.play([...ear(Math.random()<.5?'L':'R'),[.1,{lid:.6}],[.9,{lid:.30}]])});
  return {den,b,g,D,hp,get state(){return state}}}
