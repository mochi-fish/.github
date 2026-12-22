import { openMap } from './tools/vclock.mjs';
const NOW=Date.parse('2026-12-14T22:40:00+08:00');
const m=await openMap('out/map-hook.html',{q:'',scale:1,start:NOW}); const p=m.page;
await m.frames(60,60); await p.keyboard.press('p'); await m.frames(8*60,60); await p.evaluate(()=>{window.__STAR.ringMode='day'});
const cams=[['whale',0,0.02,2.6],['name',0.021,-0.087,8],['mid',.45,-.52,4.5],['band',.79,-.28,14]];
for(const [c,d] of [['end',99],['cut',22.42]]) for(const [n,x,y,z] of cams){ await p.evaluate(([a,b,q,v])=>{const S=window.__STAR; S.cursor=Math.min(S.T1,S.T0+(v-1)*86400000); S.look(a,b,q)},[x,y,z,d]); await m.frames(20,60); await p.screenshot({path:`stills/p2-${c}-${n}.jpg`,type:'jpeg',quality:88}); }
await m.close();
