// node build.mjs [dist] : one page, one script, the data the scenes ask for and the ready sounds
import * as es from 'esbuild';import fs from 'fs';import {execSync} from 'child_process';process.chdir(import.meta.dirname);
const D=process.argv[2]||'dist',O=fs.existsSync('out')?'out':'data';fs.rmSync(D,{recursive:true,force:true});fs.mkdirSync(D+'/data/tex',{recursive:true});
let s=fs.readFileSync('src/index.html','utf8').replace(/<!--IM-->[\s\S]*?<!--\/IM-->/,'');const a=s.indexOf('<script type="module">'),b=s.indexOf('</script>',a);fs.writeFileSync('src/_entry.js',s.slice(a+22,b));
s=s.slice(0,a)+'<script>window.BASE="data/"</script><script type="module" src="game.js">'+s.slice(b);fs.writeFileSync(D+'/index.html',s);
const root=import.meta.dirname+'/node_modules/three/build/';
const r=await es.build({entryPoints:['src/_entry.js'],bundle:true,minify:true,metafile:true,format:'esm',target:'es2022',outfile:D+'/game.js',logLevel:'error',plugins:[{name:'t',setup(p){p.onResolve({filter:/^three(\/webgpu)?$/},()=>({path:root+'three.webgpu.js'}));p.onResolve({filter:/^three\/tsl$/},()=>({path:root+'three.tsl.js'}))}}]});
const code=Object.keys(r.metafile.inputs).filter(f=>f.startsWith('src/')).map(f=>fs.readFileSync(f,'utf8')).join('\n');
for(const f of fs.readdirSync(O))if(/\.(glb|json|bin)$/.test(f)){const n=f.replace(/\.\w+$/,'');if(code.includes(f)||new RegExp(`['"/]${n}['"]`).test(code))fs.copyFileSync(`${O}/${f}`,`${D}/data/${f}`)}
for(const f of fs.readdirSync(O))if(/^(mat|uly|eva)\./.test(f)||f=='title.json'||f=='menu.bin')fs.copyFileSync(`${O}/${f}`,`${D}/data/${f}`);
for(const f of fs.readdirSync(O+'/tex')){const n=f.replace(/\.\w+$/,'');if(new RegExp(`\\b${n}\\b`).test(code))fs.copyFileSync(`${O}/tex/${f}`,`${D}/data/tex/${f}`)}
const A=fs.existsSync('out/audio')?'out/audio':'audio',m=JSON.parse(fs.readFileSync(A+'/manifest.json'));let n=0;for(const f in m.files)if(m.files[f].status!='pending'&&fs.existsSync(`${A}/${f}`)){fs.mkdirSync(`${D}/data/audio/${f}`.replace(/\/[^/]*$/,''),{recursive:true});fs.copyFileSync(`${A}/${f}`,`${D}/data/audio/${f}`);n++}for(const f of['manifest.json','CREDITS.md'])fs.copyFileSync(`${A}/${f}`,`${D}/data/audio/${f}`);
// short sounds go into one file per folder; music and nature loops stay separate
{const Q=`${D}/data/audio/`,mm=JSON.parse(fs.readFileSync(Q+'manifest.json'));mm.packs={};for(const g of['animals','fx','steps','speech']){const parts=[];let o=0;for(const f of Object.keys(mm.files))if(f.startsWith(g+'/')&&fs.existsSync(Q+f)){const b=fs.readFileSync(Q+f);mm.packs[f]=[g+'.bin',o,b.length];o+=b.length;parts.push(b)}fs.writeFileSync(Q+g+'.bin',Buffer.concat(parts));fs.rmSync(Q+g,{recursive:true,force:true})}fs.writeFileSync(Q+'manifest.json',JSON.stringify(mm))}
console.log(n,'sounds');console.log(execSync(`du -ah ${D}/data | sort -h | tail -34; du -sh ${D}; find ${D} -type f | wc -l`)+'');
