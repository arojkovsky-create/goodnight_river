// Recorded sounds only. One voice at a time, soft loops with crossfades, silence for files that do not exist yet.
export class Sound{
  constructor(base){this.base=base;this.hero='eva';this.bufs=new Map;this.last={};this.loops=new Map;this.want={};this.sceneLoops=[];this.mute=false}
  async init(){this.m=await fetch(this.base+'manifest.json').then(r=>r.json()).catch(()=>({events:{},voices:{},files:{},scenes:{}}));return this}
  // must be called from a touch
  unlock(){if(this.c){if(this.c.state!='running')this.c.resume();return}const c=this.c=new (self.AudioContext||self.webkitAudioContext)();c.resume();this.master=c.createGain();this.master.connect(c.destination);const bus=n=>{const g=this[n]=c.createGain();g.connect(this.master)};['fx','amb','vox','mus'].forEach(bus);this.lp=c.createBiquadFilter();this.lp.type='lowpass';this.lp.frequency.value=900;this.lp.connect(this.amb);this.ambience(this.want)}
  ok(f){const q=this.m.files[f];return !q||q.status!='pending'}
  buf(f){if(!this.bufs.has(f)){this.bufs.set(f,fetch(this.base+f).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(a=>this.c.decodeAudioData(a)).catch(()=>null));if(this.bufs.size>70)this.bufs.delete(this.bufs.keys().next().value)}return this.bufs.get(f)}
  pick(L,k){let i=Math.random()*L.length|0;if(L.length>1&&i==this.last[k])i=(i+1)%L.length;this.last[k]=i;return L[i]}
  async shot(f,{bus='fx',gain=1,rate=1}={}){if(!this.c||!f||!this.ok(f))return 0;const b=await this.buf(f);if(!b)return 0;const s=this.c.createBufferSource(),g=this.c.createGain();s.buffer=b;s.playbackRate.value=rate;g.gain.value=gain;s.connect(g).connect(this[bus]);if(bus=='vox'){this.hush();this.cur={s,g}}s.start();return b.duration/rate}
  hush(){const q=this.cur;if(q){const t=this.c.currentTime;q.g.gain.setTargetAtTime(0,t,.05);q.s.stop(t+.3);this.cur=null}}
  voice(id,sleepy){const v=this.m.voices[this.hero]?.[id];if(!v)return;const f=sleepy?v.sleepy:this.pick(v.awake,'v'+id);return this.shot(f,{bus:'vox',rate:v.awake.length<2?.96+Math.random()*.08:1})}
  // names used by the scenes; <animal>_hello/_laugh/_yawn/_snore fall back to that animal's voice for the chosen child
  snd(n){if(!this.c||!this.m)return;const e=this.m.events[n],x=/^([a-z]+)_(hello|laugh|hungry|yum|yawn|sleepy|snore)$/.exec(n),who=e?.voiceOf||(x&&x[1]),v=who&&this.m.voices[this.hero]?.[who],own=v&&v.sound==who,calm=/yawn|sleep|snore|soft/.test(n);
    if(e&&!(v&&!own&&(e.voiceOf||(x&&/hello|laugh|hungry|yum/.test(x[2]))))){if(e.loop)return this.sceneLoop(e.files[0],e.gain??1);const f=this.pick(e.files,n);return this.shot(f,{bus:x||e.voiceOf?'vox':'fx'})}
    if(v)return this.voice(who,calm)}
  async say(n){const f='speech/'+n+'.mp3';if(!this.c||!this.m.files[f]||!this.ok(f))return 0;const t=this.c.currentTime;for(const b of[this.amb,this.mus]){b.gain.setTargetAtTime(.5,t,.12)}const d=await this.shot(f,{bus:'vox'});clearTimeout(this.dk);this.dk=setTimeout(()=>{for(const b of[this.amb,this.mus])b.gain.setTargetAtTime(1,this.c.currentTime,.3)},d*1000+200);return d}
  async loop(f,gain,bus='amb',fade=1){if(!this.c||!this.ok(f))return null;const b=await this.buf(f);if(!b)return null;const q=this.m.files[f]||{},s=this.c.createBufferSource(),g=this.c.createGain(),a=q.loopStart??0,z=q.loopEnd??b.duration;s.buffer=b;s.loop=true;s.loopStart=a;s.loopEnd=z;g.gain.value=0;g.gain.setTargetAtTime(gain,this.c.currentTime,fade);s.connect(g).connect(this[bus]);s.start(0,/snore/.test(f)?a:a+Math.random()*(z-a));return {s,g,stop:(k=1)=>{const t=this.c.currentTime;g.gain.cancelScheduledValues(t);g.gain.setTargetAtTime(0,t,k);s.stop(t+k*5)}}}
  async sceneLoop(f,g){const key=(this.gen||0)+f;if(this.lk==null)this.lk=new Set;if(this.lk.has(key))return;this.lk.add(key);const id=this.gen||0,l=await this.loop(f,g,'fx',.5);if(l){if(id!==(this.gen||0))l.stop(.2);else this.sceneLoops.push(l)}}
  leave(){this.gen=(this.gen||0)+1;this.sceneLoops.forEach(l=>l.stop(.4));this.sceneLoops=[]}
  // set of loops with gains; whatever is missing fades out
  ambience(map={}){if(typeof map=='string')map=this.m.scenes[map]||{};this.want=map;if(!this.c)return;for(const [f,l] of this.loops)if(!(f in map)){this.loops.delete(f);l.then(x=>x&&x.stop(1.1))}for(const f in map){if(!this.loops.has(f))this.loops.set(f,this.loop(f,map[f]));else this.loops.get(f).then(x=>x&&x.g.gain.setTargetAtTime(map[f],this.c.currentTime,1))}}
}
