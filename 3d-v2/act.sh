# act.sh out act dt n [WH]: a game of the bear as a strip of frames
cd /home/claude/w; A=(); for i in $(seq 1 $4); do A+=("adv($3)"); done
TO=100000 timeout 580 node shot.mjs "src/gameview.html?grass=400&${Q:-}" $1 ${5:-440x248} ${C:-5} "(async()=>{S.night.value=.4;game.start({hero:'eva',winter:${W:-false}});await game.enter('${H:-bear}');app.autoDelay=1e9;adv(.3);const c=game.cur;c.D.greet();adv(7);window.dead=0;c.life.start('$2');const t0=Date.now();adv(.4)})()" "${A[@]}" 2>&1 | grep -v "ms$\|^load"
