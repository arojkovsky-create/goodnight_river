// Poses shared by the three children, measured in each child's own arm and leg lengths.
export function poses(ch){const j=ch.meta.joints,V=(a,b)=>a.map((x,i)=>x-b[i]),L=v=>Math.hypot(...v),arm=(L(V(j.el,j.sh))+L(V(j.wr,j.el)))*.99,hip=j.hp[1],P={};
  const h=(s,x,y,z)=>[s*(j.sh[0]+x*arm),j.sh[1]+y*arm,j.sh[2]+z*arm],foot=(s,x=0,y=0,z=0)=>[s*(j.an[0]+x),j.an[1]+y,j.an[2]+z];P.arm=arm;P.h=h;P.foot=foot;P.hip=hip;const hs=ch.meta.hs,hk=ch.meta.hand?ch.meta.hand*.085:hs*.09,mo=(s,x,y,z)=>[s*x,j.H[1]+(ch.meta.mouth??-.072)*hs+y,j.H[2]+.125*hs+z];
  const cl=(s,x)=>[s*x*(.4+.6*arm/.33),j.sh[1]-.10*arm,j.sh[2]+.60*arm];
  const calm={smile:[.25],open:[0],laugh:[0],ooh:[0],squint:[.05],lid:[.02],winkL:[0],winkR:[0],browL:[0,0,-.04],browR:[0,0,.04],browLY:[0],browRY:[0]};
  const happy={smile:[1],open:[.0],laugh:[0],ooh:[0],squint:[.55],lid:[0],browL:[0,0,-.10],browR:[0,0,.10],browLY:[.004],browRY:[.004]};
  const laugh={smile:[.3],laugh:[1],open:[.35],ooh:[0],squint:[1],lid:[.0],browL:[0,0,-.12],browR:[0,0,.12],browLY:[.007],browRY:[.007]};
  const wow={smile:[0],open:[.10],laugh:[0],ooh:[1],squint:[0],lid:[0],browL:[0,0,-.10],browR:[0,0,.10],browLY:[.012],browRY:[.012]};
  Object.assign(P,{calm,happy,laughF:laugh,wowF:wow});
  P.stand={root:[0,-.010,0],rootRot:[0,0,0],hips:[0,0,0],spine:[0,0,0],chest:[.01,0,0],neck:[.02,0,0],head:[-.02,0,0],handL:h(1,.26,-.93,.10),handR:h(-1,.26,-.93,.10),elbowL:[.45,0,-1],elbowR:[-.45,0,-1],footL:foot(1),footR:foot(-1),footLRot:[0,.16,0],footRRot:[0,-.16,0],kneeL:[.15,0,1],kneeR:[-.15,0,1],gripL:[.22,.30,.2],gripR:[.22,.30,.2],wristL:[.08,0,0],wristR:[.08,0,0],handRRot:[.12,0,0],handRFollow:[1],look:[0,0],...calm};
  P.torch={handR:h(-1,.30,-.76,.42),elbowR:[-.55,-.3,-1],gripR:[.80,.86,.75],wristR:[.0,0,0],handRRot:[.10,.10,0],handRFollow:[0]};
  P.wave1={handRFollow:[1],handR:h(-1,.74,.40,.26),elbowR:[-.6,-1,-.25],gripR:[-.05,-.02,-.1],wristR:[-.1,-.35,0],chest:[-.01,0,.05],head:[-.05,-.04,-.13],...happy};
  P.wave2={handR:h(-1,.48,.52,.30),wristR:[-.1,.38,0],head:[-.04,-.02,-.05],chest:[-.01,0,.02]};
  P.wave1L={handL:h(1,.74,.40,.26),elbowL:[.6,-1,-.25],gripL:[-.05,-.02,-.1],wristL:[-.1,-.35,0],chest:[-.01,0,-.05],head:[-.05,.04,.13],...happy};
  P.wave2L={handL:h(1,.48,.52,.30),wristL:[-.1,.38,0],head:[-.04,.02,.05],chest:[-.01,0,-.02]};
  P.cheer={root:[0,0,0],handRFollow:[1],handL:h(1,.42,.82,.16),handR:h(-1,.42,.82,.16),elbowL:[1,-.4,-.4],elbowR:[-1,-.4,-.4],gripL:[0,0,-.1],gripR:[0,0,-.1],wristL:[-.15,0,0],wristR:[-.15,0,0],chest:[-.10,0,0],spine:[-.05,0,0],head:[-.14,0,0],...laugh};
  P.crouch={root:[0,-hip*.20,0],hips:[.18,0,0],spine:[.08,0,0],head:[-.18,0,0],handL:h(1,.40,-.72,-.12),handR:h(-1,.40,-.72,-.12)};
  P.point={handL:h(1,.78,.02,.55),elbowL:[.4,-1,-.3],gripL:[-.02,.92,.6],wristL:[0,0,0],chest:[0,.12,-.03]};
  P.clap1={handRFollow:[1],handL:cl(1,.130),handR:cl(-1,.130),elbowL:[.55,-1,-.2],elbowR:[-.55,-1,-.2],gripL:[0,.02,0],gripR:[0,.02,0],wristL:[0,0,.2],wristR:[0,0,.2],...happy};
  P.clap2={handL:cl(1,.070),handR:cl(-1,.070)};
  P.shh={handRFollow:[1],handR:mo(-1,.022,-hk*1.25,.030),elbowR:[-.7,-1,.15],gripR:[-.03,.95,.7],wristR:[0,0,0],ooh:[.75],smile:[.2],laugh:[0],open:[0],lid:[.12],squint:[.1],head:[.06,0,-.08],browLY:[.006],browRY:[.006]};
  P.shhL={handL:mo(1,.022,-hk*1.25,.030),elbowL:[.7,-1,.15],gripL:[-.03,.95,.7],wristL:[0,0,0],ooh:[.75],smile:[.2],laugh:[0],open:[0],lid:[.12],squint:[.1],head:[.06,0,.08],browLY:[.006],browRY:[.006]};
  P.yawn={handRFollow:[1],handR:mo(-1,.050,-hk*.95,.050),elbowR:[-.8,-1,.1],gripR:[.15,.2,0],wristR:[0,0,0],handL:h(1,.62,.70,-.05),elbowL:[1,-.3,-.5],gripL:[.75,.8,.6],open:[1],ooh:[.45],laugh:[0],smile:[-.1],lid:[1],squint:[.3],browL:[0,0,-.10],browR:[0,0,.10],browLY:[.012],browRY:[.012],head:[-.24,0,.06],chest:[-.10,0,0],spine:[-.04,0,0]};
  P.sleepy={...calm,lid:[.62],head:[.16,0,.10],browL:[0,0,-.16],browR:[0,0,.16],neck:[.06,0,0],browLY:[-.002],browRY:[-.002],smile:[.35]};
  P.belly={handRFollow:[1],handL:h(1,-.18,-.62,.45),handR:h(-1,-.18,-.62,.45),elbowL:[1,-.2,-.3],elbowR:[-1,-.2,-.3],gripL:[.1,.15,.1],gripR:[.1,.15,.1],...laugh};
  P.wonder={handRFollow:[1],handL:h(1,.0,-.22,.62),handR:h(-1,.0,-.22,.62),elbowL:[1,-.6,-.2],elbowR:[-1,-.6,-.2],gripL:[.35,.4,.2],gripR:[.35,.4,.2],...wow};
  // one step of a walk; u 0..1, v speed 0..1
  P.knock1={handRFollow:[1],handL:h(1,.16,.34,.62),elbowL:[1,-.8,-.2],gripL:[.9,.95,.7],wristL:[.25,0,0],head:[-.04,.04,.03],chest:[.04,0,0],...happy};P.knock2={handL:h(1,.14,.30,.76),wristL:[-.20,0,0],chest:[.06,0,0]};
  P.walk=(u,o={})=>{const st=hip*(o.stride??.62),lift=hip*(o.lift??.16),s=Math.sin(u*6.2832),c=Math.cos(u*6.2832),f=q=>{const x=((q%1)+1)%1;return x<.58?{z:st*(.5-x/.58),y:0,r:x>.44?(x-.44)/.14*.45:0}:(()=>{const k=(x-.58)/.42,e=k*k*(3-2*k);return{z:st*(-.5+e),y:Math.sin(k*Math.PI)*lift,r:.45*(1-k*1.5)}})()},a=f(u),b=f(u+.5),sw=o.swing??.34;
    return{root:[s*.012*(o.sway??1),-.018-.012*Math.cos(u*12.566),0],hips:[.03,.10*c,.03*s*(o.sway??1)],spine:[.02,-.08*c,-.02*s],chest:[.02,-.10*c,-.015*s],head:[-.05,.06*c,.02*s*(o.sway??1)],footL:foot(1,-.01,a.y+a.r*.03,a.z),footR:foot(-1,-.01,b.y+b.r*.03,b.z),footLRot:[a.r,.08,0],footRRot:[b.r,-.08,0],handL:h(1,.24,-.90,-.05-sw*c),...(o.torch?P.torch:{handR:h(-1,.24,-.90,-.05+sw*c)})}};
  return P}
