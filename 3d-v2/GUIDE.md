# Как устроена 3D-версия v2 (для тех, кто делает зверей, жилища и долину)

Эталон стиля: берлога медведя. Снимки в `screens/`, референсы в `../good-night-river/3d-screens/references/`.

## Конвейер
1. **Референс зверя.** `kit/img.py` (gemini-3-pro-image) рисует лист модели по референсу жилища: анфас, профиль, три четверти, голова крупно. С него снимаются пропорции.
2. **Лепка.** `kit/sculpt.py`: «глина» из полей расстояний с плавным слиянием и вырезанием, на выходе один гладкий меш со скелетом, цветом, длиной и направлением шерсти. Пример: `kit/bear.py`. Правила:
   - поза покоя такая, чтобы лапы не касались тела и друг друга, иначе при подъёме лапы натянется перепонка;
   - рот: щель вырезать первой, челюсть добавить отдельной костью `jaw`; `jaw: -0.13` закрыт, `0.2` улыбка, `0.6` зевок;
   - когти берут веса у ближайшей кожи; нос, язык и когти отдельными мешами;
   - брови сидят на своих костях `browL/R`.
3. **Мех.** `src/character.js` сажает на кожу 60-70 тысяч настоящих изогнутых травинок-прядей. Длина задаётся в `_FUR.w` (0 голая кожа, 0.2 бархат морды, 1 полная длина). Для перьев брать длину больше и ширину 0.03, для рыб и лягушки мех отключить и сделать глянцевую кожу.
4. **Глаза и веки** живые: взгляд, моргание, полузакрытые веки, ресничный край.
5. **Движение.** `src/rig.js`: поза = набор каналов, каждый канал догоняет цель на своей пружине, лапы ставятся через IK. Позы и сценки медведя: `src/bear.js`, `src/denscene.js`. Дыхание, моргание и движения глаз идут всегда.
6. **Жилище.** `kit/cave.py` строит геометрию кодом, `kit/bake.py` запекает в вершины холодный свет и отскоки огня через Cycles (bpy), `kit/pack.py` сжимает (34 МБ в 2,6 МБ). Живой свет (костёр, лампа) считается в кадре и отбрасывает тени.
7. **Проверка.** `node shot.mjs "src/index.html?manual" out.jpg 960x720 2 "adv(2)" "(sc.D.greet(),adv(3))"` снимает кадры настоящим WebGPU. Каждый кадр открыть и сравнить с референсом бок о бок.

## Правила стиля
- Никаких плоских спрайтов; никаких собранных из шаров и конусов фигур с видимыми стыками.
- Тёплый основной свет и холодный контровой. Самое яркое место в кадре: огонь, окно или луна.
- Крупные мягкие формы, мелкая деталь только там, куда смотрит ребёнок.
- Значения степеней и отражений держать через `saturate`: выход за 0..1 на краях при сглаживании даёт белые вспышки.

## Лицензии
Модели, анимации и шейдеры сделаны кодом в этом проекте. Текстуры `rock, soil, wood, quilt`: Gemini (Google AI Studio, ключ Антона). three.js 0.188, MIT.

## Установка
`pip install bpy==5.3.1 numpy scipy scikit-image numba fast-simplification`, `npm i three@0.188 esbuild playwright-core`. Сборка: `node build.mjs`.

## Water and sky (shared, ready to use)
- `src/sky.js`: `const sky=makeSky(app); sky.update(t)` gives dome, stars, crescent moon, winter aurora. Uniforms: `S.night.value` 0 sunset .. 1 deep night, `S.winter.value` 0/1.
- `src/water.js` (imports sky.js): `const w=makeWater(app,{size:[12,12],y:0,flow:[.15,1],speed:.35,depth:1,shallow:'#3fae9f',deep:'#0d3a5c',foam:1,calm:.5,reflect:.5}); scene.add(w.mesh)`; each frame `w.update(t,dt)`; on tap `w.ripple(x,z,1)`. `reflect` is the mirror resolution (0 = sky only, cheap; .5 = real mirror of the scene). The mesh follows `S.winter` and turns to ice; pass `ice:0` to keep it liquid.
- `app.js` camera far is now 700 so the sky dome shows. Take the new copy.
- Outdoor example: `src/valleyview.html` + `src/valley.js`. Outdoor light bake: `kit/bake2.py`.

## Guests: Matyusha's version (animals in the wrong homes)
Any animal must be able to appear in any home. `src/guest.js` does the acting; two small things are needed from each animal and each home. Working example: `bear.js` + `denscene.js`. Try it: `src/guestview.html?scene=denscene&fn=denScene&guest=frog`.
1. `src/<animal>.js` exports `make(base)` -> Rig and `act`:
   `{height, rest, greet:[[t,pose]..], laugh:[..], sleepy:[..], night:[..], helmet, seat?, seatZ?, swims?, pod?}`. Only poses, no scene code; the animal stands or sits at the origin on a flat floor, facing +Z. `height` = metres at scale 1. `helmet` = radius of the air bubble round the head under water (`helmetAt` optional, head space). `seat` = seat height if the poses need something to sit on (a stump appears). Swimmers: `swims:true, pod:<radius of the water bubble>`. `sleepy` ends lying or drowsy, `night` ends asleep.
2. `src/<home>scene.js`: `xScene(app, base, snd, o={})`. If `o.guest` is set, build the home without its own animal and return `guestActor(app,{base,guest:o.guest,snd,at:[x,y,z],yaw,size,lights,wet,cams:{wide,face,sleep},lamp:{at,r,off(){..}},update(t,dt){..}})`. `size` = height in metres a guest should have there; `wet:true` for under water homes.
Matyusha's map: den=carp, kennel=frog, stork nest=cow, beaver lodge=cat, cowshed=hedgehog, pigpen=stork, cat house=bear, hedgehog tree=duck, duck nest=dog, frog pond=fish, fish home=pig, carp jug=beaver.

## Rules so scenes can be swapped in one app
- Add things only to `app.scene`, `app.upd`, `app.taps`. Call `app.on.asleep?.(id)` once the animal sleeps. No global listeners, no intervals.
- Every scene is started when the child enters and thrown away afterwards, so set every shared uniform you use (S.night, rim, app.dim.g=1, app.minFov) at the start.
- Budget per home: under 8 MB of data, under 1.2 M triangles with fur, at most one shadow light.

## Heroes and menu (ready)
- `src/hero.js`: `make(base,'matyusha'|'ulyasha'|'eva',{hair:.4,snd})` -> Rig with `.act` (stand, torch, wave, shh, yawn, laugh, cheer, clap, point, wonder, knock), `.P` poses, `.walk(speed)`, `.torch`. `forMap(rig)` returns the child that `Game.setHero` expects. Heights: 1.14, 1.33, 0.87. Call `rig.update(dt)` every frame. `src/mat.js, uly.js, eva.js` are thin `make/act` wrappers.
- `src/menuscene.js`: `menuScene(app,base,snd,{winter,valley,setNight})` answers through `app.on.start({hero,winter,cartoon})`; `dispose({keep:'mat'})` returns the chosen child ready for the map. `openMenu(game,q)` does the whole hand-over; `src/start.js` can become `export {openMenu} from './menuscene.js'`. Without `?winter` or `?summer` the season follows the month; the snow globe switches it.
- `src/tentscene.js`: `tentScene(app,base,snd,{hero,winter,valley,setNight,say})`, the finale: wave, tent, torch off, asleep, then `app.on.asleep(hero)`. `openTent(game)` does it over the game's own valley and stars and resolves when the child sleeps; the scene is `game.tent`, with `dispose()`. Test page `src/tentview.html?hero=mat&winter`.
- `shot.mjs`: an expression that returns a value gives a page screenshot (black in WebGPU) instead of the rendered frame; wrap it in `void(...)`.
- Data: `mat|uly|eva.{glb,json,hair.bin}`, `menu.bin`, `title.json`. The .glb and .hair.bin files are gzip inside; `hero.js` unpacks them. `build.mjs` finds files by literal name in the code: check that `*.hair.bin` and the hero files are copied (names are built from the id).
- Rebuild: `python3 kit/mat.py` (uly, eva); lettering `kit/title.py`, needs `pip install fonttools brotli` and npm `@fontsource/pacifico` (Pacifico, SIL OFL). Test pages: `src/heroview.html`, `src/menuview.html`.
