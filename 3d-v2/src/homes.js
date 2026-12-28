// Every home: where it stands in the valley, how the camera walks up to it, which scene opens. Scenes load only when needed.
export const HOME={
  bear:{at:[-7.5,1.0,.4],r:1.9,near:[[-5.2,2.3,6.2],[-7.4,1.1,.2]],scene:()=>import('./denscene.js').then(m=>m.denScene),amb:'bear_den'},
  dog:{at:[-4.4,.8,1.9],r:1.0,near:[[-2.9,1.8,6.0],[-4.4,.8,1.8]],scene:()=>import('./dogscene.js').then(m=>m.dogScene),winter:{}},
  stork:{at:[-5.2,4.6,-7.2],r:1.25,near:[[-3.4,6.6,-2.2],[-5.2,5.0,-7.2]],scene:()=>import('./storkscene.js').then(m=>m.storkScene),winter:{hide:/flower|poppy/}},
  beaver:{at:[-1.4,.9,-12.2],r:1.6,near:[[.2,2.0,-7.0],[-1.3,.7,-12.0]],scene:()=>import('./beaverscene.js').then(m=>m.beaverScene)},
  cow:{at:[4.9,1.5,-12.0],r:1.7,near:[[4.0,2.4,-6.6],[4.8,1.3,-12.0]],scene:()=>import('./cowscene.js').then(m=>m.cowScene),winter:{under:[[-1.9,-.2,-2.5,1.9,2.6,1.5]]}},
  pig:{at:[6.2,1.0,-6.6],r:1.2,near:[[5.0,2.0,-2.4],[6.2,1.0,-6.6]],scene:()=>import('./pigscene.js').then(m=>m.pigScene),winter:{hide:/flower|dahlia/,under:[[-1.9,-.2,-2.5,1.9,2.6,.6]]}},
  cat:{at:[7.0,1.9,.2],r:1.9,near:[[4.0,2.6,5.0],[6.9,1.7,.0]],scene:()=>import('./catscene.js').then(m=>m.catScene),winter:{under:[[-3,-.2,-1.5,3.2,3.4,2.2]]}},
  hedgehog:{at:[5.9,.9,6.9],r:1.3,near:[[3.9,1.7,10.6],[5.9,.8,6.9]],scene:()=>import('./hedgehogscene.js').then(m=>m.hedgehogScene)},
  frog:{at:[-4.2,.4,6.2],r:1.15,near:[[-2.8,1.7,10.4],[-4.3,.5,6.0]],scene:()=>import('./frogscene.js').then(m=>m.frogScene),winter:{hide:/petal/}},
  fish:{at:[-.4,.2,2.2],r:1.1,near:[[-.2,1.8,6.2],[-.3,.0,2.0]],scene:()=>import('./fishscene.js').then(m=>m.fishScene),amb:'underwater_home'},
  carp:{at:[-.1,.1,7.4],r:1.1,near:[[.1,1.7,11.0],[-.1,-.1,7.4]],scene:()=>import('./carpscene.js').then(m=>m.carpScene),amb:'underwater_home'},
  duck:{at:[1.4,.5,3.2],r:.95,near:[[.9,1.6,6.6],[1.4,.4,3.2]],scene:()=>import('./duckscene.js').then(m=>m.duckScene),winter:{}}};
export const ANIMAL={fish:()=>import('./fish.js'),beaver:()=>import('./beaver.js'),hedgehog:()=>import('./hedgehog.js'),dog:()=>import('./dog.js'),bear:()=>import('./bear.js'),cat:()=>import('./cat.js'),carp:()=>import('./carp.js'),frog:()=>import('./frog.js'),cow:()=>import('./cow.js'),duck:()=>import('./duck.js'),pig:()=>import('./pig.js'),stork:()=>import('./stork.js')};
// Matyusha: who sits in whose home
export const SWAP={bear:'carp',dog:'frog',stork:'cow',beaver:'cat',cow:'hedgehog',pig:'stork',cat:'bear',hedgehog:'duck',duck:'dog',frog:'fish',fish:'pig',carp:'beaver'};
export const TENT=()=>import('./tentscene.js').then(m=>m.openTent); // the child goes to bed
