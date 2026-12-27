// Start of the evening. Until the 3D menu is in place the link can choose: ?hero=matyusha&winter&cartoon
export async function openMenu(game,q){const o={hero:q.get('hero')||'eva',winter:q.has('winter'),cartoon:q.has('cartoon')};game.start(o);const un=()=>game.sound.unlock();addEventListener('pointerdown',un);return o}
