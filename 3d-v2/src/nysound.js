// New Year sounds computed on the device, nothing to download: soft fireworks, a music-box line, sleigh bells. Names already in the manifest win.
const midi=n=>440*2**((n-69)/12);
export function nySounds(sound){const my={},R=44100,noise=n=>{const a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=Math.random()*2-1;return a};
  const make={// a rocket far over the forest: a breath of air that climbs
    firework_up(){const n=R*1.0|0,a=noise(n);let l=0,b=0;for(let i=0;i<n;i++){const u=i/n,f=.02+.10*u;l+=(a[i]-l)*f;b+=(l-b)*.02;a[i]=(l-b)*Math.sin(Math.PI*u)**1.5*.38+.05*Math.sin(6.2832*(520*u+520*u*u*.5))*Math.sin(Math.PI*u)**2*(1-u)}return a},
    // a low soft "poof", no crack: it is bedtime
    firework(){const n=R*2.2|0,a=noise(n);let l=0,p=0;for(let i=0;i<n;i++){const t=i/R,e=Math.min(1,t/.012)*Math.exp(-t*3.0);l+=(a[i]-l)*(.05*Math.exp(-t*2)+.008);p+=6.2832*(46+44*Math.exp(-t*16))/R;a[i]=l*e*1.5+Math.sin(p)*Math.min(1,t/.008)*Math.exp(-t*5.5)*.34}return a},
    firework_crackle(){const a=make.firework(),n=a.length;for(let k=0;k<70;k++){const s=(.25+1.6*Math.random()**1.2)*R|0,g=.05*(1-s/n)*(.4+Math.random()),f=2200+Math.random()*3600;for(let i=0;i<500&&s+i<n;i++)a[s+i]+=Math.sin(i/R*6.2832*f)*Math.exp(-i/90)*g}return a},
    // "В лесу родилась ёлочка" (Leonid Bekman, 1905), first verse on a music box
    ny_tree(){const q=.36,N=[[60,1],[69,1],[69,1],[67,1],[69,1],[65,1],[60,1],[60,1],[60,1],[69,1],[69,1],[70,1],[67,1],[72,3],[72,1],[62,1],[62,1],[70,1],[70,1],[69,1],[67,1],[65,1],[60,1],[69,1],[69,1],[67,1],[69,1],[65,3]];const L=N.reduce((s,x)=>s+x[1],0)*q+2.2,a=new Float32Array(L*R|0);let t=.05;const ring=(m,at,g,d)=>{const f=midi(m),s=at*R|0;for(const[k,h,dd]of[[1,1,1],[2.0,.32,1.8],[3.01,.16,2.6],[5.42,.10,5],[8.9,.03,9]]){const w=6.2832*f*k/R;for(let i=0,e=R*2.4|0;i<e&&s+i<a.length;i++)a[s+i]+=Math.sin(w*i)*h*g*Math.min(1,i/50)*Math.exp(-i/R*d*dd)}};
      N.forEach(([m,l],i)=>{ring(m+12,t,.15,2.2);if(l>1||i%4==1)ring(m-(m%12==0?7:4)+(m%12==0?0:0),t,.05,1.9);t+=l*q});return a},
    ny_bells(){const n=R*1.7|0,a=new Float32Array(n);for(let k=0;k<13;k++){const s=(k*.105+.02*Math.random())*R|0,g=k%2?.05:.09;for(const f of[2140,2690,3170,4230,5320])for(let i=0;s+i<n&&i<R*.5;i++)a[s+i]+=Math.sin(6.2832*(f+k*7)*i/R)*Math.exp(-i/R*13)*g*.55}return a},
    ny_gift(){const n=R*1.6|0,a=new Float32Array(n);[72,76,79,84,88].forEach((m,k)=>{const s=k*.085*R|0,f=midi(m);for(let i=0;s+i<n;i++)a[s+i]+=(Math.sin(6.2832*f*i/R)+.3*Math.sin(12.566*f*i/R))*Math.min(1,i/60)*Math.exp(-i/R*4)*.10});return a},
    snow_pack(){const n=R*.42|0,a=noise(n);let l=0,h=0;for(let i=0;i<n;i++){const t=i/n;l+=(a[i]-l)*.24;h+=(l-h)*.05;const g=(.5+.5*Math.sin(t*95+Math.sin(t*40)*3))**2;a[i]=(l-h)*Math.sin(Math.PI*t)**.7*g*.55}return a}};
  const E=sound.m.events;for(const n in make)if(!E[n])E[n]={files:['ny/'+n]};
  const buf=sound.buf.bind(sound);sound.buf=f=>{if(!f.startsWith('ny/'))return buf(f);return my[f]||=new Promise(ok=>setTimeout(()=>{const a=make[f.slice(3)](),b=sound.c.createBuffer(1,a.length,R);b.copyToChannel(a,0);ok(b)}))};
  return{make,warm(){if(sound.c)for(const n in make)if(E[n].files[0]=='ny/'+n)sound.buf('ny/'+n)},undo(){sound.buf=buf}}}
