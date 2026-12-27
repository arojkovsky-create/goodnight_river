import * as es from 'esbuild';import fs from 'fs';import {execSync} from 'child_process';process.chdir(import.meta.dirname);
const D=process.argv[2]||'dist';fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(D+'/data/tex',{recursive:true});
let s=fs.readFileSync('src/index.html','utf8').replace(/<!--IM-->[\s\S]*?<!--\/IM-->/,'');const a=s.indexOf('<script type="module">'),b=s.indexOf('</script>',a);fs.writeFileSync('src/_entry.js',s.slice(a+22,b));
s=s.slice(0,a)+'<script>window.BASE="data/"</script><script type="module" src="game.js">'+s.slice(b);fs.writeFileSync(D+'/index.html',s);
const root=import.meta.dirname+'/node_modules/three/build/';
await es.build({entryPoints:['src/_entry.js'],bundle:true,minify:true,format:'esm',target:'es2022',outfile:D+'/game.js',logLevel:'error',plugins:[{name:'t',setup(p){p.onResolve({filter:/^three(\/webgpu)?$/},()=>({path:root+'three.webgpu.js'}));p.onResolve({filter:/^three\/tsl$/},()=>({path:root+'three.tsl.js'}))}}]});
for(const f of['bear.glb','bear.json','den.bin'])fs.copyFileSync('out/'+f,D+'/data/'+f);for(const f of fs.readdirSync('out/tex'))fs.copyFileSync('out/tex/'+f,D+'/data/tex/'+f);console.log(execSync(`du -ah ${D}|sort -h|tail -9`)+'');
