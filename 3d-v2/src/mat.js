// Матюша. make(base) -> rig, act.<name>(rig); everything lives in hero.js and heropose.js
import {make as hero} from './hero.js';
export const make=(base,o)=>hero(base,'matyusha',o);
export const act=Object.fromEntries(['stand','torch','wave','shh','yawn','laugh','cheer','clap','point','wonder','knock'].map(n=>[n,(g,...a)=>g.act[n](...a)]));
