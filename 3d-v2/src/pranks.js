// Pranks any guest can do in any home, whatever its body: the whole animal hops, spins, swells up, shrinks, sings with borrowed voices.
// const p=makePranks(app,g,{h,grp,snd,world}); p.next(auto) starts one and returns its length in seconds; p.update(dt) after g.update.
import * as T from 'three/webgpu';import {makeFx,wink,ease} from './fx.js';
const TAU=Math.PI*2,sat=u=>Math.max(0,Math.min(1,u)),V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z),R=(a,b)=>a+(b-a)*Math.random();
const ALL=['cow','dog','cat','pig','duck','frog','bear','stork'];
export function makePranks(app,g,{h,grp,snd,world,k,body}){
  const ch=g.ch,A=body,fx=makeFx(app,{snd,scale:Math.min(1.2,.7*k*h),warm:['spark','paper','ribbon','star','note','puff','heart','zed','down','bubble','drop']});
  const o={x:0,y:0,z:0,rx:0,ry:0,rz:0,s:1,sq:0,wk:0,sh:0},spring={x:0,v:0},qx=new T.Quaternion,qy=new T.Quaternion,e=new T.Euler,pv=V();let clips=[],now=0;
  const tw=(t0,d,f,end)=>clips.push({t0:now+t0,d,f,end}),at=(t,f)=>clips.push({t0:now+t,d:0,f(){},end:f}),boing=v=>{spring.v+=v};
  // points in the room: the middle of the animal, over its head, at its feet
  const up=A.swims?.55:1,big=A.swims?.5:1;const mid=()=>world(V(o.x,o.y+h*.5,o.z)),top=(q=.14)=>ch.B.head.getWorldPosition(V()).add(V(0,h*k*q,.1)),feet=()=>world(V(o.x,.04*h,o.z+.25*h));
  const happy=()=>g.play(A.greet),laugh=()=>g.play(A.laugh),calm=t=>at(t,()=>g.play([[0,A.rest]]));
  const hop=(t0,d,H,x1=0,snds=true)=>{let x0;tw(t0-.12,.12,u=>{o.sq=.16*u});tw(t0,d,u=>{x0??=o.x;o.sq=.16*(1-sat(u*6));o.y=H*h*ease.arc(u);o.x=x0+(x1-x0)*u},()=>{o.y=0;boing(-3);if(snds)snd('land')});if(snds)at(t0,()=>snd('hop'))};
  const P={
    // two turns in one jump
    flip(){happy();tw(0,.25,u=>{o.sq=.2*u});at(.25,()=>snd('jump'));tw(.25,1.15,u=>{o.sq=.2*(1-sat(u*6));o.y=.62*h*ease.arc(u);o.rx=-TAU*2*ease.io(u)},()=>{o.y=o.rx=0;boing(-4.4);snd('land');fx.puff(feet(),{n:10,s:.13});fx.confetti(top(),{n:80,up:4.4,wide:1.9})});tw(1.9,.8,u=>{o.wk=Math.sin(u*Math.PI)});return 3},
    // a spinning top, then a very dizzy animal
    top(){g.play([[0,A.rest]]);snd('spin');tw(0,2.1,u=>{o.ry=TAU*6*u*u*(3-2*u);o.y=.05*h*Math.abs(Math.sin(u*18))},()=>{o.ry=0;o.y=0;snd('dizzy');fx.dizzy(()=>top(.10),{dur:2.6,r:.26*k*h,s:.05*k*h})});tw(2.1,2.6,u=>{const a=(1-u)*.24;o.rz=a*Math.sin(u*17);o.rx=a*.5*Math.cos(u*13);o.x=.10*h*(1-u)*Math.sin(u*8.5)},()=>{o.rz=o.rx=o.x=0});at(4.4,laugh);return 6.2},
    // puffs itself up like a balloon, takes off, and flies round the room when the air comes out
    balloon(){g.play([[0,A.rest]]);for(let i=0;i<3;i++){const s0=1+i*.13;at(i*.55,()=>{snd('blow');boing(2.4)});tw(i*.55,.3,u=>{o.s=s0+.13*ease.out(u)})}
      tw(1.6,1.5,u=>{o.y=.34*h*ease.io(u);o.rz=.10*Math.sin(u*7);o.ry=.5*Math.sin(u*4)});at(3.1,()=>{snd('zoom');fx.trail(()=>mid().add(V(0,-.35*h*k,0)),{dur:1.5,rate:26,kind:'puff',c:'#ffffff',s:.11,life:.6})});
      tw(3.1,1.6,u=>{const f=Math.sin(u*Math.PI);o.s=1.39-.51*Math.min(1,u*1.2);o.x=.42*h*f*Math.sin(u*17);o.y=.34*h*(1-u)+.30*h*f*Math.abs(Math.cos(u*12));o.z=.16*h*f*Math.sin(u*11);o.rz=1.1*f*Math.sin(u*15);o.ry=.5*Math.sin(4)*(1-u)+TAU*2*u},()=>{o.x=o.y=o.z=o.rz=o.ry=0;boing(-5);snd('boing');fx.puff(feet(),{n:14,s:.15})});tw(5,.5,u=>{o.s=.88+.12*ease.out(u)},()=>{snd('pop');boing(3);fx.stars(mid(),{n:12})});at(5.2,laugh);return 7},
    // pop: tiny. Three proud little hops, then big again
    tiny(){happy();at(.1,()=>{snd('whoosh');fx.puff(mid(),{n:14,s:.2})});tw(.1,.3,u=>{o.s=1-.66*ease.io(u)});hop(.7,.32,.16,-.22);hop(1.15,.32,.16,.22);hop(1.6,.36,.22,0);at(2.5,()=>{snd('tada');fx.stars(mid(),{n:20,v:2.6});fx.puff(mid(),{n:10,s:.2})});tw(2.5,.35,u=>{o.s=.34+.66*(1+1.9*(u-1)**3+.9*(u-1)**2)},()=>{o.s=1;boing(4)});at(3,laugh);return 4.6},
    // one animal, four voices; it cannot believe it either
    choir(){g.play([[0,A.rest]]);const L=ALL.filter(x=>x!=g.id).sort(()=>Math.random()-.5).slice(0,4);L.forEach((n,i)=>{const t=.15+i*1.15;hop(t,.3,.10,0,false);at(t+.05,()=>{snd('voice_'+n);fx.notes(top(.05),{n:2,gap:.1});boing(2)});tw(t,.5,u=>{o.rz=(i%2?-1:1)*.13*Math.sin(u*Math.PI)})});at(4.9,()=>{snd('hiccup');fx.stars(top(.1),{n:10,v:1.4});boing(3.4)});tw(4.9,.7,u=>{o.sh=1-u},()=>{o.sh=0});at(5.7,laugh);return 7.2},
    // side to side with notes
    dance(){happy();for(let i=0;i<6;i++){const x=(i%2?1:-1)*.17*h;hop(.2+i*.42,.32,.10,i==5?0:x,false);at(.2+i*.42,()=>{snd('hop');fx.notes(top(.05),{n:1})});tw(.2+i*.42,.4,u=>{o.rz=-(i%2?1:-1)*.17*Math.sin(u*Math.PI)})}tw(2.9,.9,u=>{o.ry=TAU*ease.io(u)},()=>{o.ry=0;fx.confetti(top(),{n:60,up:4,wide:1.7});snd('confetti')});tw(4,.8,u=>{o.wk=Math.sin(u*Math.PI)});return 4.8},
    // stands on its head and looks at the child from down there
    head(){tw(0,.25,u=>{o.sq=.18*u});at(.25,()=>snd('jump'));tw(.25,.7,u=>{o.sq=.18*(1-sat(u*6));o.y=.45*h*ease.arc(u);o.rz=Math.PI*ease.io(u)},()=>{o.y=0;boing(-3.4);snd('land')});at(.9,()=>g.play([[0,A.rest]]));tw(1.1,2,u=>{o.rz=Math.PI+.13*Math.sin(u*12);o.x=.05*h*Math.sin(u*6)});at(1.5,()=>fx.hearts(mid().add(V(0,.4*h*k,.2)),{n:5}));tw(1.6,.8,u=>{o.wk=Math.sin(u*Math.PI)});tw(3.1,.6,u=>{o.y=.34*h*ease.arc(u);o.rz=Math.PI*(1+ease.io(u));o.x=0},()=>{o.y=o.rz=0;boing(-4);snd('land');fx.puff(feet(),{n:10,s:.13})});at(3.8,laugh);return 5.4}};
  let L=[];const next=()=>{if(!L.length){const last=api.last;L=Object.keys(P).sort(()=>Math.random()-.5);if(L[0]==last)L.push(L.shift())}return api.do(L.shift())};
  const api={fx,boing,stop(){clips=[];spring.x=spring.v=0;Object.assign(o,{x:0,y:0,z:0,rx:0,ry:0,rz:0,s:1,sq:0,wk:0,sh:0});L=[];fx.clear()},names:Object.keys(P),do(n){api.last=n;clips=[];return P[n]()},next,
    update(dt){dt=Math.min(dt,.05);now+=dt;for(const c of clips.slice()){if(now<c.t0)continue;const u=c.d?Math.min(1,(now-c.t0)/c.d):1;c.f(u);if(u>=1){clips.splice(clips.indexOf(c),1);c.end?.()}}
      for(let i=0,n=Math.max(1,Math.ceil(dt/.01)),q=dt/n;i<n;i++){spring.v+=(-190*spring.x-11*spring.v)*q;spring.x+=spring.v*q}
      const S=o.s>1?1+(o.s-1)*big:o.s,sq=Math.max(-.3,Math.min(.3,spring.x-o.sq)),sy=S*(1+sq),sx=S*(1-sq*.5),c=h*.5;qy.setFromEuler(e.set(0,o.ry+.12*o.sh*Math.sin(now*44),0));qx.setFromEuler(e.set(o.rx,0,o.rz));grp.quaternion.copy(qy).multiply(qx);grp.scale.set(sx,sy,sx);
      // turn about the middle of the body, squash about the feet
      pv.set(0,c*sy,0).applyQuaternion(grp.quaternion);grp.position.set(o.x-pv.x,o.y*up+c*sy-pv.y,o.z-pv.z);
      if(o.wk>0)wink(ch,o.wk);fx.update(dt)},o};
  return api}
