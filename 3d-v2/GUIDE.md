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

## Two versions: Matvey and Eva (Anton, 2026-12-29)
Two children, `matvey` and `eva` (Ulyasha is removed). Eva: every animal at home, own voice. Matvey, the funny one: homes AND voices mixed up (`SWAP` in homes.js, voices in audio.js).
- Only the chosen child's 12 homes are in memory. `back.cast(who)` drops the other child's homes and builds the new ones behind the menu; `game.guestOf(id)` = who lives there tonight, or null.
- `guest.js` = a guest's life in somebody else's home (walks, tries the owner's things, plays pranks). `mixup.js` = where it may walk and the one big joke of each of the 12 pairs. `pranks.js` = shared small jokes and particles. No timers, no new meshes after the build: jokes are generators, `reset()` must bring everything back. Test page `src/guestview.html?home=bear`.
- Speech: nobody talks but the narrator, and only at the start (`intro_mat|eva`), when an animal falls asleep (Eva `good_night_<home>`, Matvey `mat_night_<guest>`, with the address «уважаемый ...») and once at the end (`all_asleep_mat|eva`). Texts in `audio-build/lines2.py`, `duo.py <audio> <new mp3>` puts them into the manifest. After `pack.py` run `duo.py` again.

## Homes are built once (preload, since 2026-12-28)
- **First start must be fast.** On 2026-12-28 it took three minutes on a MacBook M2, because 1002 shader programs were compiled before the menu. Now the menu waits only for the river, the children and the menu itself (about 105 programs, 11 to 14 MB). Everything else is made behind it by `backstage.js`: New Year decorations, hidden things on the map, the 12 homes one after another, the tent of this evening's child.
- A home that is not ready has dark windows (`game.windows()`). `back.need(id)` puts it first in the queue (its files too, see `files:` in `homes.js`); the child knocks and waits at the door.
- Shared uniforms (`S`, `rim`) belong to the picture on the screen. While a home is built they are swapped, so every frame, touch and write to `S` goes through `app.around(f)` / `game.back.live(f)`.
- Count programs after changes: each new combination of material, lights and sample count is a new one. Children have the same list of lamps in the menu and on the map; the reflection in the water uses 4 samples like the screen.
- `Game.prepare()` makes everything at once, only for tests (`?manual&prep`). Entering a home swaps the stage (own scene, taps, upd, camera) and calls `room.reset()`.
- A scene must return `reset()`: everything back to the start of an evening, at once, without building anything. No `setTimeout`, no own clocks: use `fx.after` or time in `upd`. No new meshes or materials after the build.
- Season is a switch: `winterize()` returns `set(true/false)`, New Year dress has `show(true/false)`. `room.play.tree(v)` tells the animal that the fir stands in its way.
- Memory: `pack.js` (small number types, shared shadow maps and textures, `slim()` drops the copies in RAM), `tuft.js` (grass and hay as instanced blades). `files.js` downloads everything first; `build.mjs` writes `data/files.json` and makes all files smaller: `kit/glbz.mjs` (glb, hair), `kit/lean.mjs` (sets), `kit/voicez.sh` (sounds, needs ffmpeg); npm packages: three, esbuild, meshoptimizer. The sources stay as they were.
- Free life of the animals: `life.js` (what to do next, touches cut in), `fun.js` (walking, jumps, `score()` = a small script of steps, `Prop` = a thing that can be held and thrown and always comes home). The bear is a short example: `denplay.js`.
- Light and air over the river: `atmos.js` (rays, leaves, wind curls, lights on the water, moths, constellations, driven snow), cloud shadows `shade()` in `sky.js`, wind waves and snow glitter in `valley.js`.
- Tests: `evening.sh hero query out cartoon|taps` plays a whole evening on dist; `act.sh` in the bear's case shows one game as a strip of frames.

## Buttons over the picture (Anton, 2026-12-31)
Three round buttons with captions, class `.k` in index.html, inside `#w` so that they turn with the picture.
- «К реке» (`#b`): out of the home at any moment. If the animal already sleeps, it counts as put to bed.
- «Спать» (`#z`): `game.bed()`; `toBed()` calls D.sleepy() from rest or full, D.night() from bed. In the middle of a game the picture dims for half a second, the home is reset() and then D.sleepy(). So every home needs: `state`, `reset()`, `D.sleepy()`, `D.night()`, and sleepy must start well right after reset. 5 to 10 s from the touch to sleep, checked for all homes and guests with test/bed.sh.
- «Автопоказ» (`#g`): `game.show(on)` = `game.cartoon` + `app.autoDelay` 3 or 16, can be switched anywhere. In the menu it lights the wooden sign; if no child is chosen in 3 s, the child of the last evening goes by itself. Hidden during the finale.

## Speed on a tablet (since 2026-12-31)
Anton: the game was unplayable on an iPad M4 opened from the Home Screen. Found with test/frame-stat.mjs: the river drew 8.5 to 11.4 million triangles in a frame (balls of the garlands, the sun shadow and the river mirror more than the homes). Now the worst river frame is about 3 million. three.js 0.188 was already the newest, engine time on the processor is 7 to 9 ms and did not change. The real iPad was never measured.
- Budget: river about 3 M triangles in the worst frame (picture + sun shadow + mirror), a home under 1.7 M. Count after adding things. Hundreds of small copies (balls, bulbs, sparks) get the lowest geometry that still looks round.
- Layers: 0 and 1 = the picture; 1 = not in the mirror or sun shadow; 3 = `ghost()` doubles, light copies seen only by the sun shadow and the mirror. Sun shadow every 4 to 10 frames, mirror every 2 to 4, lamps of a home every second frame (`st.lamps`).
- `less.js`: share of the fur and grass blades per level (`LESS`) and how much wider the rest become (`WIDE`).
- `app.js`: `LEVEL` = six levels (blades, megapixels). `pace()` takes the middle frame of 32 (or of 1.5 s) and steps down within 2 to 4 s, up after 8 s of smooth frames; it notices the 30 fps of power saving. The level is kept in localStorage `river.level`; `?level=0..5` sets it. Simulation: test/pace.mjs.
- Homes are built behind the picture: no single step should hold the page longer than 0.1 s. Break work with `await rest()`; do not use Raycaster on whole homes (`under()` in nyhomes.js reads the numbers directly and gives the same heights). test/long-tasks.mjs lists the stalls. Known one left: about 1.6 s before the cowshed, a picture upload, seen only in the software renderer.
- Turning: manifest `orientation: any`, `display: standalone`. iPadOS can keep the old settings of a saved icon until it is removed and added again. If turning is locked, the round button in the menu (portrait + touch only) turns the picture: `#w.t1/.t2`, `app.turned`, localStorage `river.turn`. Check with test/turn.mjs.
- The «i» dialog in the menu shows frames per second, WebGPU or WebGL, picture size and quality 1 to 6.
- One noisy measurement proves nothing: the software renderer drifts by 200 ms and more. Repeat with and without the thing at least three times.

## Rules so scenes can be swapped in one app
- Add things only to `app.scene`, `app.upd`, `app.taps`. Call `app.on.asleep?.(id)` once the animal sleeps. No global listeners, no intervals.
- Every scene is started when the child enters and thrown away afterwards, so set every shared uniform you use (S.night, rim, app.dim.g=1, app.minFov) at the start.
- Budget per home: under 8 MB of data, under 1.2 M triangles with fur, at most one shadow light.

## Heroes and menu (ready)
- `src/hero.js`: `make(base,'matvey'|'eva',{hair:.4,snd})` -> Rig with `.act` (stand, torch, wave, shh, yawn, laugh, cheer, clap, point, wonder, knock), `.P` poses, `.walk(speed)`, `.torch`. `forMap(rig)` returns the child that `Game.setHero` expects. Heights: 1.14, 1.33, 0.87. Call `rig.update(dt)` every frame. `src/mat.js, uly.js, eva.js` are thin `make/act` wrappers.
- `src/menuscene.js`: `menuScene(app,base,snd,{winter,valley,setNight})` answers through `app.on.start({hero,winter,cartoon})`; `dispose({keep:'mat'})` returns the chosen child ready for the map. `openMenu(game,q)` does the whole hand-over; `src/start.js` can become `export {openMenu} from './menuscene.js'`. Without `?winter` or `?summer` the season follows the month; the snow globe switches it.
- `src/tentscene.js`: `tentScene(app,base,snd,{hero,winter,valley,setNight,say})`, the finale: wave, tent, torch off, asleep, then `app.on.asleep(hero)`. `openTent(game)` does it over the game's own valley and stars and resolves when the child sleeps; the scene is `game.tent`, with `dispose()`. Test page `src/tentview.html?hero=mat&winter`.
- `shot.mjs`: an expression that returns a value gives a page screenshot (black in WebGPU) instead of the rendered frame; wrap it in `void(...)`.
- Children re-sculpted 2026-12-28 after Anton's criticism. Their look follows the painted sprites `good-night-river/art/{uly,mat,eva}_*.webp`: round soft head, small nose and mouth, Ulyasha with long wavy auburn hair and plain pink pajamas. A solid `hairbase` shell sits under the strands.
- Build and show are separate: `prepareMenu(game)` builds once (`game.menu`), `openMenu(game,q)` only shows it and can be called again; `prepareTent(game,hero)` builds (`game.tent_`), `openTent(game)` shows it and sets `game.tent`. Prepare starts no sounds, timers or clocks. The three children are shared by the menu, the map and the tent, so never dispose a hero's geometry when starting again.
- `child.look(p)`: the child on the map looks at world point p while walking; `null` stops it.
- Data: `mat|eva.{glb,json,hair.bin}`, `menu.bin`, `title.json`. The .glb and .hair.bin files are gzip inside; `hero.js` unpacks them. `build.mjs` finds files by literal name in the code: check that `*.hair.bin` and the hero files are copied (names are built from the id).
- Rebuild: `python3 kit/mat.py` (eva); lettering `kit/title.py`, needs `pip install fonttools brotli` and npm `@fontsource/pacifico` (Pacifico, SIL OFL). Test pages: `src/heroview.html`, `src/menuview.html`.
