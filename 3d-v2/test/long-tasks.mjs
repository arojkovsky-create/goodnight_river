import {chromium} from '/home/claude/w/node_modules/playwright-core/index.mjs';import http from 'http';import fs from 'fs';
const port=8200+Math.floor(Math.random()*20000),mt={js:'text/javascript',html:'text/html',json:'application/json',jpg:'image/jpeg'},ROOT=process.env.ROOT||'/home/claude/w/dist/';
http.createServer((q,s)=>{try{let p=decodeURI(q.url.split('?')[0]);if(p=='/')p='/index.html';p=ROOT+p;s.setHeader('content-type',mt[p.split('.').pop()]||'application/octet-stream');s.end(fs.readFileSync(p))}catch(e){s.statusCode=404;s.end()}}).listen(port);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:'--enable-unsafe-webgpu --use-webgpu-adapter=swiftshader --enable-features=Vulkan --use-vulkan=swiftshader --use-angle=swiftshader --enable-unsafe-swiftshader'.split(' ')});
const p=await b.newPage({viewport:{width:320,height:240}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{window.LT=[];new PerformanceObserver(l=>{for(const e of l.getEntries())LT.push([Math.round(e.startTime),Math.round(e.duration)])}).observe({type:'longtask',buffered:true})});
const t0=Date.now();await p.goto(`http://localhost:${port}/?child=matvey`);while(!await p.evaluate('!!window.ready'))await new Promise(r=>setTimeout(r,200));
await p.evaluate(()=>{window.T0=performance.now();app.render=()=>{};window.HM=[];const o=game.back.onHome;const iv=setInterval(()=>{const n=Object.keys(game.rooms||{});for(const k of n)if(!HM.find(h=>h[0]==k))HM.push([k,Math.round(performance.now()-T0)])},50)});console.log('menu',(Date.now()-t0)/1000);
const end=Date.now()+ +(process.env.MAX||400)*1000;while(Date.now()<end&&!await p.evaluate(()=>!!game.back.done))await new Promise(r=>setTimeout(r,1000));
console.log(await p.evaluate(()=>{const L=LT.filter(e=>e[0]>T0).map(e=>[Math.round(e[0]-T0),e[1]]);return 'done '+game.back.done+' homes '+JSON.stringify(HM)+'\nlong tasks '+L.length+' sum '+L.reduce((a,b)=>a+b[1],0)+' ms, over 100: '+L.filter(e=>e[1]>100).length+'\ntop '+JSON.stringify(L.sort((a,b)=>b[1]-a[1]).slice(0,25))}));
await b.close();process.exit()
