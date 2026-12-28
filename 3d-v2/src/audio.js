// Recorded sounds only. One voice at a time, soft loops with crossfades, silence for files that do not exist yet.
export class Sound{
  constructor(base){this.base=base;this.hero='eva';this.bufs=new Map;this.last={};this.loops=new Map;this.want={};this.sceneLoops=[];this.mute=false}
  async init(){this.m=await fetch(this.base+'manifest.json').then(r=>r.json()).catch(()=>({events:{},voices:{},files:{},scenes:{}}));return this}
  // must be called from a touch
  unlock(){if(this.c){if(this.c.state!='running')this.c.resume();return}const c=this.c=new (self.AudioContext||self.webkitAudioContext)();c.resume();this.master=c.createGain();this.master.connect(c.destination);const bus=n=>{const g=this[n]=c.createGain();g.connect(this.master)};['fx','amb','vox','mus'].forEach(bus);this.lp=c.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=900;this.lp.connect(this.amb);this.ambience(this.want);const q=this.tune;this.tune=null;if(q)this.music(q)}
  ok(f){const q=this.m.files[f];return !q||q.status!='pending'}
  // in the published page short sounds travel together: manifest.packs = {file:[pack, start, length]}
  raw(f){const get=u=>fetch(this.base+u).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}),k=this.m.packs?.[f];if(!k)return get(f);const P=this.packs||={};return(P[k[0]]||=get(k[0]).catch(e=>{delete P[k[0]];throw e})).then(a=>a.slice(k[1],k[1]+k[2]))}
  buf(f){if(!this.bufs.has(f)){this.bufs.set(f,this.raw(f).then(a=>this.c.decodeAudioData(a)).catch(()=>null));if(this.bufs.size>70)this.bufs.delete(this.bufs.keys().next().value)}return this.bufs.get(f)}
  pick(L,k){let i=Math.random()*L.length|0;if(L.length>1&&i==this.last[k])i=(i+1)%L.length;this.last[k]=i;return L[i]}
  async shot(f,{bus='fx',gain=1,rate=1}={}){const talk=f?.startsWith('speech/');if(!this.c||!f||!this.ok(f))return 0;const t0=performance.now(),b=await this.buf(f);if(!b||(!talk&&performance.now()-t0>1200))return 0; // a sound that is still on its way says nothing rather than speaks late
   
    // people finish their sentence: an animal does not interrupt the narrator
    if(talk){bus='vox';this.till=this.c.currentTime+b.duration}else if(bus=='vox'&&this.c.currentTime<(this.till||0))return 0;const s=this.c.createBufferSource(),g=this.c.createGain();s.buffer=b;s.playbackRate.value=rate;g.gain.value=gain;s.connect(g).connect(this[bus]);if(bus=='vox'){this.hush();this.cur={s,g}}s.start();return b.duration/rate}
  hush(){const q=this.cur;if(q){const t=this.c.currentTime;q.g.gain.setTargetAtTime(0,t,.05);q.s.stop(t+.3);this.cur=null}}
  voice(id,sleepy){const v=this.m.voices[this.hero]?.[id];if(!v)return;const f=sleepy?v.sleepy:this.pick(v.awake,'v'+id);return this.shot(f,{bus:'vox',rate:v.awake.length<2?.96+Math.random()*.08:1})}
  // names used by the scenes; <animal>_hello/_laugh/_yawn/_snore fall back to that animal's voice for the chosen child
  snd(n){if(!this.c||!this.m)return;const real=/^voice_(\w+)$/.exec(n);if(real){const v=this.m.voices.eva?.[real[1]];return v&&this.shot(this.pick(v.awake,n),{bus:'vox'})}const e=this.m.events[n],al={cow_moo:'cow',pig_oink:'pig',duck_quack:'duck'}[n],x=al?[n,al,'hello']:/^([a-z]+)_(hello|laugh|hungry|yum|yawn|sleepy|snore)$/.exec(n),who=e?.voiceOf||(x&&x[1]),v=who&&this.m.voices[this.hero]?.[who],own=v&&v.sound==who,calm=/yawn|sleep|snore|soft/.test(n);
    if(e&&!(v&&!own&&(e.voiceOf||(x&&/hello|laugh|hungry|yum/.test(x[2]))))){if(e.loop)return this.sceneLoop(e.files[0],e.gain??1);const f=this.pick(e.files,n);return this.greet(x,this.shot(f,{bus:x||e.voiceOf||e.bus=='vox'?'vox':'fx'}))}
    if(v)return this.greet(x,this.voice(who,calm))}
  // the first hello in a home: the animal's own voice, then its few words
  async greet(x,p){const d=await p;if(!x||x[2]!='hello'||this.said==x[1])return d;const n='hello_'+x[1],g=this.gen,left=(this.till||0)-this.c.currentTime;if(!d&&left>0){setTimeout(()=>{if(g===this.gen&&this.said!=x[1])this.snd(x[0])},left*1000+300);return d}this.said=x[1];setTimeout(()=>{if(g===this.gen)this.say(n)},((d||0)+.25)*1000);return d}
  async say(n){const f='speech/'+n+'.mp3';if(!this.c||!this.m.files[f]||!this.ok(f))return 0;const t=this.c.currentTime;for(const b of[this.amb,this.mus]){b.gain.setTargetAtTime(.5,t,.12)}const d=await this.shot(f,{bus:'vox'});clearTimeout(this.dk);this.dk=setTimeout(()=>{for(const b of[this.amb,this.mus])b.gain.setTargetAtTime(1,this.c.currentTime,.3)},d*1000+200);return d}
  async loop(f,gain,bus='amb',fade=1){if(!this.c||!this.ok(f))return null;const b=await this.buf(f);if(!b)return null;const q=this.m.files[f]||{},s=this.c.createBufferSource(),g=this.c.createGain(),a=q.loopStart??0,z=q.loopEnd??b.duration;s.buffer=b;s.loop=true;s.loopStart=a;s.loopEnd=z;g.gain.value=0;g.gain.setTargetAtTime(gain,this.c.currentTime,fade);s.connect(g).connect(this[bus]);s.start(0,/snore/.test(f)?a:a+Math.random()*(z-a));return {s,g,stop:(k=1)=>{const t=this.c.currentTime;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(0,t,k);s.stop(t+k*5)}}}
  async sceneLoop(f,g){const key=(this.gen||0)+f;if(this.lk==null)this.lk=new Set;if(this.lk.has(key))return;this.lk.add(key);const id=this.gen||0,l=await this.loop(f,g,'fx',.5);if(l){if(id!==(this.gen||0))l.stop(.2);else this.sceneLoops.push(l)}}
  // lines one after another; stops when the child goes somewhere else
  async talk(...L){const g=this.gen;for(const [n,gap=.6] of L){if(!this.c||g!==this.gen)return;await new Promise(r=>setTimeout(r,gap*1000));if(g!==this.gen)return;const d=await this.say(n);await new Promise(r=>setTimeout(r,d*1000))}}
  // one quiet tune at a time. Half the sample rate is enough for a music box and takes half the memory
  async music(n){if(this.tune==n)return;this.tune=n;if(!this.c||!this.m)return;const old=this.playing;this.playing=null;old?.stop(1.2);if(!n)return;const f='music/'+n+'.mp3',q=this.m.files[f];if(!q)return;
    const b=await this.raw(f).then(a=>new (self.OfflineAudioContext||self.webkitOfflineAudioContext)(2,1,22050).decodeAudioData(a)).catch(()=>null);if(!b||this.tune!=n)return;const c=this.c,s=c.createBufferSource(),g=c.createGain(),t=c.currentTime;s.buffer=b;s.loop=true;s.loopStart=q.loopStart??0;s.loopEnd=q.loopEnd??b.duration;g.gain.value=0;g.gain.setTargetAtTime(1,t,1.4);s.connect(g).connect(this.mus);s.start(0,s.loopStart);this.playing={s,g,stop:k=>{const t=c.currentTime;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(0,t,k);s.stop(t+k*5)}}}
  // k seconds of slow fading of everything, or back
  sink(to,k=.5){if(this.c)this.master.gain.setTargetAtTime(to,this.c.currentTime,k)}
  leave(){this.said=null;this.gen=(this.gen||0)+1;this.sceneLoops.forEach(l=>l.stop(.4));this.sceneLoops=[]}
  // set of loops with gains; whatever is missing fades out
  ambience(map={}){if(typeof map=='string')map=this.m.scenes[map]||{};this.want=map;if(!this.c)return;for(const [f,l] of this.loops)if(!(f in map)){this.loops.delete(f);l.then(x=>x&&x.stop(1.1))}for(const f in map){if(!this.loops.has(f))this.loops.set(f,this.loop(f,map[f]));else this.loops.get(f).then(x=>x&&x.g.gain.setTargetAtTime(map[f],this.c.currentTime,1))}}
}
