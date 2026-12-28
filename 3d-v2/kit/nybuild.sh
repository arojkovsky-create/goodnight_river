# bash nybuild.sh : build the New Year edition of the current shared sources into nyb/dist
cd /home/claude/w; D=/mnt/project-files/good-night-river-3d-v2; cp $D/src/* src/; cp -u $D/data/*.* out/ 2>/dev/null; cp $D/audio/manifest.json out/audio/; (cd $D/audio; find . -type f -newer /home/claude/w/nyb/build.mjs) | while read f; do mkdir -p out/audio/$(dirname $f); cp $D/audio/$f out/audio/$f; done
rm -rf nyb/src; cp -r src nyb/src; cp $D/build.mjs nyb/
python3 - <<'P'
import re
p='nyb/src/index.html';i=open(p).read()
if 'openNewYear' not in i:
    i=i.replace("await game.menu_();l","if(newYearNow(q)){if(q.has('ny')||window.NY)q.set('winter','');await openNewYear(game)}await game.menu_();l").replace("import {openMenu} from './start.js';","import {openMenu} from './start.js';import {openNewYear,newYearNow} from './newyear.js';")
assert 'openNewYear(game)' in i; open(p,'w').write(i)
P
(cd nyb && node build.mjs dist | tail -3)
python3 - <<'P'
import re
p='nyb/dist/index.html';s=open(p).read()
s=s.replace('window.BASE="data/"','window.BASE="data/";window.NY=1').replace('<title>Спокойной ночи, река</title>','<title>Новый год у реки</title>')
s=re.sub(r'(<meta name="claude:search" content=")[^"]*','\\1Новогодняя 3D-игра на ночь для малышей: зимняя река, большая ёлка, Дед Мороз, снеговик, подарки, гирлянды, салют и северное сияние. Двенадцать зверей в вязаных шапках ждут, когда ребёнок зайдёт в гости и уложит их спать. Three.js, WebGPU.',s)
assert 'window.NY=1' in s and 'Новый год у реки' in s; open(p,'w').write(s)
P
