// What answers to the mischief of the hedgehog and the beaver: shared party effects plus toys that belong to each home.
import * as T from 'three/webgpu';import {vec3,attribute,uniform,positionLocal,mix,smoothstep,float,normalView,saturate,pow} from 'three/tsl';import {S} from './sky.js';import {makeFx,PARTY} from './fx.js';import {crumbs,piece} from './homekit.js';import {groundOf} from './fun.js';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);const R=(a,b)=>a+(b-a)*Math.random();
// deals the jokes in turn, the best first, never the same one twice in a row
export const deck=L=>{let i=0,o=L.slice();return()=>{if(i>=o.length){const last=o.at(-1);o=L.slice().sort(()=>Math.random()-.5);if(o[0]==last)o.push(o.shift());i=0}return o[i++]}};
export function party(app,home,snd,{flash=1}={}){
  let mute=0;const fx=makeFx(app,{snd:n=>{mute||snd(n)}}),hemi=home.hemi,base=hemi.color.clone(),lamp=home.lampL,l0=lamp.color.clone(),want=l0.clone(),tmp=new T.Color;let disco=0,glow=0;
  // every shape is drawn once, too small to see, so that its shader is ready before the first joke
  for(const k of['paper','ribbon','spark','heart','star','note','zed','bubble','drop','puff'])fx.add(k,{p:[0,.6,.3],life:.3,s:1e-5});
  const COL=['#ffc286','#ff8fb0','#8fe3ff','#c3a0ff','#a8ffb0'].map(c=>new T.Color(c));let ci=0,hold=0;
  return Object.assign(fx,{disco(s){disco=s},
    // the lantern changes its colour for a while
    tint(){ci=(ci%(COL.length-1))+1;hold=3.5;glow=1;fx.twinkle(home.lp,{n:18,r:.3,s:.02,c:'#'+COL[ci].getHexString()})},
    // where the finger meets the floor
    floor(){const rc=new T.Raycaster;rc.setFromCamera(app.ptr,app.cam);const o=rc.ray.origin,d=rc.ray.direction;if(d.y>-.02)return null;return o.clone().addScaledVector(d,(.03-o.y)/d.y)},calm(){disco=0;hold=0;lamp.color.copy(l0)},
    // lets everything in the air run out unseen
    clear(){mute=1;for(let i=0;i<130;i++)fx.update(.1);mute=0},
    under(z){const rc=new T.Raycaster;rc.setFromCamera(app.ptr,app.cam);const d=rc.ray.direction,o=rc.ray.origin;return o.clone().addScaledVector(d,(z-o.z)/d.z)},
    // a tap on nothing in particular: a small surprise under the finger, or a salute if it is the sky
    sky(z,isSky){const p=fx.under(z);if(isSky(p)){fx.show(p,z);return}const q=fx.under(1.4);fx.twinkle(q,{n:14,r:.22,s:.018,dur:.35});fx.stars(q,{n:5,s:.035,v:1})},
    show(p,z){const S=['ball','heart','star','ring','willow'];fx.firework([p.x+R(-.5,.5),-.2,z],p,{shape:S[Math.random()*S.length|0],r:.75,rise:.8})},
    tick(t,dt){fx.update(dt);if(disco>0){disco-=dt;want.copy(COL[1+(Math.floor(t*2.1)%(COL.length-1))])}else if((hold-=dt)>0)want.copy(COL[ci]);else want.copy(l0);lamp.color.lerp(want,1-Math.exp(-dt*7));home.U.hue.value.set(Math.min(2.2,lamp.color.r/l0.r),Math.min(2.2,lamp.color.g/l0.g),Math.min(3.2,lamp.color.b/l0.b));hemi.color.copy(base).add(tmp.copy(fx.flash).multiplyScalar(1.1*flash))}})}
// in bed and asleep a touch only leaves a little light
export const hush=(taps,quiet,fx)=>taps.map(x=>({...x,do(){if(quiet())fx.twinkle(x.name=='air'?fx.under(1.4):x.at(),{n:7,r:.2,s:.013,dur:.5});else x.do()}}));
const lit=(home,c,o={})=>{const m=new T.MeshStandardNodeMaterial({color:c,roughness:.6,...o});m.lightsNode=home.charLights;return m};

// ---- the burrow: acorns that jump, leaves that fly, mushrooms that sing, a cheeky firefly ----
export function burrowToys(app,home,fx,snd,{bonk=()=>{},sneeze=()=>{}}={}){const s=app.scene,m=home.m,ground=groundOf([m.soil],{lo:[-4.6,-1.4],hi:[4.6,3.4],top:.75});
  const vm=(r)=>{const M=new T.MeshPhysicalNodeMaterial({roughness:r,vertexColors:true,side:T.DoubleSide});M.lightsNode=home.charLights;return M};
  const am=vm(.35);am.emissiveNode=attribute('color','vec3').mul(.30);const ag=piece(m.acorn,0,null,c=>c.z>1.45);ag.computeBoundingSphere();const ac=crumbs(s,ag,am,22),lg=piece(m.leaf,6,(r,g)=>r>g*1.7&&r>.12),lf=crumbs(s,lg,vm(.7),64);
  const pile=V(1.5,.42,.6),hop={v:0,y:0};let mc=0;
  const bug=new T.Mesh(new T.SphereGeometry(.028,16,12),new T.MeshBasicNodeMaterial({fog:false}));bug.material.colorNode=vec3(3.2,3.0,.7).mul(pow(saturate(normalView.z),1).add(.4));s.add(bug);const bp=V(-1.5,1.6,1.2);bug.position.copy(bp);let bugAt=null,bugK=3;const swarm=[];for(let i=0;i<7;i++){const b=bug.clone();b.scale.setScalar(0);s.add(b);swarm.push(b)}let sw=0,swG=0,swAt=null,ring=0;
  const B={ground,ac,lf,
    acorns(n=5,k=1){hop.v=1.5*k;for(let i=0;i<n;i++)ac.throw(pile.clone().add(V(R(-.25,.25),R(0,.15),R(-.1,.25))),[R(-1.3,.9)*k,R(1.9,3.1)*k,R(-.1,1.0)*k],{life:R(2.2,3.4),g:6,floor:.19,spin:10})},
    // one acorn flies in an arc onto a head
    acornTo(to,d=.75){hop.v=1;const a=pile.clone().add(V(0,.1,0)),g=6;const x=ac.throw(a,[(to.x-a.x)/d,(to.y-a.y)/d+g*d/2,(to.z-a.z)/d],{life:d+1.6,g,floor:-9,spin:12});fx.after(d,()=>{x.v.set(R(.3,.8),1.5,.9);x.f=.2;bonk()})},
    leaves(p,n=22,k=1){for(let i=0;i<n;i++){const a=R(0,6.28),r=R(.2,1.1)*k;lf.throw(p.clone().add(V(R(-.35,.35),R(0,.1),R(-.15,.2))),[Math.cos(a)*r,R(1.3,3.1)*k,Math.abs(Math.sin(a))*r*.9],{life:R(2.4,3.8),g:3,drag:1.3,flut:2.2,floor:.20,spin:7,size:R(.7,1.1)})}},
    bug(to,k=3){bugAt=to;bugK=k},swarm(at,r=0){swAt=at;swG=at?1:0;ring=r},
    mushroom(p,i){home.pulse();const c=['#7fd4ff','#ffb36a','#d79bff'][i%3];fx.puff(p,{n:9,r:.12,s:.10,c,up:.5});fx.twinkle(p,{n:16,r:.25,c,s:.016});fx.notes(p,{n:2,c:[c]});if(++mc%3==0)sneeze()},
    update(t,dt){hop.v-=9*dt;hop.y=Math.max(0,hop.y+hop.v*dt);if(!hop.y)hop.v=Math.max(0,-hop.v*.3-.02);m.acorn.position.y=hop.y;ac.update(dt);lf.update(dt);
      const w=bugAt?bugAt():V(-1.4+.9*Math.sin(t*.31),1.45+.35*Math.sin(t*.53),1.5+.5*Math.cos(t*.27));bp.lerp(w,1-Math.exp(-dt*bugK));bug.position.copy(bp).add(V(.03*Math.sin(t*9),.03*Math.sin(t*11+1),.02*Math.sin(t*8)));bug.scale.setScalar(.85+.25*Math.sin(t*5));
      sw+=(swG-sw)*(1-Math.exp(-dt*5));if(swAt||sw>.01)swarm.forEach((b,i)=>{const c=swAt?swAt():b.position,a=t*(ring?2.6:1.4)+i/7*6.283,r=ring||.34;if(swAt)b.position.lerp(V(c.x+Math.cos(a)*r,c.y+(ring?.25:.30)*Math.sin(a*1.7+i),c.z+Math.sin(a)*r*.7),1-Math.exp(-dt*9));b.scale.setScalar(sw*(.8+.2*Math.sin(t*9+i)))});if(sw<.01&&!swAt)swarm.forEach(b=>b.scale.setScalar(0))}};
  const sky=p=>p.y>2.1&&Math.abs(p.x)>2.4;
  B.reset=()=>{swG=sw=0;swAt=bugAt=null;bugK=3;mc=0;hop.y=hop.v=0;ac.clear();lf.clear()};
  B.taps=[{name:'acorns',r:.55,at:()=>pile.clone(),do(){snd('acorns');B.acorns(6);B.onAcorns?.()}},{name:'mushroomsL',r:.45,at:()=>V(-1.85,.4,1.8),do(){snd('mushroom');B.mushroom(V(-1.85,.62,1.85),0)}},{name:'mushroomsR',r:.35,at:()=>V(.78,.45,-.38),do(){snd('mushroom');B.mushroom(V(.78,.72,-.3),1)}},{name:'mushroomsF',r:.4,at:()=>V(2.25,.35,1.5),do(){snd('mushroom');B.mushroom(V(2.25,.55,1.55),2)}},
    {name:'leaves',r:.34,at:()=>V(-.55,.22,1.05),do(){snd('leaves_rustle');B.leaves(V(-.55,.26,.95),20)}},{name:'air',r:60,bias:-9,at:()=>V(0,1,-60),do(){fx.sky(-2.6,sky);snd('sparkle')}}];return B}

// ---- the lodge: shavings, a flying book, a lily, a fish that wants to see everything ----
function lilyMesh(home){const g=new T.Group,pad=new T.CylinderGeometry(.27,.25,.018,40,3,false,.16,5.96);const q=pad.attributes.position;for(let i=0;i<q.count;i++){const x=q.getX(i),z=q.getZ(i),r=Math.hypot(x,z);q.setY(i,q.getY(i)+r*r*.55-.10*r+.012*Math.sin(Math.atan2(z,x)*7)*r*4)}pad.computeVertexNormals();const p=new T.Mesh(pad,lit(home,0x4f9a4a,{side:T.DoubleSide,roughness:.4}));g.add(p);
  const pet=new T.SphereGeometry(1,14,10),P=pet.attributes.position;for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i),u=(y+1)/2;P.setXYZ(i,x*.034*Math.sin(Math.PI*Math.min(1,u*.92+.05))**.7,u*.13,z*.010+.05*u*u)}pet.computeVertexNormals();const M=lit(home,0xffa6cf,{roughness:.45});M.emissiveNode=vec3(.32,.10,.18);[[9,1.02,0],[7,.62,.3],[5,.25,.1]].forEach(([n,tilt,o])=>{for(let i=0;i<n;i++){const h=new T.Group;h.rotation.y=i/n*6.283+o;const m=new T.Mesh(pet,M);m.rotation.x=tilt;h.add(m);h.position.y=.02;g.add(h)}});const c=new T.Mesh(new T.SphereGeometry(.026,14,10),lit(home,0xffd24a));c.position.y=.05;g.add(c);return g}
export function bookMesh(home,col=0xc9352c){const g=new T.Group,cv=lit(home,col,{roughness:.5}),pg=lit(home,0xf3e3bd),gold=lit(home,0xe8b84a,{metalness:.5,roughness:.35});const rb=(w,h,d,r)=>{const s=new T.Shape;s.moveTo(-w/2+r,-h/2);s.lineTo(w/2-r,-h/2);s.quadraticCurveTo(w/2,-h/2,w/2,-h/2+r);s.lineTo(w/2,h/2-r);s.quadraticCurveTo(w/2,h/2,w/2-r,h/2);s.lineTo(-w/2+r,h/2);s.quadraticCurveTo(-w/2,h/2,-w/2,h/2-r);s.lineTo(-w/2,-h/2+r);s.quadraticCurveTo(-w/2,-h/2,-w/2+r,-h/2);const q=new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.004,bevelThickness:.004,bevelSegments:3});q.translate(0,0,-d/2);return q};
  for(const s of[1,-1]){const h=new T.Group;h.rotation.z=-s*.62;const a=new T.Mesh(rb(.36,.46,.014,.02),cv);a.rotation.x=-Math.PI/2;a.position.x=s*.18;const p=new T.Mesh(rb(.33,.42,.045,.012),pg);p.rotation.x=-Math.PI/2;p.position.set(s*.17,-.034,0);const d=new T.Mesh(new T.TorusGeometry(.07,.008,8,28),gold);d.rotation.x=-Math.PI/2;d.position.set(s*.18,.013,0);h.add(a,p,d);g.add(h)}const sp=new T.Mesh(new T.CapsuleGeometry(.016,.44,6,12),cv);sp.rotation.x=Math.PI/2;g.add(sp);g.traverse(m=>m.castShadow=!!m.isMesh);return g}
function fishMesh(home){const pr=[[0,-.20],[.018,-.165],[.045,-.08],[.066,.01],[.062,.08],[.038,.145],[.002,.175]].map(a=>new T.Vector2(...a)),b=new T.LatheGeometry(new T.SplineCurve(pr).getPoints(28).map(v=>new T.Vector2(Math.max(0,v.x),v.y)),28);b.rotateX(Math.PI/2);b.scale(.72,1.25,1);const M=new T.MeshPhysicalNodeMaterial({roughness:.25,clearcoat:.8});M.lightsNode=home.charLights;const y=positionLocal.y;const c=mix(vec3(1,.72,.36),vec3(1,.26,.05),smoothstep(-.05,.05,y));M.colorNode=c;M.emissiveNode=c.mul(.22);const g=new T.Group;g.add(new T.Mesh(b,M));
  const fin=(pts,x,y0,z,rx,ry)=>{const s=new T.Shape;s.moveTo(0,0);for(const q of pts)s.quadraticCurveTo(...q);const f=new T.Mesh(new T.ExtrudeGeometry(s,{depth:.004,bevelEnabled:true,bevelSize:.005,bevelThickness:.004,bevelSegments:3}),M);f.position.set(x,y0,z);f.rotation.set(rx,ry,0,'YXZ');g.add(f);return f};g.tail=fin([[-.10,.05,-.13,.11],[-.10,0,-.13,-.11],[-.10,-.05,0,0]],0,0,-.17,0,-Math.PI/2);fin([[.05,.09,.12,.075],[.09,.02,.13,0]],0,.07,.07,0,Math.PI/2);for(const s of[-1,1]){const e=new T.Mesh(new T.SphereGeometry(.020,16,12),lit(home,0xfff8ea,{roughness:.2}));e.position.set(s*.036,.022,.105);const p=new T.Mesh(new T.SphereGeometry(.013,14,10),lit(home,0x120a08,{roughness:.08}));p.position.set(s*.047,.024,.113);g.add(e,p);fin([[.05,-.01,.08,-.055],[.03,-.05,0,0]],s*.045,-.02,.05,0,s>0?-.5:Math.PI+.5)}return g}
export function lodgeToys(app,home,fx,snd,{shaving,bonk=()=>{}}={}){const s=app.scene,m=home.m,wy=-.16,ground=groundOf([m.soil],{lo:[-3.4,-1.2],hi:[3.4,3.6],top:.5});const sm=lit(home,0xf0cf94,{side:T.DoubleSide,roughness:.7});const cr=crumbs(s,shaving,sm,90);
  const lily=lilyMesh(home),book=bookMesh(home),fish=fishMesh(home);lily.visible=book.visible=fish.visible=true;for(const g of[lily,book,fish]){g.scale.setScalar(1e-4);s.add(g)}
  const jump=[],bk={m:0,p:V(),v:V(),r:0,s:0},hopS={y:0,v:0};let lm=0,ls=0;const shelf=V(1.86,1.0,.62);
  const B={ground,cr,lily,book,hold:null,
    shavings(p,n=22,k=1){hopS.v=1.1*k;for(let i=0;i<n;i++){const a=R(0,6.28),r=R(.3,1.2)*k;cr.throw(p.clone().add(V(R(-.4,.4),R(0,.12),R(-.1,.2))),[Math.cos(a)*r,R(1.4,3.2)*k,Math.abs(Math.sin(a))*r],{life:R(2.2,3.4),g:3.6,drag:.9,flut:1.2,floor:.16,spin:9,size:R(.8,1.5)})}},
    ripple(x,z,k=1){home.water.ripple(x,z,k)},
    splash(p,k=1){p=p.clone();p.y=wy;fx.splash(p,{k,n:90*Math.min(1.4,k)|0});for(let i=0;i<3;i++)fx.after(i*.28,()=>home.water.ripple(p.x,p.z,1.6*k-.3*i))},
    // a curious goldfish leaps in an arc and looks at you
    fish(x,z){if(jump.length)return;const d=x>0?-1:1;jump.push({t:0,x0:x-d*.45,x1:x+d*.75,z,d});B.splash(V(x-d*.45,wy,z),.42);snd('fish_jump')},
    bookUp(to){bk.m=1;bk.p.copy(shelf);const d=.75,g=7,w=to();bk.v.set((w.x-shelf.x)/d,(w.y-shelf.y)/d+g*d/2,(w.z-shelf.z)/d);bk.t=0;bk.d=d;bk.to=to;bk.g=g;snd('book')},
    bookOff(){if(bk.m){bk.m=3;bk.t=0;bk.p.copy(book.position);bk.v.set(1.1,2.6,-.35)}},
    lilyOn(at){B.hold=at;lm=at?1:0;if(!at&&ls>.5){fx.stars(lily.position,{n:8,c:['#ffb3d8','#ffd8ec','#fff'],s:.04});}},
    update(t,dt){cr.update(dt);hopS.v-=9*dt;hopS.y=Math.max(0,hopS.y+hopS.v*dt);if(!hopS.y)hopS.v=0;if(m.shave)m.shave.position.y=hopS.y*.6;
      ls+=(lm-ls)*(1-Math.exp(-dt*8));lily.scale.setScalar(Math.max(1e-4,ls));if(B.hold){const[p,q]=B.hold();lily.position.copy(p);lily.quaternion.copy(q)}
      if(bk.m){bk.t+=dt;bk.s=Math.min(1,bk.s+dt*5);if(bk.m==1){bk.v.y-=bk.g*dt;bk.p.addScaledVector(bk.v,dt);book.position.copy(bk.p);book.rotation.set(0,bk.t*4,Math.sin(bk.t*20)*.35);if(bk.t>=bk.d)bk.m=2}else if(bk.m==2&&B.bookAt){const[p,q]=B.bookAt();book.position.copy(p);book.quaternion.copy(q)}else if(bk.m==3){bk.v.y-=5.5*dt;bk.p.addScaledVector(bk.v,dt);book.position.copy(bk.p);book.rotation.set(bk.t*3,bk.t*5,0);if(bk.t>.85){bk.s-=dt*11;if(bk.s<=0){bk.m=0;bk.s=0;fx.stars(shelf,{n:9,s:.04})}}}book.scale.setScalar(Math.max(1e-4,bk.s))}
      for(let i=jump.length;i--;){const j=jump[i];j.t+=dt;const u=j.t/.85;if(u>=1){B.splash(V(j.x1,wy,j.z),.42);jump.splice(i,1);fish.scale.setScalar(1e-4);continue}const x=j.x0+(j.x1-j.x0)*u,y=wy+4*1.05*u*(1-u)-.1,vy=4*1.05*(1-2*u),vx=j.x1-j.x0;fish.scale.setScalar(1.5);fish.position.set(x,y,j.z);fish.rotation.set(-Math.atan2(vy,Math.abs(vx))*.85,j.d*(Math.PI/2-.55),Math.sin(j.t*8)*.12,'YXZ');fish.tail.rotation.y=-Math.PI/2+.5*Math.sin(j.t*30);if(Math.random()<dt*30)fx.add('drop',{p:fish.position,v:V(R(-.2,.2),R(-.2,.3),0),life:.8,s:.012,g:5,tail:.02})}}};
  const sky=p=>p.y>1.2;let bt=0;
  B.reset=()=>{bk.m=0;bk.s=0;lm=ls=0;B.hold=null;jump.length=0;fish.scale.setScalar(1e-4);book.scale.setScalar(1e-4);hopS.y=hopS.v=0;cr.clear()};
  B.taps=[{name:'window',r:.42,at:()=>home.window.clone(),do(){home.flare();snd('window');fx.bubbles(home.window.clone().add(V(.05,0,.25)),{n:9,s:.075,wide:.18,rise:.4})}},{name:'books',r:.42,at:()=>V(1.86,.85,.4),do(){snd('book');fx.puff(shelf,{n:6,r:.1,s:.09});fx.notes(shelf,{n:2});B.onBook?.()}},
    {name:'shavings',r:.40,at:()=>V(1.05,.2,1.25),do(){snd('shavings_rustle');B.shavings(V(.95,.24,1.1),24)}},{name:'roof',r:.55,at:()=>V(-.1,2.25,.5),do(){snd('branch');fx.puff([-.1,2.3,.7],{n:8,r:.2,s:.12,c:'#cfe0a8'});fx.show(V(R(-1.2,1.6),2.9,-2.4),-2.4)}},
    ...[[-2.6,2.3],[-.6,3.0],[1.6,3.0],[3.4,2.2],[-4,.4]].map(([x,z])=>({name:'water',r:.75,at:()=>V(x,-.1,z),do(){if(S.winter.value>.5){snd('ice_tap');fx.twinkle([x,wy+.1,z],{n:16,r:.3,c:'#dff2ff',s:.02});fx.puff([x,wy+.05,z],{n:5,r:.15,s:.09,c:'#eef6ff'});return}snd('water');if(++bt%2)B.fish(x,Math.max(z,1.6));else B.splash(V(x,wy,z),.55)}})),{name:'air',r:60,bias:-9,at:()=>V(0,1,-60),do(){fx.sky(-3.2,sky);snd('sparkle')}}];return B}
