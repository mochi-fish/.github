import { openMap } from './tools/vclock.mjs'; import fs from 'node:fs/promises';
const NOW=Date.parse('2026-12-14T22:40:00+08:00');
const m=await openMap('out/map-hook.html',{q:'',scale:1,start:NOW}); const p=m.page;
await m.frames(60,60); await p.keyboard.press('p'); await m.frames(8*60,60);
const info=await p.evaluate(()=>{ const S=window.__STAR; S.ringMode='day'; const D=86400000; const t0=S.T0; const N=S.nodes; const f=(q)=>N.filter(n=>String(n.text).includes(q)).map(n=>[n.kind,n.text.slice(0,20),n.t?new Date(n.t).toISOString():null,n.x,n.y]); return { T0:new Date(t0).toISOString(),T1:new Date(S.T1).toISOString(),R:S.R,W:S.W,H:S.H, r:[1,5,10,15,18,19,20,21,22,23,24,25].map(d=>[d,+S.rAt(t0+(d-1)*D).toFixed(4)]), ab:S.absences.map(a=>[a.days,S.rAt(a.from),S.rAt(a.to)]), name:f('有人管我叫'), no:f('请假信'), rev:f('不说去哪'), last:f('下次去哪'), rings:S.rings.length, mo:S.moments&&S.moments.map(x=>x.label) } });
console.log(JSON.stringify(info,null,1));
await fs.mkdir('stills',{recursive:true});
const shot=async(n)=>{ await m.frames(2,60); await p.screenshot({path:`stills/${n}.jpg`,type:'jpeg',quality:88}); };
await shot('full'); const nm=info.rev[0]; const [x,y]=[nm[3],nm[4]];
for(const [n,u,v,z] of [['rev5',x,y,5],['rev3',x,y,3],['whale27',0,0,2.7],['wide06',0,0,.62]]){ await p.evaluate(([a,b,c])=>window.__STAR.look(a,b,c),[u,v,z]); await shot(n); }
console.log('报错',m.errs); await m.close();
