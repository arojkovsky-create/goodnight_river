// The free life of an animal at home: it wanders, plays with its things, comes when a thing or a place is touched, and goes back to its bed.
// life({g,acts,order,props,begin,end}) ; start(name) from a touch or when idle. A new touch cuts the old game short, unless it hangs in the air (lock).
import {deck} from './mischief.js';
export function life({g,ok=()=>true,acts,order,props=[],begin,end,drop=()=>{},settle=()=>{for(const p of props)p.home()}}){const next=deck(order);let on=null,want=null,after=null;const L={lock:0,n:0,get on(){return on},
  start(name,arg){if(!ok())return false;name||=next();after=null;if(on){want=[name,arg];if(!L.lock)cut();return true}on=name;L.lock=0;L.n++;begin(name);const s=acts[name](arg);s.play(fin);return true},
  // goes to bed first, then the story moves on
  leave(f){if(on=='home'||want?.[0]=='home')return;if(!on){f();return}L.start('home');after=f},
  stop(){on=want=after=null;L.lock=0;settle();drop()}};
  const fin=()=>{const f=after;after=null;on=null;L.lock=0;drop();if(want){const w=want;want=null;L.start(...w);after=f}else{end();f?.()}};
  const cut=()=>{g.q.length=0;g.mv.stop();settle();fin()};
  L.free=()=>{L.lock=0;if(want)cut()};return L}
